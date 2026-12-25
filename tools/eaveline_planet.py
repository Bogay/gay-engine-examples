#!/usr/bin/env python3
"""Writes eaveline/data/planet.yaml: the samples of the base on Silica, from a few points a line.

    python3 tools/eaveline_planet.py
"""
import json
import math
from pathlib import Path

from eaveline_europe import heights
from eaveline_town import town


def ring(x, z, a, b, n=10, turn=0.0):
    return [(round(x + a * math.cos(turn + i / n * math.tau), 1), round(z + b * math.sin(turn + i / n * math.tau), 1)) for i in range(n + 1)]


# The first: cabins round a garden dome, a road that goes under a tube, the pad for rockets with its tower, the pipe with
# the works, solar panels, and a forest of glass. Kind, points [x z] the line runs smoothly through, front side, floors, seed
BASE = [
    ("path", [(-58, 21), (-34, 18), (-10, 18), (14, 17), (36, 19), (58, 14)], 1, 2, 3),
    ("path", [(15, 17), (20, 4), (21, -12), (18, -26), (22, -44), (20, -58)], 1, 2, 6),
    ("path", [(-14, 18), (-16, 30), (-15, 44), (-20, 58)], 1, 2, 9),
    ("house", ring(-10, -4, 14.5, 13.5, 10, 0.3), -1, 2, 12),
    ("house", [(-50, 13.2), (-41, 11.5), (-32, 10.6)], 1, 2, 23),
    ("house", [(24, 11.8), (34, 12.4), (44, 11)], 1, 3, 28),
    ("house", [(-23, 23.6), (-10, 23.6), (4, 23.4)], -1, 1, 31),
    ("lights", ring(42, -22, 8.6, 8.6, 10), 1, 1, 13),
    ("one", [(24.6, -14), (30.4, -14)], 1, 3, 14),
    ("one", [(-40, -10), (-33.4, -10)], 1, 1, 21),
    ("river", [(-58, 37), (-36, 33), (-14, 36), (10, 33), (34, 36), (58, 31)], 1, 1, 4),
    ("one", [(-34, 26), (-28, 25.6)], 1, 2, 25),
    ("fence", [(28, 25), (38, 27), (48, 25)], 1, 1, 33),
    ("fence", [(28, 29), (38, 31), (48, 29)], 1, 1, 35),
    ("path", [(20, -30), (4, -34), (-12, -32), (-28, -38), (-38, -46)], 1, 2, 16),
]
BASE_TREES = [(-20, -38), (-14, -40), (-8, -39), (-3, -42), (4, -40), (10, -42), (-16, -46), (-8, -48), (2, -48), (12, -50), (-26, -46), (-24, -30), (-32, -30),
              (-44, -22), (-50, -16), (-52, -28), (-46, -34), (30, -40), (38, -42), (46, -40), (32, -50), (-52, 4), (-46, 2), (52, 2), (50, -6), (54, 24),
              (-44, 28), (-50, 30), (-30, 46), (-38, 44), (0, 44), (10, 46), (22, 44), (36, 45), (46, 42), (-6, 50), (18, 52)]
BASE_HILL = (-42, -50, 16, 7)

# The second: a small camp by a lake of ice, for those who like to go on building.
CAMP = [
    ("river", ring(4, -4, 9, 7, 8), 1, 1, 4),
    ("path", [(-58, 14), (-30, 13), (0, 14), (28, 12), (58, 15)], 1, 2, 3),
    ("house", [(-40, 6.6), (-30, 6), (-20, 6.6)], 1, 2, 12),
    ("house", [(-8, 20), (6, 20.2), (18, 19.4)], -1, 3, 31),
    ("one", [(28, 5), (34, 4.6)], 1, 1, 21),
    ("lights", [(-44, 20), (-34, 21), (-24, 20)], 1, 1, 13),
    ("path", [(-16, 13), (-20, -4), (-14, -20), (4, -24), (22, -18), (26, 0), (24, 12)], 1, 2, 11),
    ("fence", [(34, -8), (44, -10), (52, -8)], 1, 1, 17),
]
CAMP_TREES = [(-32, -10), (-38, -4), (-28, -20), (-36, -18), (-24, -32), (-8, -34), (6, -36), (18, -32), (34, -24), (42, -20), (48, 2), (-50, 0), (-48, 26), (-10, 34), (8, 36), (26, 30), (38, 28), (-28, 36)]
CAMP_HILL = (0, -50, 20, 7)


def main():
    rows = ["# The sample towns, written by tools/eaveline_planet.py. The format is src/45-keep.ys's."]

    def grown(spots):
        return [(x, z, "bush" if (x * 7 + z * 3) % 4 == 0 else "fan" if x + z < -52 else "drops" if (x + 60) % 3 == 0 else "spire") for x, z in spots]

    rows += ["first:"] + town(BASE, grown(BASE_TREES)) + ["  hills: " + json.dumps(heights(*BASE_HILL))]
    rows += ["second:"] + town(CAMP, grown(CAMP_TREES)) + ["  hills: " + json.dumps(heights(*CAMP_HILL))]
    rows = ["  culture: planet" if r == "  season: 0" else r for r in rows]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/planet.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
