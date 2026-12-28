#!/usr/bin/env python3
"""fernreach-post over HTTP: two accounts, a match opened and joined, turns in
and out of order, the last turn ending it, and its record file.

    gay-server run fernreach-post --db /tmp/post.sqlite &      # port 8790
    python3 fernreach-post/e2e.py [http://127.0.0.1:8790]
"""
import json
import sys
import time
import urllib.error
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8790"


def call(method, path, body=None, token=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if body is not None:
        req.add_header("content-type", "application/json")
    if token:
        req.add_header("authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req) as r:
            text = r.read().decode()
            return r.status, (json.loads(text) if text[:1] in "[{" else text)
    except urllib.error.HTTPError as e:
        text = e.read().decode()
        return e.code, (json.loads(text) if text[:1] in "[{" else text)


def expect(label, got, want):
    ok = got == want
    print(("ok   " if ok else "FAIL ") + label + ("" if ok else f": got {got!r}, want {want!r}"))
    if not ok:
        expect.failed = True


expect.failed = False
tag = str(int(time.time()))[-6:]
st, a = call("POST", "/api/sign-up", {"name": "ann" + tag, "password": "fern-and-moss"})
expect("ann signs up", st, 200)
st, b = call("POST", "/api/sign-up", {"name": "bo" + tag, "password": "ember-and-ash"})
expect("bo signs up", st, 200)
st, a2 = call("POST", "/api/sign-in", {"name": "ann" + tag, "password": "fern-and-moss"})
expect("ann signs in again", (st, a2["account"]["id"]), (200, a["account"]["id"]))
st, _ = call("POST", "/api/sign-in", {"name": "ann" + tag, "password": "wrong-password"})
expect("a wrong password", st, 400)
ta, tb = a["token"], b["token"]

SAVE = "/games/fernreach/saves/record-ann" + tag
st, r = call("POST", SAVE, {"data": {"won": 1}, "base": 0}, ta)
expect("the record is kept under the same account", (st, r["version"]), (200, 1))
st, r = call("GET", SAVE, None, a2["token"])
expect("another device of ann's reads it", (st, r.get("data")), (200, {"won": 1}))
st, r = call("GET", SAVE, None, tb)
expect("bo doesn't", st, 404)
st, r = call("GET", SAVE)
expect("nor does nobody", st, 401)

st, m = call("POST", "/api/matches", {"map": "nowhere"}, ta)
expect("no such map", st, 422)
st, m = call("POST", "/api/matches", {"map": "ferry"}, ta)
expect("ann opens a match", st, 201)
mid = m["id"]
st, lst = call("GET", "/api/matches", None, tb)
expect("bo sees it open", any(x["id"] == mid for x in lst["open"]), True)
st, _ = call("POST", f"/api/matches/{mid}/join", None, ta)
expect("ann can't join her own match", st, 409)
st, j = call("POST", f"/api/matches/{mid}/join", None, tb)
expect("bo joins as Ember", (st, j["ember"], j["status"]), (200, "bo" + tag, "playing"))

end0 = [{"wait": "moss-0"}, {"end": 0}]
end1 = [{"end": 1}]
st, _ = call("POST", f"/api/matches/{mid}/turns", {"n": 0, "actions": end1, "sum": "x"}, tb)
expect("bo can't play Moss's turn", st, 403)
st, _ = call("POST", f"/api/matches/{mid}/turns", {"n": 2, "actions": end0, "sum": "x"}, ta)
expect("a turn out of order", st, 409)
st, t = call("POST", f"/api/matches/{mid}/turns", {"n": 0, "actions": end0, "sum": "after-0"}, ta)
expect("ann plays turn 0", (st, len(t["turns"])), (200, 1))
st, _ = call("POST", f"/api/matches/{mid}/turns", {"n": 0, "actions": end0, "sum": "after-0"}, ta)
expect("turn 0 again", st, 409)
st, _ = call("POST", f"/api/matches/{mid}/turns", {"n": 1, "actions": end1, "sum": "after-1", "winner": "x\nmap: evil"}, tb)
expect("a winner the game doesn't name", st, 422)
st, t = call("POST", f"/api/matches/{mid}/turns", {"n": 1, "actions": end1, "sum": "after-1", "winner": "Ember"}, tb)
expect("bo's turn ends it", (st, t["status"], t["winner"]), (200, "done", "Ember"))
st, g = call("GET", f"/api/matches/{mid}", None, ta)
expect("the match as ann sees it", (g["turns"], g["sums"]), ([end0, end1], ["after-0", "after-1"]))
st, recs = call("GET", "/api/records")
expect("its record is kept", f"match-{mid}.yaml" in recs, True)
st, text = call("GET", f"/records/match-{mid}.yaml")
expect("the record is YAML with a turn a line", ("\nmap: ferry\n" in text, '\n- [{"wait":"moss-0"},{"end":0}]\n' in text), (True, True))
sys.exit(1 if expect.failed else 0)
