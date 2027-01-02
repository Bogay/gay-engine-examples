#!/usr/bin/env python3
"""Bots play careers: run after run, with what the merits of the runs before bought.

    python3 tools/balance/careers.py OUT.json [--styles person0] [--seeds 4] [--jobs 4] [--runs 10] [--limit 500]

Prints a row for each run: how long it held, whether it won, the horn, the merits and what was owned after it."""
import argparse, json, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from run import GAME, GAY


def career(root, style, seed, runs, limit):
    game = root / f"{style}-{seed}"
    game.mkdir()
    shutil.copytree(GAME / "src", game / "src")
    shutil.copytree(GAME / "assets", game / "assets")
    shutil.copy(GAME / "tools/balance/bots.ys", game / "src/90-bots.ys")
    text = (GAME / "main.ys").read_text()
    text = text[: text.index("defn update(s in):")] + f"""STYLE =: get(STYLES "{style}")
TIMED =: false
CAREERS =: {runs}
defn update(s in): if(s.trace sim-career(STYLE s 60) assoc(merge(start-run(FRESH CAREER) sim-start({seed})) "wall" 500))
defn view(s): vector()
"""
    (game / "main.ys").write_text(text)
    state = game / "s.json"
    try:
        r = subprocess.run([GAY, "shot", str(game), "--ticks", str(runs * 905 + 5), "--out", str(game / "p.png"), "--state", str(state)],
                           capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return style, seed, "over the time limit"
    if r.returncode:
        return style, seed, (r.stdout + r.stderr)[:600]
    s = json.loads(state.read_text())
    return style, seed, s.get("state", s)["rows"]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--styles", default="person0")
    p.add_argument("--seeds", type=int, default=4)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--runs", type=int, default=10)
    p.add_argument("--limit", type=int, default=500)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(a.jobs) as pool:
        jobs = [(Path(d), st, 100 * k, a.runs, a.limit) for k in range(1, a.seeds + 1) for st in a.styles.split(",")]
        got = list(pool.map(lambda j: career(*j), jobs))
    Path(a.out).write_text(json.dumps(got))
    for style, seed, rows in got:
        print(style, seed)
        if isinstance(rows, str):
            print("  ", rows)
            continue
        for i, r in enumerate(rows):
            print(f"  {i + 1:2} {int(r['t']) // 60:3}:{int(r['t']) % 60:02} {'WON ' if r['won'] else 'lost'} horn +{r['call']} kills {int(r['kills']):>8} merits +{r['got']:<4} owned {r['owned']:2} ranks {sum(r['ranks'].values()):2} king left {r['king']:.2f} curses {r['curses']}")
