#!/usr/bin/env python3
"""Writes eaveline/data/venice.yaml: the samples of the town on the water, from a few points a line.

    python3 tools/eaveline_venice.py
"""
import json
import math
from pathlib import Path

from eaveline_europe import heights
from eaveline_town import smooth, town

# How far from the middle of a canal its houses stand: `bank` in eaveline/plugins/venice/60-tables.ys.
BANK = 2.75


def bank(canal, start, end, right, floors, seed, axis=0):
    """A row of houses along a canal, on its right or left, between two values of x (of z with axis 1)."""
    pts = smooth(canal)
    k = 1 if right else -1
    row = []
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        if start <= p[axis] <= end:
            d = math.dist(a, b)
            row.append((p[0] - k * BANK * (b[1] - a[1]) / d, p[1] + k * BANK * (b[0] - a[0]) / d))
    return ("house", row[::6] + [row[-1]], -k, floors, seed)


# The first: a wide bend of a canal with a smaller one, a church on its campo and a loop of lanes.
# Kind, points [x z] the line runs smoothly through, front side, floors, seed
GRAND = [(-58, -18), (-34, -20), (-12, -8), (6, 9), (28, 13), (58, 3)]
SMALL = [(-13, -8), (-9, 8), (-14, 30), (-10, 58)]
CANALS = [
    ("river", GRAND, 1, 2, 1),
    ("river", SMALL, 1, 2, 4),
    ("path", [(-31, -52), (-28, -36), (-27, -18), (-29, 2), (-31, 22), (-27, 52)], 1, 2, 3),
    ("path", [(-29, 6), (-10, 9), (4, 24), (22, 28), (54, 24)], 1, 2, 5),
    ("path", [(22, 28), (20, 12), (19, -6), (8, -26), (-8, -35), (-28, -36)], 1, 2, 9),
    ("path", [(44, 25), (44, 11.5)], 1, 2, 11),
    ("path", [(21, 28), (21, 40), (18, 52)], 1, 2, 13),
    bank(GRAND, -52, -31, False, 2, 12),
    bank(GRAND, -23, 0, False, 3, 31),
    bank(GRAND, 4, 16, False, 2, 44),
    bank(GRAND, 24, 50, False, 2, 21),
    bank(GRAND, -48, -31, True, 2, 27),
    bank(GRAND, -24, -17, True, 2, 14),
    bank(GRAND, -3, 16, True, 3, 35),
    bank(GRAND, 24, 40, True, 2, 52),
    bank(SMALL, 14, 46, False, 2, 61, 1),
    bank(SMALL, 14, 30, True, 2, 64, 1),
    ("one", [(29, -13), (29, -19)], 1, 3, 23),
    ("one", [(35, -24), (35, -28)], 1, 2, 71),
    ("house", [(-24, 27), (-23, 38), (-21, 47)], 1, 2, 33),
    ("house", [(7, 29.6), (20, 32.6), (34, 31.4)], -1, 2, 41),
    ("fence", [(-49, 5), (-36, 5), (-36, 17), (-49, 17), (-49, 5)], 1, 1, 6),
]
CANALS_TREES = [(-46, 8), (-46, 14), (-39, 8), (-39, 14), (-38, -32), (-43, -30), (-36, -38), (4, -40), (11, -42), (19, -38),
                (44, -8), (46, -14), (42, -21), (9, 42), (28, 40), (33, 36), (40, 31), (-39, 28), (-42, 24)]

# The second: the Arsenal with its docks, and outside it the lagoon's salt pans, huts and a beacon.
LAGOON = [(-58, 12), (-28, 10), (0, 9), (26, 13), (58, 8)]
ARSENAL = [
    ("river", LAGOON, 1, 2, 1),
    ("river", [(-30, 10), (-30, -8), (-31, -30)], 1, 2, 4),
    ("castle", [(-39, -40), (14, -42), (14, -6), (-41, -6), (-39, -40)], 1, 2, 5),
    ("path", [(5, -12), (5, 8), (4, 26), (8, 54)], 1, 2, 3),
    ("path", [(-54, 28), (-26, 27), (4, 26), (30, 28), (54, 25)], 1, 2, 9),
    ("path", [(40, 27), (41, 11)], 1, 2, 11),
    bank(LAGOON, -20, 0.5, True, 2, 12),
    bank(LAGOON, 9, 34, True, 2, 31),
    ("one", [(20, 9), (26, 9.5)], 1, 1, 47),
    ("one", [(38, -24), (43, -24)], 1, 2, 41),
    ("one", [(-9, 46), (-3, 46.6)], -1, 1, 52),
    ("one", [(-45, 20), (-39.5, 20)], 1, 1, 55),
    ("field", [(-37, 33.5), (-22, 34)], 1, 1, 2),
    ("field", [(-15, 33), (-4, 33)], 1, 1, 4),
    ("field", [(-25, 40.5), (-11, 40)], 1, 1, 7),
    ("fence", [(14, 33), (27, 33), (27, 43), (14, 43), (14, 33)], 1, 1, 6),
]
ARSENAL_TREES = [(33, 34), (37, 33), (32, 39), (46, 20), (47, -8), (24, -38), (30, -36), (-48, 2), (-46, -4), (1, 45), (-14, 47), (17, 36), (24, 40)]
# Its hill: the middle, how far it reaches and how high it is.
HILL = (40, -26, 19, 4.5)


def main():
    rows = ["# The sample towns, written by tools/eaveline_venice.py. The format is src/45-keep.ys's."]
    trees = [[(x, z, "cypress" if n % 3 else "pomegranate") for n, (x, z) in enumerate(some)] for some in (CANALS_TREES, ARSENAL_TREES)]
    rows += ["first:"] + town(CANALS, trees[0]) + ["second:"] + town(ARSENAL, trees[1]) + ["  hills: " + json.dumps(heights(*HILL))]
    rows = ["  culture: venice" if r == "  season: 0" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/venice.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
