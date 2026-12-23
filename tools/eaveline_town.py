#!/usr/bin/env python3
"""Writes eaveline/data/towns.yaml: the sample towns, from a few points a line.

    python3 tools/eaveline_town.py
"""
import json
import math
from pathlib import Path

STEP = 0.8

# Kind "one" is a house set down with a click, from its start to its end.
# The first town. Kind, points [x z] the line runs smoothly through, front side, floors, seed
LINES = [
    ("path", [(-52, 6), (-30, 9), (-8, 10), (12, 8), (30, 12), (50, 10)], 1, 2, 3),
    ("path", [(9, 9), (7, 2), (10, -8), (4, -20), (8, -36), (4, -50)], 1, 2, 5),
    ("river", [(-56, 34), (-34, 27), (-14, 29), (6, 24), (28, 30), (56, 24)], 1, 2, 1),
    ("path", [(-16, 9), (-15, 18), (-18, 30), (-14, 44)], 1, 2, 9),
    ("house", [(-44, 1), (-30, 3.6), (-14, 5), (2, 4.4), (16, 3), (30, 5), (40, 5)], 1, 2, 12),
    ("house", [(-8, 14.6), (6, 13.6), (18, 13.4), (32, 17.4)], -1, 1, 27),
    ("house", [(14, -6), (26, -7), (34, -14), (32, -26), (20, -30), (13, -24), (13, -12), (14, -6)], -1, 2, 41),
    ("fence", [(-46, -8), (-30, -10), (-12, -9), (2, -8), (18, -1.5)], 1, 1, 6),
]
TREES = [(-38, -5), (-25, -14), (-31, -6), (-6, -14), (-16, -4), (-5, -4), (24, -18), (22, -13), (40, -4), (45, -9),
         (-46, 13), (-36, 16), (-26, 20), (-6, 21), (22, 22), (38, 24), (-40, 36), (-24, 36), (0, 34), (16, 34),
         (30, 38), (-4, -28), (-14, -34), (18, -40), (-30, -28)]

# The second: a village in its fields, with one of everything that grows by itself.
POND = [(24 + 7.5 * math.cos(a / 8 * math.tau), 21 + 5.5 * math.sin(a / 8 * math.tau)) for a in range(9)]
VILLAGE = [
    ("river", [(-6, -58), (-12, -36), (-4, -16), (-8, 4), (-16, 24), (-8, 56)], 1, 2, 1),
    ("path", [(-54, -4), (-30, -2), (-8, -3), (14, -6), (34, -2), (54, -8)], 1, 2, 3),
    ("path", [(-30, -2), (-35, -14), (-32, -26)], 1, 2, 5),
    ("path", [(14, -6), (8, -20), (-5.5, -29)], 1, 2, 9),
    ("path", [(34, -2), (36, -10), (34, -17)], 1, 2, 11),
    ("path", [(-30, -2), (-26, 10), (-26, 34), (-20, 44)], 1, 2, 14),
    ("house", [(5, -11.6), (13, -11.4), (21, -10.4), (32, -8)], -1, 2, 12),
    ("house", [(5, 0.4), (14, -0.6), (22, 1), (31, 3.6)], 1, 2, 31),
    ("house", [(-2.4, 7), (-5.4, 14), (-9.6, 22)], -1, 1, 44),
    ("house", [(-47, 5.5), (-41.6, 5.5)], 1, 1, 21),
    ("house", [(-38, 5), (-32.4, 5.5)], 1, 1, 35),
    ("house", [(31.5, -23), (36.5, -23)], 1, 3, 23),
    ("house", [(-44, -9), (-52, -20), (-46, -34)], 1, 1, 52),
    ("one", [(22, -22), (27, -22)], 1, 2, 61),
    ("one", [(-20, 14.5), (-20, 19.5)], 1, 1, 64),
    ("field", [(-48, 15), (-33, 15)], 1, 1, 2),
    ("field", [(-48, 22), (-33, 22)], 1, 1, 4),
    ("field", [(-46, 30), (-33, 31)], 1, 1, 7),
    ("river", POND, 1, 2, 8),
    ("fence", [(38, 9), (48, 8), (49, 18), (39, 19), (38, 9)], 1, 1, 6),
]
VILLAGE_TREES = [(-36, -30, "pine"), (-28, -31, "pine"), (-26, -26, "pine"), (-37, -25, "pine"), (-33, -36, "pine"),
                 (12, 24, "willow"), (34, 27, "willow"), (15, 15, "cherry"), (-2, -38, "willow"), (-15, -22, "willow"),
                 (10, -30, "pine"), (18, -36, "pine"), (24, -28, "cherry"), (42, -26, "cherry"), (44, -18, "cherry"),
                 (0, 32, "willow"), (4, 14, "cherry"), (-20, -12, "pine"), (-38, 38, "pine"), (-20, 48, "pine"),
                 (36, 30, "pine"), (16, 38, "pine"), (-26, -46, "pine"), (44, 24, "cherry"), (28, -46, "pine")]


