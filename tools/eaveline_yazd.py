#!/usr/bin/env python3
"""Writes eaveline/data/yazd.yaml: the samples of the desert town, from a few points a line.

    python3 tools/eaveline_yazd.py
"""
import json
from pathlib import Path

from eaveline_europe import heights
from eaveline_town import town

# The first: lanes between houses round their yards, a mosque on its square, a garden, and a channel that comes in
# from the north past a cistern. Kind, points [x z] the line runs smoothly through, front side, floors, seed
OLD_TOWN = [
    ("path", [(-58, 6), (-34, 8), (-10, 4), (14, 7), (36, 5), (58, 9)], 1, 2, 3),
    ("path", [(-9, 4), (-12, -14), (-8, -32), (-12, -54)], 1, 2, 5),
    ("path", [(15, 7), (17, 24), (13, 40), (16, 56)], 1, 2, 9),
    ("path", [(-34, 8), (-36, 24), (-32, 42), (-35, 54)], 1, 2, 11),
    ("house", [(-31, 5.4), (-22, 3.6), (-13.4, 1.8)], 1, 2, 12),
    ("house", [(-30, 10.8), (-20, 9), (-7, 6.8), (4, 8), (11.6, 9.4)], -1, 2, 31),
    ("house", [(-5.6, 1.4), (6, 2.8), (17, 4.4), (29, 2.6)], 1, 2, 44),
    ("house", [(-14.8, -4), (-15, -14), (-11, -30)], 1, 3, 21),
    ("house", [(-9, -7), (-9, -14), (-5.2, -29)], -1, 2, 27),
    ("house", [(20, 12), (20, 24), (16, 38)], 1, 2, 14),
    ("house", [(12.4, 14), (14, 24), (10.2, 37)], -1, 2, 35),
    ("house", [(-46, -34), (-28, -34), (-28, -14), (-46, -14), (-46, -34)], 1, 2, 53),
    ("one", [(44, -5), (50, -4.6)], 1, 3, 23),
    ("one", [(29, -14), (34, -14)], 1, 2, 71),
    ("qanat", [(48, -40), (30, -36), (10, -41), (-10, -42), (-28, -53)], 1, 1, 6),
    ("fence", [(-28, 19), (-6, 19), (-6, 42), (-28, 42), (-28, 19)], 1, 1, 7),
    ("field", [(30, 26), (46, 28)], 1, 1, 2),
    ("field", [(30, 34), (44, 37)], 1, 1, 4),
]
OLD_TOWN_TREES = [(9, -30), (5, -26), (20, -28), (15, -33), (-52, -8), (-50, 14), (-46, 19), (27, 16), (24, 44), (50, 20), (53, 33), (-41, 32), (-45, 26), (41, 44), (-19, -55), (-37, -52), (7, 46), (3, 50)]

# The second: a caravanserai on the road, the hills where the channel begins, an ice house and a camp.
ROAD = [
    ("path", [(-58, 18), (-30, 16), (-4, 19), (22, 15), (58, 18)], 1, 2, 3),
    ("castle", [(-22, -22), (10, -22), (10, 8), (-22, 8), (-22, -22)], 1, 2, 5),
    ("path", [(-6, 3.5), (-6, 18.6)], 1, 2, 9),
    ("path", [(24, 15), (26, -4), (30, -26)], 1, 2, 11),
    ("qanat", [(46, -30), (37, -12), (37, 4), (43, 28), (40, 46)], 1, 1, 6),
    ("house", [(-46, 19.4), (-34, 19), (-22, 19.8)], -1, 2, 31),
    ("house", [(-46, 14.4), (-32, 13.4)], 1, 1, 33),
    ("one", [(28, 35), (33, 36)], -1, 1, 47),
    ("one", [(-44, -30), (-38, -30)], 1, 1, 41),
    ("fence", [(-14, 27), (7, 27), (7, 49), (-14, 49), (-14, 27)], 1, 1, 7),
    ("field", [(-44, 36), (-28, 36)], 1, 1, 2),
    ("field", [(-40, 44), (-26, 45)], 1, 1, 4),
]
ROAD_TREES = [(44, 34), (47, 21), (48, 40), (-50, 24), (-52, 30), (-22, 31), (-20, 40), (16, 30), (15, 38), (-34, -20)]
# Its hill: the middle, how far it reaches and how high it is.
HILL = (45, -34, 20, 6)


def main():
    rows = ["# The sample towns, written by tools/eaveline_yazd.py. The format is src/45-keep.ys's."]
    trees = [[(x, z, ("pomegranate", "mulberry", "cypress")[n % 3]) for n, (x, z) in enumerate(some)] for some in (OLD_TOWN_TREES, ROAD_TREES)]
    rows += ["first:"] + town(OLD_TOWN, trees[0]) + ["second:"] + town(ROAD, trees[1]) + ["  hills: " + json.dumps(heights(*HILL))]
    rows = ["  culture: yazd" if r == "  season: 0" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/yazd.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
