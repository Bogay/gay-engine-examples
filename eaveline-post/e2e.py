#!/usr/bin/env python3
"""eaveline-post over HTTP: towns kept and given back, the page of each place in two languages, and the limits.

    gay-server run eaveline-post --db /tmp/towns.sqlite &      # port 8791, a new database
    python3 eaveline-post/e2e.py [http://127.0.0.1:8791]

It uses up the requests an address has in a minute, so a second run has to wait for the next one.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8791"
# Towns of the game without a line in them, by place and season (short-text in eaveline/src/46-short.ys).
TOWNS = {
    ("edo", 0): "EAVELINE-1:9A68IM000WXV",
    ("taiwan", 1): "EAVELINE-1:GYMHXDTX3000000566",
    ("europe", 2): "EAVELINE-1:GM/IK9YEM000000154",
    ("venice", 3): "EAVELINE-1:G+5I7OUG9000000+IU",
    ("yazd", 0): "EAVELINE-1:C2QJ3.0000006P:",
    ("dong", 1): "EAVELINE-1:BRD-RV9UP000+RL",
    ("iceland", 3): "EAVELINE-1:J2Z+:WTX55WB000J99",
}
PLACES = {"edo": "Edo", "taiwan": "Taiwan", "europe": "Burg", "venice": "Riva", "yazd": "Yazd", "dong": "Dong", "iceland": "Iceland"}
SEASONS = ["spring", "summer", "autumn", "winter"]
ZH = {"edo": "江戶", "taiwan": "臺灣", "europe": "城堡小鎮", "venice": "威尼斯", "yazd": "亞茲德", "dong": "侗寨", "iceland": "草皮農莊"}


def call(method, path, body=None, headers={}):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={"content-type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, r.read().decode(), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), e.headers


def expect(label, got, want):
    ok = got == want
    print(("ok   " if ok else "FAIL ") + label + ("" if ok else f": got {got!r}, want {want!r}"))
    expect.failed |= not ok


expect.failed = False
if time.time() % 60 > 50:
    time.sleep(61 - time.time() % 60)  # all of it in one minute, as the limit is counted

# The same town from three players at once is one town.
with ThreadPoolExecutor(3) as pool:
    same = list(pool.map(lambda _: call("POST", "/v1/towns", {"town": TOWNS["edo", 0]}), range(3)))
expect("three at once get one code", (all(s in (200, 201) for s, _, _ in same), len({b for _, b, _ in same})), (True, 1))

codes = {}
for (place, season), town in TOWNS.items():
    if place != "edo":
        status, body, _ = call("POST", "/v1/towns", {"town": town})
        expect(f"{place} is kept", status in (200, 201), True)
    else:
        body = same[0][1]
    codes[place, season] = json.loads(body)["code"]
expect("every town has a code of its own", len(set(codes.values())), len(TOWNS))
for (place, season), code in codes.items():
    status, body, _ = call("GET", f"/v1/towns/{code}")
    expect(f"{place} comes back as it was", (status, json.loads(body).get("town")), (200, TOWNS[place, season]))
    _, page, headers = call("GET", f"/T/{code}", headers={"accept-language": "en-GB,en;q=0.9"})
    expect("its page says where and when", (PLACES[place] in page, SEASONS[season] in page, TOWNS[place, season] in page), (True, True, True))
    expect("and its button starts the game with that code", f"?param.town={code}\"" in page, True)
    _, page, _ = call("GET", f"/T/{code}", headers={"accept-language": "zh-TW,zh;q=0.9,en;q=0.8"})
    expect("and in Chinese", (ZH[place] in page, 'lang="zh-Hant"' in page), (True, True))
expect("the page lets nothing from outside in", "default-src 'none'" in headers["content-security-policy"], True)

status, page, _ = call("GET", "/T/ZZZZZZZZ")
expect("a page for a code that nothing has", (status, "No town has this code" in page), (404, True))
status, _, headers = call("OPTIONS", "/v1/towns", headers={"origin": "https://example.org", "access-control-request-method": "POST"})
expect("a browser may ask from another origin", (status, headers["access-control-allow-origin"]), (204, "*"))
status, _, _ = call("POST", "/v1/towns", {"town": "EAVELINE-1:" + "A" * 6000})
expect("too long a town", status, 422)
status, _, _ = call("POST", "/v1/towns", {"town": "A" * 20000})
expect("far too long a one", status, 413)

# Nine of the ten requests of this minute are gone.
last = [call("POST", "/v1/towns", {"town": TOWNS["edo", 0]}) for _ in range(2)]
expect("the eleventh in a minute has to wait", ([s for s, _, _ in last], last[1][2]["retry-after"] is not None), ([200, 429], True))
expect("reading goes on", call("GET", f"/v1/towns/{codes['edo', 0]}")[0], 200)

# The operator's part, when the server's key is given here too.
KEY = os.environ.get("ADMIN_KEY")
if KEY:
    ops = {"authorization": f"Bearer {KEY}"}
    (place, season), code = next(iter(codes.items()))
    status, body, _ = call("GET", f"/admin/towns?search={code.lower()}", headers=ops)
    rows = json.loads(body)["rows"]
    expect("the operator finds a town", (status, [r["code"] for r in rows], PLACES[place] in rows[0]["place"]["en"]), (200, [code], True))
    before = json.loads(call("GET", "/admin", headers=ops)[1])["overview"]["towns"]
    status, _, _ = call("POST", "/admin/towns/do/delete", {"id": code}, ops)
    after = json.loads(call("GET", "/admin", headers=ops)[1])["overview"]["towns"]
    expect("taken out, with its letters", (status, before[0]["value"] - after[0]["value"], before[1]["value"] - after[1]["value"]), (200, 1, len(TOWNS[place, season])))
    expect("nobody else may", call("GET", "/admin/towns", headers={"authorization": "Bearer wrong"})[0] in (401, 403), True)
sys.exit(expect.failed)
