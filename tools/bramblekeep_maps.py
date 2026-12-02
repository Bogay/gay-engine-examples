#!/usr/bin/env python3
"""Make Bramblekeep's maps: the ground layer, the gates and the keep.

    python3 tools/bramblekeep_maps.py bramblekeep

Writes the `layers` and `entities` of scenes/meadow.yaml and scenes/mire.yaml
from a seeded noise, and keeps every other key already in the file (the
`waves`, written by hand), so the maps can be made again without losing them.

Tiles: . grass, , flowers, : dirt, % mud (walkable, costs more), ~ water
(closed to walkers, flyers cross it), # rock (closed). Walkers may be built
on; water and rock may not.
"""

import math
import random
import sys
from pathlib import Path

import yaml

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "bramblekeep")

LEGEND = {".": "grass", ",": "flowers", ":": "dirt", "%": "mud", "~": "water", "#": "rock"}


def value_noise(w, h, cell, rnd):
    gw, gh = w // cell + 2, h // cell + 2
    g = [[rnd.random() for _ in range(gw)] for _ in range(gh)]

    def at(x, y):
        fx, fy = x / cell, y / cell
        x0, y0 = int(fx), int(fy)
        tx, ty = fx - x0, fy - y0
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        a = g[y0][x0] * (1 - tx) + g[y0][x0 + 1] * tx
        b = g[y0 + 1][x0] * (1 - tx) + g[y0 + 1][x0 + 1] * tx
        return a * (1 - ty) + b * ty
    return at


def make(w, h, seed, rivers, gates, keep):
    rnd = random.Random(seed)
    n1 = value_noise(w, h, 9, rnd)
    n2 = value_noise(w, h, 5, rnd)
    rows = [["." for _ in range(w)] for _ in range(h)]
    for y in range(h):
        for x in range(w):
            a, b = n1(x, y), n2(x, y)
            if a > 0.78:
                rows[y][x] = "#"
            elif a < 0.2:
                rows[y][x] = "%"
            elif b > 0.72:
                rows[y][x] = ","
    # Rivers: a wandering band of water, crossed by fords of dirt. ("y", at)
    # runs down the map at column `at`; ("x", at) runs across it at row `at`.
    for (axis, at, fords) in rivers:
        span = w if axis == "x" else h
        for i in range(span):
            c = at + int(3 * math.sin(i / 7.0) + 2 * math.sin(i / 3.1))
            for d in range(-1, 2):
                x, y = (i, c + d) if axis == "x" else (c + d, i)
                if 0 <= x < w and 0 <= y < h:
                    ford = any(abs(i - f) <= 2 for f in fords)
                    rows[y][x] = ":" if ford else "~"
    # Clear the ground around the gates and the keep.
    kx, ky = keep
    for y in range(ky - 3, ky + 5):
        for x in range(kx - 3, kx + 5):
            if 0 <= x < w and 0 <= y < h:
                rows[y][x] = ":" if (kx - 1 <= x <= kx + 2 and ky - 1 <= y <= ky + 2) else "."
    for _, (gx, gy) in gates:
        for y in range(gy - 2, gy + 3):
            for x in range(gx - 2, gx + 3):
                if 0 <= x < w and 0 <= y < h:
                    rows[y][x] = ":"
    ents = [{"id": name, "tags": ["gate"], "props": {"cell": [gx, gy]}} for name, (gx, gy) in gates]
    ents.append({"id": "keep", "tags": ["keep"], "props": {"cell": [kx, ky]}})
    return ["".join(r) for r in rows], ents


MAPS = {
    "meadow": dict(w=96, h=60, seed=11,
                   rivers=[("y", 40, [20, 48])],
                   gates=[("west", (1, 14)), ("north", (52, 1))],
                   keep=(70, 50)),
    "mire": dict(w=160, h=100, seed=23,
                 rivers=[("y", 30, [20, 75]), ("y", 125, [30, 80]), ("x", 42, [12, 60, 100, 150])],
                 gates=[("west", (1, 60)), ("north", (40, 1)), ("east", (158, 20)), ("south", (90, 98))],
                 keep=(78, 64)),
}


def main():
    for name, m in MAPS.items():
        path = GAME / "scenes" / f"{name}.yaml"
        old = yaml.safe_load(path.read_text()) if path.exists() else {}
        rows, ents = make(m["w"], m["h"], m["seed"], m["rivers"], m["gates"], m["keep"])
        doc = {"format": 1, "size": [m["w"] * 16, m["h"] * 16]}
        doc["layers"] = [{"tilemap": "ground", "sheet": "tiles", "tile": 16, "legend": LEGEND, "rows": rows}]
        doc["entities"] = ents
        for k, v in old.items():
            if k not in doc:
                doc[k] = v
        head = f"# {name}: made by tools/bramblekeep_maps.py; `waves` is written by hand and kept.\n"
        path.write_text(head + yaml.safe_dump(doc, sort_keys=False, width=1000, allow_unicode=True))


if __name__ == "__main__":
    main()
