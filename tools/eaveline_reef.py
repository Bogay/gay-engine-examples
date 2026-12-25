#!/usr/bin/env python3
"""Writes eaveline/data/reef.yaml: the samples of the shell town, from a few points a line.

    python3 tools/eaveline_reef.py
"""
import json
from pathlib import Path

from eaveline_europe import heights
from eaveline_town import town

# The first: a street of shells above a river of brine, the great shell and a giant clam, a reef with garden eels, and a
# path up to the hot chimneys. Kind, points [x z] the line runs smoothly through, front side, floors, seed
STREET = [
    ("river", [(-58, 30), (-30, 34), (-4, 28), (26, 33), (58, 26)], 1, 1, 4),
    ("house", [(-24, -3), (-8, -5), (8, -4), (26, -6)], 1, 2, 12),
    ("house", [(-20, 14), (-6, 13), (12, 14)], -1, 1, 16),
    ("path", [(-58, 6), (-30, 4), (0, 4), (30, 3), (58, 7)], 1, 2, 3),
    ("path", [(24, 4), (25, 18), (22, 32), (26, 58)], 1, 2, 5),
    ("path", [(-29, 4), (-32, -14), (-27, -32), (-20, -43)], 1, 2, 9),
    ("path", [(-36, 4.6), (-37, 16), (-35, 29)], 1, 2, 15),
    ("path", [(4, 4), (5, -14), (18, -24), (40, -26), (58, -24)], 1, 2, 27),
    ("one", [(38, -5), (44, -5)], 1, 3, 23),
    ("one", [(-50, -8), (-44, -8)], 1, 1, 41),
    ("one", [(35, 21), (41, 21)], 1, 2, 43),
    ("house", [(22, -31), (34, -33), (46, -32)], 1, 3, 47),
    ("field", [(-20, 47), (0, 44), (12, 47)], 1, 1, 2),
    ("fence", [(-57, 12), (-43, 12), (-43, 25), (-57, 25), (-57, 12)], 1, 1, 13),
    ("fence", [(32, 9), (44, 10), (56, 13)], 1, 1, 8),
]
STREET_TREES = [(-14, -16), (-20, -17), (-8, -19), (13, -14), (52, -14), (50, 38), (40, 44), (46, 47), (-12, 38), (-30, 44), (-38, 47), (-34, 50), (-54, -20), (-48, -26), (8, -44), (0, -40), (3, -47), (52, -44), (30, 12), (16, 22)]
STREET_HILL = (-22, -46, 26, 9)

# The second: a yard of tall shells round a sea fan, a lake of brine with rows about it, and kelp.
YARD = [
    ("house", [(-14, -18), (4, -20), (18, -10), (17, 6), (2, 12), (-13, 7), (-18, -5), (-14, -18)], -1, 3, 21),
    ("path", [(-58, 22), (-30, 21), (0, 20), (30, 22), (58, 20)], 1, 2, 3),
    ("path", [(1, 20), (1.4, 6)], 1, 2, 5),
    ("path", [(30, 22), (32, 4), (29, -18), (34, -40), (32, -58)], 1, 2, 9),
    ("path", [(-30, 21), (-33, 4), (-31, -20), (-40, -42)], 1, 2, 11),
    ("house", [(-52, 17), (-38, 16.4)], 1, 2, 14),
    ("house", [(38, 17), (54, 15.6)], 1, 1, 16),
    ("river", [(-52, -6), (-44, -15), (-51, -24), (-59, -15), (-52, -6)], 1, 1, 4),
    ("house", [(-20, 28), (-6, 27), (12, 28)], -1, 2, 7),
    ("fence", [(20, 32), (36, 32), (36, 47), (20, 47), (20, 32)], 1, 1, 8),
    ("one", [(43, -14), (49, -14)], 1, 3, 23),
    ("one", [(-46, 34), (-40, 34)], 1, 1, 43),
    ("field", [(-20, -36), (0, -38), (16, -36)], 1, 1, 2),
]
YARD_TREES = [(-46, 6), (-52, 45), (-46, 48), (-40, 46), (46, 36), (52, 42), (47, 46), (48, 2), (54, -4), (-24, -46), (-44, -36), (-48, -44), (-36, -48), (48, -40), (54, -34), (44, -48), (-10, 42), (0, 46), (-20, 47)]
YARD_HILL = (-42, -46, 20, 7)


def main():
    rows = ["# The sample towns, written by tools/eaveline_reef.py. The format is src/45-keep.ys's."]

    def grown(spots, wet, home):
        return [(x, z, "tubes" if wet(x, z) else "staghorn" if home(x, z) else "kelp") for x, z in spots]

    rows += ["first:"] + town(STREET, grown(STREET_TREES, lambda x, z: 16 < z < 39 and x > 0, lambda x, z: abs(x) < 22 and z < 0 and z > -20)) + ["  hills: " + json.dumps(heights(*STREET_HILL))]
    rows += ["second:"] + town(YARD, grown(YARD_TREES, lambda x, z: False, lambda x, z: x > 40 and -10 < z < 10)) + ["  hills: " + json.dumps(heights(*YARD_HILL))]
    rows = ["  culture: reef" if r == "  season: 0" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/reef.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
