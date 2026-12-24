#!/usr/bin/env python3
"""Writes eaveline/data/dong.yaml: the samples of the Dong village, from a few points a line.

    python3 tools/eaveline_dong.py
"""
import json
from pathlib import Path

from eaveline_europe import heights
from eaveline_town import town

# The first: a tower and its singing ground in the middle, rows of houses up the slope behind, and a roofed bridge
# over the river to the fields. Kind, points [x z] the line runs smoothly through, front side, floors, seed
VILLAGE = [
    ("river", [(-58, 28), (-32, 24), (-4, 28), (24, 25), (58, 31)], 1, 1, 4),
    ("path", [(-58, 13), (-32, 9), (-4, 11), (22, 8), (58, 14)], 1, 2, 3),
    ("path", [(-2, 11), (-1, 26), (-3, 40), (4, 58)], 1, 2, 5),
    ("path", [(15, 8.6), (16, -8), (12, -26), (20, -42)], 1, 2, 9),
    ("path", [(-3, 40), (-24, 43), (-56, 40)], 1, 2, 11),
    ("one", [(-6, -5), (2, -5)], 1, 3, 23),
    ("house", [(-50, 7.6), (-38, 6), (-28, 5.4), (-14, 6)], 1, 2, 12),
    ("house", [(-48, 15.4), (-34, 13), (-21, 13.6), (-8, 14.6)], -1, 2, 31),
    ("house", [(20, 4.4), (32, 5), (48, 7.6)], 1, 2, 14),
    ("house", [(5, 14.2), (18, 12), (30, 12.4), (44, 15)], -1, 2, 35),
    ("house", [(-46, -10), (-32, -11), (-18, -9)], 1, 2, 44),
    ("house", [(-44, -25), (-28, -27), (-12, -24), (5, -26)], 1, 3, 47),
    ("house", [(23, -9), (36, -11), (48, -8)], 1, 2, 53),
    ("house", [(24, -25), (38, -27)], 1, 3, 57),
    ("one", [(6.4, 0), (12, 0)], 1, 2, 61),
    ("field", [(8, 41), (24, 39), (42, 43)], 1, 1, 2),
    ("field", [(12, 50), (30, 49), (46, 53)], 1, 1, 6),
    ("rack", [(-44, 47), (-30, 49.6), (-14, 48)], 1, 1, 7),
    ("rack", [(-42, 53), (-28, 55.4)], 1, 1, 8),
    ("one", [(-13, 36), (-7, 36)], 1, 1, 41),
]
VILLAGE_TREES = [(-54, -2), (-50, -18), (-8, -36), (4, -38), (-30, -38), (-42, -37), (32, -38), (45, -36), (50, -20), (8, -14), (-13, -14), (-54, 32), (-40, 31), (-18, 33), (14, 33), (36, 34), (52, 38), (-52, 50), (52, 22), (11, -44), (27, -46), (-20, -45)]
VILLAGE_HILL = (-18, -42, 30, 9)

# The second: a ring of houses round a tower, granaries over a pond, a fence with its gate, and a dye house by the river.
VALLEY = [
    ("river", [(58, -34), (36, -24), (31, -4), (36, 18), (28, 38), (34, 58)], 1, 1, 4),
    ("house", [(-30, -14), (-14, -23), (4, -19), (11, -4), (3, 11), (-14, 14), (-29, 5), (-30, -14)], -1, 2, 21),
    ("path", [(-58, 28), (-34, 26), (-12, 25), (8, 24), (33, 20), (58, 24)], 1, 2, 3),
    ("path", [(-11, 25), (-10.4, 6)], 1, 2, 5),
    ("path", [(13, 23), (17, 6), (20, -16), (14, -38), (18, -56)], 1, 2, 9),
    ("house", [(-50, 23), (-38, 22.4), (-24, 21.8)], 1, 2, 12),
    ("house", [(-46, 31.4), (-32, 30.4), (-16, 29.4)], -1, 2, 31),
    ("rack", [(-32, 38), (-14, 38), (-14, 55), (-32, 55), (-32, 38)], 1, 1, 7),
    ("fence", [(-2, 34), (-2, 50), (16, 50), (16, 34), (-2, 34)], 1, 1, 8),
    ("fence", [(43, 14), (43, 34)], 1, 1, 13),
    ("one", [(22.5, 30), (22.5, 24.5)], 1, 2, 41),
    ("field", [(44, -8), (54, 2)], 1, 1, 2),
    ("field", [(42, -16), (55, -14)], 1, 1, 6),
    ("path", [(-40, 25.6), (-42, 4), (-44, -20), (-40, -36)], 1, 2, 11),
]
VALLEY_TREES = [(-52, 12), (-50, 2), (-54, -8), (-4, -36), (4, -44), (-14, -40), (24, 44), (22, 50), (44, 44), (50, 36), (26, -30), (40, 5), (-54, 40), (-40, 46), (52, -44), (-24, -42)]
VALLEY_HILL = (-42, -42, 22, 8)


def main():
    rows = ["# The sample towns, written by tools/eaveline_dong.py. The format is src/45-keep.ys's."]

    def grown(spots, river):
        return [(x, z, "bamboo" if river(x, z) else ("fir", "fir", "sweetgum", "fir", "plum")[n % 5]) for n, (x, z) in enumerate(spots)]

    rows += ["first:"] + town(VILLAGE, grown(VILLAGE_TREES, lambda x, z: 20 < z < 40)) + ["  hills: " + json.dumps(heights(*VILLAGE_HILL))]
    rows += ["second:"] + town(VALLEY, grown(VALLEY_TREES, lambda x, z: 20 < x < 45)) + ["  hills: " + json.dumps(heights(*VALLEY_HILL))]
    rows = ["  culture: dong" if r == "  season: 0" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/dong.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
