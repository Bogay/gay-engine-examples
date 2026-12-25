#!/usr/bin/env python3
"""Writes eaveline/data/santa.yaml: the samples of Santa's village, from a few points a line.

    python3 tools/eaveline_santa.py
"""
import json
from pathlib import Path

from eaveline_europe import heights
from eaveline_town import town

# The first: a street that opens round the great fir, the toy workshop above it with the ground for the sleigh, the
# stable, the post office, a mill at the river, and the ice in a ring of lights. Kind, points [x z] the line runs
# smoothly through, front side, floors, seed
STREET = [
    ("path", [(-58, 9), (-34, 5), (-9, 6)], 1, 2, 3),
    ("path", [(9, 5), (32, 6), (58, 2)], 1, 2, 6),
    ("path", [(0, -3), (7, 0), (9, 6), (6, 13), (0, 15), (-6, 13), (-9, 6), (-7, 0), (0, -3)], 1, 2, 7),
    ("house", [(-46, 0.4), (-32, -1.8), (-18.5, -2)], 1, 2, 12),
    ("house", [(-13, -8), (0, -11), (13, -8)], 1, 3, 23),
    ("house", [(16, -2.4), (30, -1), (40, -1.6)], 1, 2, 28),
    ("house", [(-42, 13.4), (-28, 12), (-16, 13)], -1, 1, 31),
    ("house", [(16, 12.4), (28, 13.6), (40, 13)], -1, 2, 45),
    ("path", [(-15, 5.6), (-16.6, -8), (-15, -22), (-24, -30), (-36, -33), (-44, -41)], 1, 2, 9),
    ("path", [(0, 15), (1, 28), (-1, 40), (0, 58)], 1, 2, 5),
    ("one", [(-3.4, -42), (3.4, -42)], 1, 3, 14),
    ("path", [(-15, -22), (0, -21.5), (22, -21), (44, -14), (50, 3)], 1, 2, 16),
    ("one", [(45, 12.6), (50.6, 12.2)], -1, 2, 19),
    ("one", [(-34, -21), (-27.4, -21)], 1, 1, 21),
    ("river", [(-58, 38), (-30, 33), (0, 37), (28, 32), (58, 35)], 1, 1, 4),
    ("one", [(15, 26), (20.4, 26)], 1, 2, 25),
    ("lights", [(-34, 23), (-27, 19), (-18, 18.6), (-11, 22), (-11, 28), (-18, 30.6), (-27, 30.4), (-34, 28), (-34, 23)], 1, 1, 29),
    ("fence", [(-52, -14), (-40, -14), (-38, -26), (-50, -27), (-52, -14)], 1, 1, 33),
    ("field", [(24, -32), (38, -33), (46, -30)], 1, 1, 35),
]
STREET_TREES = [(-12, -24), (-19, -14), (12, -25), (52, -20), (56, 16), (48, 23), (30, 22), (24, 21), (10, 22), (-38, 20), (-44, 22), (-52, 18), (-54, 0), (-4, 19),
                (4, 19), (11, -13), (-15, -11), (21, -11), (34, -10), (-26, -11), (-36, 44), (-20, 44), (16, 44), (32, 46), (46, 44), (-48, 48), (14, -50), (-14, -50),
                (-20, -44), (24, -44), (38, -46), (-41, -46), (-50, -40), (-47, -37)]
STREET_HILL = (-44, -46, 18, 7)

# The second: a small village on both sides of a warm pool, for those who like to go on building.
HAMLET = [
    ("river", [(-9, -2), (0, -8), (10, -3), (8, 6), (-4, 7), (-9, -2)], 1, 1, 4),
    ("path", [(-58, 18), (-30, 17), (0, 18), (30, 16), (58, 18)], 1, 2, 3),
    ("house", [(-34, 11), (-24, 10.4), (-14, 11.4)], 1, 2, 12),
    ("house", [(16, 10.6), (28, 9), (40, 10)], 1, 1, 24),
    ("house", [(-24, 24.4), (-8, 24.6), (6, 24.8)], -1, 3, 31),
    ("path", [(16, 17), (20, 30), (18, 44), (24, 58)], 1, 2, 9),
    ("one", [(-26, -16), (-19, -16)], 1, 1, 21),
    ("path", [(-40, 17), (-41, 0), (-30, -11), (-14, -12), (6, -16), (24, -14), (42, 0), (44, 16)], 1, 2, 11),
    ("lights", [(-44, 24), (-36, 25), (-28, 27)], 1, 1, 13),
    ("house", [(20, -20), (32, -19)], 1, 2, 17),
]
HAMLET_TREES = [(-14, -20), (0, -24), (10, -25), (-32, -20), (14, -3), (16, 4), (-16, 0), (44, -10), (50, 4), (-50, 6), (-50, 28), (-40, 34), (32, 26), (36, 36), (-20, 38), (0, 36), (8, 46), (-34, -36), (-10, -40), (20, -40), (40, -34)]
HAMLET_HILL = (-6, -48, 22, 8)


def main():
    rows = ["# The sample towns, written by tools/eaveline_santa.py. The format is src/45-keep.ys's."]

    def grown(spots, home):
        return [(x, z, "lit-fir" if home(x, z) else "young" if (x * 7 + z * 3) % 4 == 0 else "fir") for x, z in spots]

    rows += ["first:"] + town(STREET, grown(STREET_TREES, lambda x, z: -12 < z < 16 and abs(x) < 46)) + ["  hills: " + json.dumps(heights(*STREET_HILL))]
    rows += ["second:"] + town(HAMLET, grown(HAMLET_TREES, lambda x, z: 4 < z < 30 and abs(x) < 42)) + ["  hills: " + json.dumps(heights(*HAMLET_HILL))]
    rows = ["  culture: santa" if r == "  season: 0" else "  night: true" if r == "  night: false" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/santa.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
