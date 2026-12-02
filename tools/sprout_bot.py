#!/usr/bin/env python3
"""Find an input recording that plays a Sprout level to the flag.

A greedy search over short input steps: each round tries a few steps
(run, jump while running, wait, back off) after the best recording so far,
runs them headless with `gay-engine shot --state`, and keeps the step that
got the hero furthest along without a fall. The result is a normal recording
for `gay-engine replay`, `shot --input` and `movie`.

    python3 tools/sprout_bot.py LEVEL OUT.jsonl [--engine PATH] [--saves DIR]

Slow (a shot per try) but needs nothing but the engine.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))
import make_input  # noqa: E402

TRIES = ["20 right", "12 right+space", "24 right+space", "36 right+space",
         "8 left", "10", "16 left+space", "6 right+space"]


def menu_steps(level):
    steps = ["5", "1 enter", "5"]
    for _ in range(level - 1):
        steps += ["1 down", "2"]
    return steps + ["1 enter", "40"]


def run(engine, saves, steps, tmp):
    rec = os.path.join(tmp, "in.jsonl")
    state = os.path.join(tmp, "state.json")
    make_input.main(rec, steps)
    cmd = [engine, "shot", "sprout", "--input", rec, "--out", os.path.join(tmp, "o.png"), "--state", state]
    if saves:
        cmd += ["--saves", saves]
    subprocess.run(cmd, capture_output=True, check=False)
    s = json.load(open(state))
    lv = s.get("lv", {})
    hero = s.get("physics", {}).get("bodies", {}).get("hero", {})
    return {"x": hero.get("x", 0), "y": hero.get("y", 0), "deaths": lv.get("deaths", 0),
            "got": lv.get("got", 0), "done": lv.get("done", False), "scene": s.get("scene")}


def score(r, flag_x, vertical):
    if r["done"]:
        return 1e9
    # A tower climbs up: progress is height; elsewhere it is x.
    p = -r["y"] if vertical else r["x"]
    return p + 20 * r["got"] - 1000 * r["deaths"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("level", type=int)
    ap.add_argument("out")
    ap.add_argument("--engine", default="gay-engine")
    ap.add_argument("--saves")
    ap.add_argument("--rounds", type=int, default=60)
    ap.add_argument("--beam", type=int, default=3)
    ap.add_argument("--vertical", action="store_true")
    a = ap.parse_args()
    from concurrent.futures import ThreadPoolExecutor
    tmps = [tempfile.mkdtemp() for _ in range(8)]
    pool = ThreadPoolExecutor(len(tmps))

    def try_all(cands):
        jobs = [pool.submit(run, a.engine, a.saves, st, tmps[i % len(tmps)]) for i, st in enumerate(cands)]
        # one temp dir per worker at a time: run in waves of len(tmps)
        return [j.result() for j in jobs]

    beam = [menu_steps(a.level)]
    best = None
    for i in range(a.rounds):
        cands = [b + [t] for b in beam for t in TRIES]
        results = []
        for k in range(0, len(cands), len(tmps)):
            wave = cands[k:k + len(tmps)]
            results += list(zip(wave, try_all(wave)))
        results.sort(key=lambda x: -score(x[1], 0, a.vertical))
        beam = [st for st, _ in results[:a.beam]]
        best = results[0][1]
        print(i, results[0][0][-1], best, flush=True)
        if best["done"]:
            break
    make_input.main(a.out, beam[0] + ["90"])
    print("done" if best["done"] else "not done", best)


if __name__ == "__main__":
    main()
