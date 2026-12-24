#!/usr/bin/env python3
"""Writes eaveline/data/europe.yaml: the castle town's samples, from a few points a line.

    python3 tools/eaveline_europe.py
"""
import json
import math
from pathlib import Path

from eaveline_town import town

# The first: a castle behind a river, and below it a market with its church and hall.
# Kind, points [x z] the line runs smoothly through, front side, floors, seed
BURG = [
    ("river", [(-58, -15), (-30, -7), (0, -6), (26, -9), (58, -20)], 1, 2, 1),
    ("castle", [(-20, -40), (13, -40), (17, -15), (-19, -14), (-20, -40)], 1, 2, 5),
    ("path", [(-2, -21), (-2, -4), (0, 9), (-1, 28), (4, 54)], 1, 2, 3),
    ("path", [(-54, 11), (-26, 9), (0, 9), (26, 8), (54, 4)], 1, 2, 9),
    ("house", [(-45, 7.4), (-26, 5.8), (-4.5, 5.6)], 1, 2, 12),
    ("house", [(4, 5.6), (26, 4.6), (40, 3)], 1, 2, 31),
    ("house", [(4, 12.4), (20, 12), (34, 10.6)], -1, 3, 44),
    ("one", [(-17, 24), (-11, 24)], -1, 3, 23),
    ("one", [(-22, 20), (-22, 14.4)], 1, 2, 61),
    ("house", [(-47, 13.8), (-34, 12.8)], -1, 2, 21),
    ("house", [(2.6, 26), (4.4, 38), (7.4, 49)], 1, 2, 27),
    ("house", [(-3.4, 35), (-0.6, 48)], -1, 2, 35),
    ("one", [(38, 20), (43, 19.6)], 1, 1, 64),
    ("field", [(24, 30), (42, 30)], 1, 1, 2),
    ("field", [(24, 38), (38, 39)], 1, 1, 4),
    ("fence", [(-44, 27), (-30, 27), (-30, 38), (-44, 38), (-44, 27)], 1, 1, 6),
]
BURG_TREES = [(-34, -34, "fir"), (-38, -28, "fir"), (-31, -26, "fir"), (-40, -38, "fir"), (26, -34, "fir"), (31, -28, "fir"), (33, -38, "fir"),
              (-13, -34, "linden"), (10, -19, "linden"), (-46, -5, "willow"), (-38, -4, "willow"), (34, -5, "willow"), (46, -9, "willow"),
              (-26, 28, "apple"), (-24, 33, "apple"), (-20, 29.5, "apple"), (-24, 24.5, "linden"), (16, 30, "apple"), (18, 26, "apple"),
              (47, 26, "linden"), (-50, 22, "linden"), (-12, 44, "linden"), (-18, 46, "linden"), (48, 34, "linden"), (44, -26, "fir")]

# The second: a village by a river, with a mill in the water and one on the hill.
YARD = [(-38, -8), (-15, -7), (-14, -30), (-37, -31), (-38, -8)]
MILLS = [
    ("river", [(-58, 21), (-34, 16), (-8, 19), (18, 15), (58, 24)], 1, 2, 1),
    ("path", [(-54, 2), (-24, 3), (6, 1), (30, -2), (54, 0)], 1, 2, 3),
    ("path", [(5, 1), (6, 14), (3, 30), (8, 54)], 1, 2, 5),
    ("path", [(-26, 3), (-26, -9), (-26, -14)], 1, 2, 9),
    ("path", [(20, 0), (24, -12), (31, -22)], 1, 2, 11),
    ("path", [(4, 27), (-14, 29), (-21, 23.5), (-22.5, 21.5)], 1, 2, 13),
    ("house", YARD, -1, 2, 8),
    ("house", [(-44, 5.4), (-24, 6), (-8, 5.2)], -1, 2, 15),
    ("house", [(11, 4), (24, 2.6)], -1, 1, 22),
    ("house", [(-7, -1.6), (4, -2.2), (13, -3.4)], 1, 2, 33),
    ("one", [(33, -29), (37, -31)], 1, 2, 41),
    ("one", [(8.5, 34), (9.5, 39)], 1, 1, 47),
    ("one", [(-36, 32), (-30.5, 33)], -1, 1, 52),
    ("field", [(20, 33), (38, 34)], 1, 1, 2),
    ("field", [(20, 41), (34, 42)], 1, 1, 4),
    ("field", [(-20, 40), (-6, 41)], 1, 1, 7),
    ("fence", [(37, 6), (49, 7), (48, 15), (38, 14), (37, 6)], 1, 1, 6),
]
MILLS_TREES = [(-2, 11, "willow"), (12, 23, "willow"), (28, 21, "willow"), (-44, 24, "willow"), (-28, 25, "linden"), (18, 27, "apple"),
               (-41, 38, "apple"), (-36, 41, "apple"), (-33, 37.5, "apple"), (-13.5, 34.5, "apple"), (-9.5, 31.8, "apple"), (-5, 34.5, "apple"), (28, -42, "fir"), (42, -36, "fir"), (45, -28, "fir"), (24, -34, "fir"),
               (40, -20, "fir"), (0, -16, "linden"), (6, -20, "linden"), (-4, -24, "linden"), (-46, -14, "linden"), (-48, -22, "linden"), (46, -10, "linden")]
# Its hill: the middle, how far it reaches and how high it is.
HILL = (33, -29, 21, 5)


def heights(x, z, far, high):
    """The hill as src/12-hills.ys counts its points, 35 a side and 4 m apart: a number and centimetres each."""
    out = []
    for n in range(35 * 35):
        off = math.dist((x, z), ((n % 35 - 1) * 4 - 64, (n // 35 - 1) * 4 - 64)) / far
        if off < 1:
            out += [n, round(high * 100 * min(1, 1.25 * (0.5 + 0.5 * math.cos(math.pi * off))))]
    return out


def main():
    rows = ["# The sample towns, written by tools/eaveline_europe.py. The format is src/45-keep.ys's."]
    rows += ["first:"] + town(BURG, BURG_TREES) + ["second:"] + town(MILLS, MILLS_TREES) + ["  hills: " + json.dumps(heights(*HILL))]
    rows = ["  culture: europe" if r == "  season: 0" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/europe.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
