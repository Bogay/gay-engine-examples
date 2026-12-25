#!/usr/bin/env python3
"""Writes eaveline/data/santa.yaml: the samples of Santa's village, from a few points a line.

    python3 tools/eaveline_santa.py
"""
import json
from pathlib import Path

from eaveline_europe import heights
from eaveline_town import town

# The first: a street that bends through the village, houses on both sides of it, and a frozen river below.
# Kind, points [x z] the line runs smoothly through, front side, floors, seed
STREET = [
    ("path", [(-58, 9), (-34, 5), (-9, 6)], 1, 2, 3),
    ("path", [(9, 5), (32, 6), (58, 2)], 1, 2, 6),
    ("path", [(0, -3), (7, 0), (9, 6), (6, 13), (0, 15), (-6, 13), (-9, 6), (-7, 0), (0, -3)], 1, 2, 7),
    ("house", [(-46, 0.4), (-32, -1.8), (-16, -2)], 1, 2, 12),
    ("house", [(-13, -8), (0, -11), (13, -8)], 1, 3, 23),
    ("house", [(16, -2.4), (30, -1), (44, -2)], 1, 2, 28),
    ("house", [(-42, 13.4), (-28, 12), (-16, 13)], -1, 1, 31),
    ("house", [(16, 12.4), (28, 13.6), (40, 13)], -1, 2, 45),
    ("path", [(-14, 5.6), (-17, -12), (-14, -26), (-22, -46)], 1, 2, 9),
    ("path", [(0, 15), (1, 28), (-1, 40), (0, 58)], 1, 2, 5),
    ("house", [(-36, -22), (-22, -24)], 1, 1, 14),
    ("house", [(-8, -26), (6, -28), (20, -26)], 1, 2, 16),
    ("river", [(-58, 38), (-30, 33), (0, 37), (28, 32), (58, 35)], 1, 1, 4),
]
STREET_TREES = [(-48, -8), (-40, -12), (-34, -10), (-28, -26), (-20, -32), (0, -34), (10, -32), (22, -33), (34, -30), (42, -14), (50, -10), (50, 12), (46, 20),
                (30, 24), (20, 22), (12, 24), (-10, 22), (-20, 24), (-32, 24), (-44, 24), (-52, 18), (-54, 0), (-3, 14), (4, 13), (36, -10), (16, -11), (0, -10), (-18, -9),
                (-36, 44), (-20, 44), (16, 44), (32, 46), (46, 44), (-48, 48)]
STREET_HILL = (22, -46, 26, 9)


def main():
    rows = ["# The sample towns, written by tools/eaveline_santa.py. The format is src/45-keep.ys's."]

    def grown(spots, home):
        return [(x, z, "lit-fir" if home(x, z) else "young" if (x * 7 + z * 3) % 4 == 0 else "fir") for x, z in spots]

    rows += ["first:"] + town(STREET, grown(STREET_TREES, lambda x, z: -12 < z < 16 and abs(x) < 46)) + ["  hills: " + json.dumps(heights(*STREET_HILL))]
    rows = ["  culture: santa" if r == "  season: 0" else "  night: true" if r == "  night: false" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/santa.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
