#!/usr/bin/env python3
"""Bots play whole runs without a picture, and a table says how each way to play fared.

    python3 tools/balance/run.py OUT.json [--styles all,gun,..] [--seeds 2] [--jobs 4] [--limit 90]

Each run is a `gay shot` of a copy of the game whose update() plays 60 ticks, stopped after --limit seconds.
GAY names the engine's program."""
import argparse, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean, median

GAME = Path(__file__).resolve().parents[2]
GAY = os.environ.get("GAY", "gay")
STYLES = "all,random,gun,fire,rail,nowall,builder,tower,walker,greedy"


def play(root, style, seed, limit, timed, full=None):
    game = root / f"{style}-{seed}"
    (game / "src").mkdir(parents=True)
    for f in (GAME / "src").glob("*.ys"):
        shutil.copy(f, game / "src")
    shutil.copytree(GAME / "assets", game / "assets")
    shutil.copy(GAME / "tools/balance/bots.ys", game / "src/90-bots.ys")
    start = f"sim-start({seed})" if full is None else f"sim-full({seed} {full})"
    text = (GAME / "main.ys").read_text()
    text = text[: text.index("defn update(s in):")] + f"""STYLE =: get(STYLES "{style}")
TIMED =: {str(timed).lower()}
CAREERS =: 0
defn update(s in): if(s.trace sim-many(STYLE s 60) {start})
defn view(s): vector()
"""
    (game / "main.ys").write_text(text)
    state = game / "s.json"
    try:
        r = subprocess.run([GAY, "shot", str(game), "--ticks", "906", "--out", str(game / "p.png"), "--state", str(state)],
                           capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return {"style": style, "seed": seed, "error": "over the time limit"}
    if r.returncode:
        return {"style": style, "seed": seed, "error": (r.stdout + r.stderr)[:600]}
    s = json.loads(state.read_text())
    s = s.get("state", s)
    keep = {k: s.get(k) for k in ("t", "kills", "breaks", "levels", "log", "trace", "best", "gold", "felled", "picked", "by", "came-in", "came-near", "came-home", "mended", "struck")}
    return {"style": style, "seed": seed, "won": bool(s["won"]), "lost": bool(s["lost"]), **keep}


def gaps(log, a, b):
    ts = [0] + [t for t, _ in log]
    return [y - x for x, y in zip(ts, ts[1:]) if a <= y < b]


def table(runs):
    print(f"{'style':11}{'won':>5}{'time':>7}{'kills':>10}{'breaks':>7}{'bought':>7}  gap 0-2m  2-10m  10-15m  longest")
    for style in dict.fromkeys(r["style"] for r in runs):
        rs = [r for r in runs if r["style"] == style and "error" not in r]
        for r in runs:
            if r["style"] == style and "error" in r:
                print(style, r["error"])
        if not rs:
            continue
        g = [[x for r in rs for x in gaps(r["log"], a, b)] for a, b in ((0, 120), (120, 600), (600, 901), (0, 901))]
        f = lambda xs: f"{median(xs):.0f}" if xs else "-"
        print(f"{style:11}{sum(r['won'] for r in rs):>3}/{len(rs)}{mean(r['t'] for r in rs):>7.0f}{mean(r['kills'] for r in rs):>10.0f}"
              f"{mean(r['breaks'] for r in rs):>7.1f}{mean(len(r['log']) for r in rs):>7.1f}{f(g[0]):>10}{f(g[1]):>7}{f(g[2]):>8}{max(g[3], default=0):>9.0f}")


def cards(runs):
    """How often each card was offered and taken, and how the runs with it went."""
    runs = [r for r in runs if r.get("picked")]
    seen, had = {}, {}
    for r in runs:
        for _, offer, got in r["picked"]:
            for c in offer:
                seen[c] = seen.get(c, 0) + 1
            had.setdefault(got, []).append(r)
    for c in sorted(seen, key=lambda c: -seen[c]):
        rs = had.get(c, [])
        print(f"{c:10} offered {seen[c]:3} taken {len(rs):3}  won {sum(r['won'] for r in rs):2}  time {mean([r['t'] for r in rs] or [0]):4.0f}")
    print("cards a run:", round(mean([len(r["picked"]) for r in runs] or [0]), 1))


def shares(runs):
    """Of a hundred that fell, how many each weapon took: in each part of the runs, and in all."""
    parts = [(0, 240), (240, 480), (480, 720), (720, 901)]
    at = lambda r, t: next((x[9] for x in reversed(r["trace"]) if x[0] <= t), {})
    sums = []
    for a, b in parts + [(0, 901)]:
        got = {}
        for r in runs:
            if "error" not in r:
                old, new = at(r, a), at(r, b)
                for k in new:
                    got[k] = got.get(k, 0) + new[k] - old.get(k, 0)
        sums.append((got, sum(got.values()) or 1))
    print(f"{'kills by':10}" + "".join(f"{x:>9}" for x in ("0-4m", "4-8m", "8-12m", "12-15m", "all")))
    for k in sorted(sums[-1][0], key=lambda k: -sums[-1][0][k]):
        print(f"{k:10}" + "".join(f"{100 * g.get(k, 0) / n:>8.1f}%" for g, n in sums))


def sappers(runs):
    """How many of the sappers live to light their fuses, and how many set the powder off at a wall."""
    for r in runs:
        if r.get("came-in"):
            print(f"{r['style']:11}{r['came-in']:>7} came {100 * r['came-near'] / r['came-in']:>4.0f}% lit their fuse, {r['came-home']:>5} charges at a wall")


def prices(runs):
    """What was earned from one time of the plan to the next, over the runs that lasted that long."""
    times = [12 * i for i in range(1, 11)] + [120 + 35 * i for i in range(1, 15)] + [610 + 42 * i for i in range(1, 7)]
    out = []
    for a, b in zip([0] + times, times):
        got = []
        for r in runs:
            if "error" not in r and r["t"] >= b:
                xs, ys = [0] + [x[0] for x in r["trace"]], [0] + [x[8] for x in r["trace"]]
                at = lambda t: next((ys[i - 1] + (ys[i] - ys[i - 1]) * (t - xs[i - 1]) / (xs[i] - xs[i - 1]) for i in range(1, len(xs)) if xs[i] >= t), ys[-1])
                got.append(at(b) - at(a))
        out.append(round(median(got)) if got else 0)
    print("need:", out)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--styles", default=STYLES)
    p.add_argument("--seeds", type=int, default=2)
    p.add_argument("--first", type=int, default=1, help="the first seed")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--limit", type=int, default=90)
    p.add_argument("--timed", action="store_true", help="buy by the plan, and print the prices that would keep it")
    p.add_argument("--full", type=int, help="everything unlocked and trained between the runs, with the horn this many steps up")
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(a.jobs) as pool:
        jobs = [(Path(d), st, k, a.limit, a.timed, a.full) for k in range(a.first, a.first + a.seeds) for st in a.styles.split(",")]
        runs = list(pool.map(lambda j: play(*j), jobs))
    runs.sort(key=lambda r: a.styles.split(",").index(r["style"]))
    Path(a.out).write_text(json.dumps(runs))
    table(runs)
    cards(runs)
    shares(runs)
    sappers(runs)
    if a.timed:
        prices(runs)