# The third: a town below its castle.
CASTLE_TOWN = [
    ("river", [(-29, -41), (25, -41), (27, 4.5), (-30, 4.5), (-29, -41)], 1, 2, 1),
    ("castle", [(-18, -32), (15, -32), (17, -5), (-20, -5), (-18, -32)], 1, 2, 5),
    ("path", [(-1, -9), (-1, 6), (0, 14), (-1, 30), (3, 52)], 1, 2, 3),
    ("path", [(-52, 17), (-26, 13), (0, 13.6), (26, 13), (52, 9)], 1, 2, 9),
    ("house", [(5.6, 19.5), (5, 30), (8, 44)], 1, 2, 12),
    ("house", [(-5.8, 19.5), (-6.8, 30), (-4, 45)], -1, 2, 31),
    ("house", [(13, 18.6), (26, 18.4), (40, 16.4)], -1, 2, 44),
    ("house", [(-12.5, 18.8), (-26, 18.4), (-39, 20.2)], 1, 1, 21),
    ("house", [(33, 7), (43, 5.4)], 1, 1, 27),
    ("house", [(-46, 8), (-40.6, 7.4)], 1, 1, 35),
    ("one", [(20.5, 23.8), (25.5, 23.6)], 1, 2, 61),
    ("one", [(-16.4, 24.4), (-11.4, 24.4)], 1, 2, 63),
    ("field", [(-34, 28), (-18, 28)], 1, 1, 2),
    ("field", [(-32, 35), (-18, 35)], 1, 1, 4),
    ("fence", [(18, 27), (28, 27), (28, 37), (18, 37), (18, 27)], 1, 1, 6),
]
CASTLE_TREES = [(-14, -27, "pine"), (-15, -10, "pine"), (11, -27, "pine"), (12, -10, "pine"), (-37, -30, "pine"), (-36, -14, "pine"),
                (33, -28, "pine"), (35, -12, "pine"), (34, -20, "cherry"), (-8, 10.5, "willow"), (8, 10.6, "willow"), (20, 9.8, "willow"),
                (-20, 9.8, "willow"), (33, 24, "cherry"), (36, 30, "cherry"), (31, 33, "cherry"), (-42, 26, "pine"), (-10, 42, "cherry"),
                (16, 44, "pine"), (-24, 44, "pine"), (-46, -4, "pine"), (44, -4, "pine"), (0, -47, "pine"), (-16, -48, "pine")]


def smooth(pts):
    """Catmull-Rom through pts, then points STEP apart."""
    fine = []
    p = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(40):
            t = k / 40
            fine.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                     + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    fine.append(pts[-1])
    out, left = [fine[0]], STEP
    for a, b in zip(fine, fine[1:]):
        gap = math.dist(a, b)
        while gap >= left:
            k = left / gap
            a = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
            out.append(a)
            gap -= left
            left = STEP
        left -= gap
    return out


def corners(pts):
    """Straight from point to point, for a ring with corners."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = round(math.dist(a, b) / STEP)
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return out


def town(lines, trees):
    rows = ["  v: 1", "  season: 0", "  night: false", "  rain: false", "  lines:"]
    for n, (kind, pts, side, floors, seed) in enumerate(lines):
        ring = pts[0] == pts[-1] or math.dist(pts[0], pts[-1]) < 0.01
        lone = kind == "one"
        if lone:
            kind = "house"
            a, b = pts
            pts = [(a[0] + (b[0] - a[0]) * k / 6, a[1] + (b[1] - a[1]) * k / 6) for k in range(7)]
        line = pts if lone else corners(pts) if ring and (kind in ("fence", "castle") or pts is not POND) and kind != "house" else smooth(pts)
        rows.append("  - " + json.dumps({"kind": kind, "seed": seed, "side": side, "floors": floors, "ring": ring, "lone": lone, "id": f"t{n}",
                                         "gaps": [], "pts": [round(v * 100) for p in line for v in p]}))
    rows.append("  trees:")
    for i, (x, z, *kind) in enumerate(trees):
        kind = kind[0] if kind else "willow" if 21 < z < 38 else "cherry" if -20 < z < -2 and x > -20 else "pine"
        rows.append("  - " + json.dumps([round(x * 100), round(z * 100), kind, (i * 97) % 628, 85 + (i * 37) % 40]))
    return rows


def main():
    rows = ["# The sample towns, written by tools/eaveline_town.py. The format is src/45-keep.ys's."]
    rows += ["first:"] + town(LINES, TREES) + ["second:"] + town(VILLAGE, VILLAGE_TREES) + ["third:"] + town(CASTLE_TOWN, CASTLE_TREES)
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/towns.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
