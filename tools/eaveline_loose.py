#!/usr/bin/env python3
"""Which models of Eaveline have loose edges: a plank that ends in the air, a side that stops before the next.

    python3 tools/eaveline_loose.py [--pieces] [--least 1] [edo venice ...]

eaveline/tests/closed.ys keeps the boats and bridges in one piece. This asks it of all small models of the cultures
named, or of all of them, and lists the metres of loose edge in each, the most first. Look at what is new there: cloth,
eaves and wings are one face thick on purpose. --pieces takes the largest piece of each kind in the first towns too,
houses and all, and needs some two minutes. GAY names the `gay` to use.
"""
import argparse
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GAME = Path(__file__).resolve().parent.parent / "eaveline"

SHARES = 4      # as in tests/closed.ys


def loose(culture, pieces, share):
    """[metres, culture/model, a place] of each model that has loose edges, of one share of them."""
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp) / "eaveline"
        shutil.copytree(GAME, game, ignore=shutil.ignore_patterns("saves", "user"))
        test = game / "tests" / "closed.ys"
        text = re.sub(r"(?m)^ALL =: nil", f'ALL =: "{culture}"', test.read_text())
        text = re.sub(r"(?m)^SHARE =: 0", f"SHARE =: {share}", text)
        test.write_text(re.sub(r"(?m)^PIECES =: false", f"PIECES =: {str(pieces).lower()}", text))
        done = subprocess.run([os.environ.get("GAY", "gay"), "test", str(game), "closed"], capture_output=True, text=True)
    said = done.stdout + done.stderr
    if done.returncode and f"{culture} -- got" not in said:
        raise SystemExit(f"{culture}: the test itself does not run:\n{said}")
    found = re.findall(r'"(\S+) ([\d.e-]+) m loose, as at (\[.*?\])"', said)
    return [(float(metres), f"{culture}/{name}", at) for name, metres, at in found]


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("cultures", nargs="*")
    ask.add_argument("--pieces", action="store_true")
    ask.add_argument("--least", type=float, default=1)
    a = ask.parse_args()
    cultures = a.cultures or sorted(p.parent.name for p in GAME.glob("plugins/*/90-culture.ys"))
    with ThreadPoolExecutor(3) as pool:
        found = [one for some in pool.map(lambda job: loose(job[0], a.pieces, job[1]), [(c, n) for c in cultures for n in range(SHARES)]) for one in some]
    for metres, name, at in sorted(found, reverse=True):
        if metres >= a.least:
            print(f"{metres:7.1f} m  {name}  as at {at}")


if __name__ == "__main__":
    main()
