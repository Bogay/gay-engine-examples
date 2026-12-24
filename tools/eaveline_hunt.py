#!/usr/bin/env python3
"""Hunt for towns that break a rule of the land in Eaveline.

    python3 tools/eaveline_hunt.py [--towns 60] [--from 100] [--jobs 3] [--minutes 5]
    python3 tools/eaveline_hunt.py --speed

eaveline/tests/land.ys makes a few towns at random each time it runs, and asks
whether everything still stands as it should. This tries many more, and prints
the ones that fail, cut down to the steps that do it. Put such a town in KEPT in that file once it is mended. GAY names the `gay`
to use. It stops when the time is over and says how far it came.

--speed times updates instead, while the hand heaps by the river and among the houses of
the larger town, and fails when 1 in 100 of them takes over SLOW ms. Run it on a machine
that does nothing else.
"""
import argparse
import os
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GAME = Path(__file__).resolve().parent.parent / "eaveline"

SLOW = 60
TOWN = ["2", "1 escape", "5", "1 @334,654", "2 mouse-left", "60", "1 @334,654", "2 mouse-left", "300", "1 -"]


def speed():
    gay = os.environ.get("GAY", "gay")
    slow = False
    with tempfile.TemporaryDirectory() as tmp:
        for name, at in (("by the river", "640,330"), ("among houses", "960,560")):
            steps = [*TOWN, f"1 @{at}", "90 mouse-left", "200"]
            subprocess.run([gay, "script", str(GAME.parent / "tools" / "make_input.ys"), f"{tmp}/in.jsonl", *steps], check=True, capture_output=True)
            shot = [gay, "shot", str(GAME), "--input", f"{tmp}/in.jsonl", "--out", f"{tmp}/out.png", "--profile"]
            done = subprocess.run(shot, check=True, capture_output=True, text=True)
            times = re.search(r"p50 (\S+)\s+p95 (\S+)\s+p99 (\S+)", done.stdout + done.stderr)
            print(f"heaping {name}: half under {times[1]} ms, 95% under {times[2]}, 99% under {times[3]}")
            slow = slow or float(times[3]) > SLOW
    raise SystemExit(1 if slow else 0)


def run(first, towns, pick=None):
    """What the test says about these towns, or "" when it finds nothing."""
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp) / "eaveline"
        shutil.copytree(GAME, game, ignore=shutil.ignore_patterns("saves", "user"))
        test = game / "tests" / "land.ys"
        text = test.read_text()
        for name, value in (("FROM", first), ("TOWNS", towns), ("PICK", "nil" if pick is None else "vector(" + " ".join(map(str, pick)) + ")")):
            text = re.sub(rf"(?m)^{name} =: (vector\(.*?\)|\S+)", f"{name} =: {value}", text)
        test.write_text(text)
        done = subprocess.run([os.environ.get("GAY", "gay"), "test", str(game), "land"], capture_output=True, text=True)
        return "" if done.returncode == 0 else (done.stdout + done.stderr).replace(tmp + "/", "")


def hunt(n, end):
    """One town: None when the time is over, else what is wrong with the fewest steps."""
    if time.time() > end:
        return None
    # With steps picked, all of them here, the test leaves out the towns it keeps.
    said = run(n, 1, range(99))
    count = re.search(r"town \d+ of \w+ -- got \[.*?\" (\d+) \[\[", said)
    if said and not count:
        raise SystemExit(f"the test itself does not run:\n{said}")
    if not said:
        return said
    pick = list(range(int(count[1])))
    i = 0
    while i < len(pick) and len(pick) > 1 and time.time() < end:
        less = pick[:i] + pick[i + 1:]
        now = run(n, 1, less)
        if now:
            said, pick = now, less
        else:
            i += 1
    return said


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--towns", type=int, default=60)
    ask.add_argument("--from", type=int, default=100, dest="first")
    ask.add_argument("--jobs", type=int, default=3)
    ask.add_argument("--minutes", type=float, default=5)
    ask.add_argument("--speed", action="store_true")
    a = ask.parse_args()
    if a.speed:
        speed()
    end = time.time() + a.minutes * 60
    tried = bad = 0
    with ThreadPoolExecutor(a.jobs) as pool:
        for said in pool.map(lambda n: hunt(n, end), range(a.first, a.first + a.towns)):
            tried += said is not None
            if said:
                bad += 1
                print(said, flush=True)
    print(f"{tried} of {a.towns} towns tried, {bad} with a broken rule")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
