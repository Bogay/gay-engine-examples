#!/usr/bin/env python3
"""Writes eaveline/data/iceland.yaml: the samples of the turf farm, from a few points a line.

    python3 tools/eaveline_iceland.py
"""
import json
from pathlib import Path

from eaveline_europe import heights
from eaveline_town import town

# The first: a rich farm that looks over its home field to the river, a church, the sheep out in the fields and a path up to
# the elf rock. Kind, points [x z] the line runs smoothly through, front side, floors, seed
FARM = [
    ("river", [(-58, 38), (-30, 33), (0, 37), (28, 33), (58, 36)], 1, 1, 4),
    ("house", [(-19, -2), (0, -3), (22, -2)], 1, 2, 12),
    ("path", [(-58, 7), (-30, 5), (0, 4), (30, 5), (58, 8)], 1, 2, 3),
    ("path", [(24, 5), (26, 20), (24, 34), (26, 58)], 1, 2, 5),
    ("path", [(-28, 5), (-31, -14), (-26, -32), (-20, -43)], 1, 2, 9),
    ("path", [(-36, 5.6), (-37, 18), (-34, 31)], 1, 2, 15),
    ("path", [(4, 4), (5, -14), (18, -26), (40, -30), (58, -28)], 1, 2, 27),
    ("one", [(38, -2), (44, -2)], 1, 3, 23),
    ("one", [(-50, -14), (-44, -14)], 1, 1, 41),
    ("one", [(35, 24), (41, 24)], 1, 2, 43),
    ("one", [(-28, -9), (-23, -9)], 1, 2, 45),
    ("house", [(24, -36), (40, -37)], 1, 1, 47),
    ("field", [(-20, 16), (-4, 15), (12, 17)], 1, 1, 2),
    ("field", [(-18, 25), (0, 24), (14, 26)], 1, 1, 6),
    ("fence", [(-27, 10.5), (-26, 28), (-6, 30), (20, 30)], 1, 1, 8),
    ("fence", [(-56, 12), (-42, 12), (-42, 26), (-56, 26), (-56, 12)], 1, 1, 13),
    ("rack", [(36, 46), (52, 47)], 1, 1, 7),
    ("rack", [(36, 52), (52, 53)], 1, 1, 17),
]
FARM_TREES = [(-14, -14), (-20, -13), (13, -13), (29, 11), (47, 12), (50, 28), (31, 41), (-12, 42), (-26, 42), (-52, -2), (20, -44), (46, -44), (52, -15), (-40, 44), (10, 44)]
FARM_HILL = (-22, -46, 26, 9)

# The second: a farm round a closed yard, small ones about it, a pool of warm water, a boat ashore and a fold.
YARD = [
    ("house", [(-16, -16), (4, -20), (19, -10), (18, 8), (2, 14), (-15, 8), (-20, -4), (-16, -16)], -1, 2, 21),
    ("path", [(-58, 24), (-30, 23), (0, 22), (30, 24), (58, 22)], 1, 2, 3),
    ("path", [(1, 22), (1.4, 8)], 1, 2, 5),
    ("path", [(30, 24), (32, 4), (30, -18), (36, -40), (34, -58)], 1, 2, 9),
    ("path", [(-30, 23), (-34, 4), (-32, -20), (-40, -44)], 1, 2, 11),
    ("house", [(-52, 20), (-38, 19.4)], 1, 1, 14),
    ("house", [(38, 20.4), (52, 19.4)], 1, 3, 16),
    ("river", [(-52, -8), (-46, -15), (-52, -22), (-58, -15), (-52, -8)], 1, 1, 4),
    ("rack", [(-34, 31), (-18, 31), (-18, 45), (-34, 45), (-34, 31)], 1, 1, 7),
    ("fence", [(4, 30), (20, 30), (20, 46), (4, 46), (4, 30)], 1, 1, 8),
    ("fence", [(22, -31), (33, -30), (44, -32)], 1, 1, 13),
    ("one", [(36, 38), (42, 38)], 1, 3, 23),
    ("path", [(38.8, 24), (39, 34)], 1, 2, 25),
    ("one", [(44, -26), (50, -26)], 1, 1, 43),
    ("field", [(-20, -34), (0, -36), (18, -34)], 1, 1, 2),
]
YARD_TREES = [(-44, 8), (-50, 34), (-46, 44), (27, 38), (52, 44), (48, 0), (-24, -40), (-12, -46), (12, -46), (-58, -34), (-46, 36), (24, 50), (52, -40)]
YARD_HILL = (-40, -48, 20, 7)


def main():
    rows = ["# The sample towns, written by tools/eaveline_iceland.py. The format is src/45-keep.ys's."]

    def grown(spots, wet, home):
        return [(x, z, "willow" if wet(x, z) else "rowan" if home(x, z) else "birch") for x, z in spots]

    rows += ["first:"] + town(FARM, grown(FARM_TREES, lambda x, z: 26 < z < 46, lambda x, z: abs(x) < 22 and z < 0)) + ["  hills: " + json.dumps(heights(*FARM_HILL))]
    rows += ["second:"] + town(YARD, grown(YARD_TREES, lambda x, z: x < -44 and z < 0, lambda x, z: False)) + ["  hills: " + json.dumps(heights(*YARD_HILL))]
    rows = ["  culture: iceland" if r == "  season: 0" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/iceland.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
