#!/usr/bin/env python3
"""Does the part of Eaveline that builds a town still know nothing of the games, the walk and the album?

    python3 tools/eaveline_core.py

A small game, a person to meet or a story must be easy to take out again, so the files that go from
a line to a house (CORE) may not call a function of the files that are only for play (PLAY), nor look
at what those keep in the state (KEPT). Comments may name them. Prints each line that does, and the
exit code is 1 when there is one.
"""
import re
import sys
from pathlib import Path

SRC = Path(__file__).parent.parent / "eaveline" / "src"
CORE = """10-land 12-hills 13-water 15-chance 20-plan 22-walls 30-kit 31-bridges 32-walls 34-faces 36-things 37-yards
39-slopes 39-spots 40-stand 41-kinds 46-falls 48-crops 50-tools 51-aim 52-pull""".split()
PLAY = """46-short 47-games 58-stroll 59-aboard 59-offer 62-meet 63-guests 64-clues 64-stories 65-sheet 66-choose 67-picture
68-stamp 69-fronts 70-postcard 71-link""".split()
KEPT = "play stroll met album photo post links fetch"


def code(name):
    return [re.sub(r"(^|\s)#(?![0-9a-f]{6}\").*", "", line) for line in (SRC / f"{name}.ys").read_text().splitlines()]


owned = {m[1] for name in PLAY for line in code(name) if (m := re.match(r"defn ([^\s(]+)\(", line))}
bad = []
for name in CORE:
    for n, line in enumerate(code(name), 1):
        called = {c for c in re.findall(r"(?<![\w.?!/-])([a-z][\w?!-]*)\(", line)} & owned
        kept = re.findall(r"(?<![\w.-])s\.(%s)\b(?!-)" % KEPT.replace(" ", "|"), line)
        bad += [f"eaveline/src/{name}.ys:{n}: {what}" for what in sorted(called) + [f"s.{k}" for k in kept]]
print("\n".join(bad) or f"the {len(CORE)} files that build a town know nothing of play")
sys.exit(bool(bad))
