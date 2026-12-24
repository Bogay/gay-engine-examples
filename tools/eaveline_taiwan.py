#!/usr/bin/env python3
"""Writes eaveline/data/taiwan.yaml: Taiwan's sample towns, from a few points a line.

    python3 tools/eaveline_taiwan.py
"""
import math
from pathlib import Path

from eaveline_town import town

# The first: one street of shops with a lane through it, and the river beyond.
# Kind, points [x z] the line runs smoothly through, front side, floors, seed
STREET = [
    ("path", [(-54, 2), (-30, 0), (-6, 1), (20, -2), (52, 0)], 1, 2, 3),
    ("path", [(3, 0), (4, -12), (2, -24), (6, -38)], 1, 2, 5),
    ("path", [(-22, 0), (-23, 10), (-21, 22), (-21, 27.5)], 1, 2, 9),
    ("river", [(-58, 36), (-30, 34), (0, 37), (28, 33), (58, 37)], 1, 2, 1),
    ("house", [(-46, -2.2), (-30, -3.6), (-6, -2.6), (20, -5.6), (40, -4.8)], 1, 2, 12),
    ("house", [(15, 2.2), (26, 1.6), (38, 2.9)], -1, 2, 27),
    ("house", [(-45, 5.4), (-36, 4.4), (-26.6, 4)], -1, 2, 41),
    ("house", [(-2, -25), (-20, -27), (-34, -24)], 1, 1, 33),
    ("path", [(2, -24), (-16, -21.6), (-36, -19), (-47, -24)], 1, 1, 6),
    ("field", [(20, -30), (38, -30)], 1, 1, 2),
    ("field", [(22, -36), (36, -36)], 1, 1, 4),
]
STREET_TREES = [(-50, -30, "banyan"), (-46, -31, "banyan"), (-52, -23, "banyan"), (8, -24, "palm"), (10, -28, "palm"), (12, -23, "banyan"),
                (-30, 24, "palm"), (-27, 27, "palm"), (-14, 26, "banyan"), (1, 12, "banyan"), (6, 14.5, "banyan"), (44, 20, "banyan"), (46, -18, "palm"),
                (48, -22, "palm"), (-36, 28, "willow"), (4, 30, "willow"), (24, 27, "willow"), (-48, 20, "banyan")]

# The second: a street that bends round a ring of houses with a yard, by a pond.
RING = [(14, -16), (30, -16), (40, -4), (40, 12), (28, 22), (12, 20), (4, 8), (6, -8), (14, -16)]
POND = [(-31 + 7 * math.cos(a / 16 * math.tau), 27 + 5 * math.sin(a / 16 * math.tau)) for a in range(16)]
POND.append(POND[0])
BEND = [
    ("path", [(-52, -30), (-24, -26), (0, -24), (22, -24), (42, -20), (49, -2), (47, 18), (32, 31), (8, 28), (-6, 14), (-6, -4), (0, -24)], 1, 2, 3),
    ("house", RING, 1, 2, 8),
    ("house", [(-44, -32), (-24, -29), (0, -27.6), (20, -27.8)], 1, 3, 22),
    ("path", [(-6, 6), (-22, 8), (-40, 2), (-52, 6)], 1, 2, 7),
    ("house", [(-40, -1.4), (-22, 4.6), (-10.4, 3)], 1, 1, 15),
    ("river", POND, 1, 2, 4),
    ("path", [(-22, 8), (-20, 16), (-14, 24), (-14, 36)], 1, 1, 13),
]
BEND_TREES = [(-18, 40, "banyan"), (-10, 40, "banyan"), (-14, 44, "banyan"), (-44, 14, "palm"), (-46, 18, "palm"), (-30, 38, "willow"),
              (-42, 32, "willow"), (52, 24, "banyan"), (22, 3, "banyan"), (-14, -14, "banyan"), (0, 38, "palm")]


def main():
    rows = ["# The sample towns, written by tools/eaveline_taiwan.py. The format is src/45-keep.ys's."]
    rows += ["first:"] + town(STREET, STREET_TREES) + ["second:"] + town(BEND, BEND_TREES)
    rows = ["  culture: taiwan" if r == "  season: 0" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/taiwan.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
