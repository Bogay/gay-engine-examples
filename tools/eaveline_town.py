#!/usr/bin/env python3
"""Writes eaveline/data/towns.yaml: the sample town, from a few points a line.

    python3 tools/eaveline_town.py
"""
import json
import math
from pathlib import Path

STEP = 0.8

# kind, points [x z] the line runs smoothly through, front side, floors, seed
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


def main():
    lines = []
    for n, (kind, pts, side, floors, seed) in enumerate(LINES):
        ring = kind == "house" and pts[0] == pts[-1]
        line = smooth(pts)
        lines.append({"kind": kind, "seed": seed, "side": side, "floors": floors, "ring": ring, "id": f"t{n}",
                      "gaps": [], "pts": [round(v * 100) for p in line for v in p]})
    trees = [[round(x * 100), round(z * 100), "willow" if 21 < z < 38 else "cherry" if -20 < z < -2 and x > -20 else "pine",
              (i * 97) % 628, 85 + (i * 37) % 40] for i, (x, z) in enumerate(TREES)]
    rows = ["# The sample town, written by tools/eaveline_town.py. The format is src/45-keep.ys's.", "first:",
            "  v: 1", "  season: 0", "  night: false", "  lines:"]
    rows += ["  - " + json.dumps(line) for line in lines] + ["  trees:"] + ["  - " + json.dumps(t) for t in trees]
    Path(__file__).resolve().parent.parent.joinpath("eaveline/data/towns.yaml").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
