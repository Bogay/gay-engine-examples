#!/usr/bin/env python3
"""Write Saltmarch's map, scenes/marsh.yaml: 80 x 50 cells, the same for both
sides turned half a turn, with a hall, five rakers and salt pans at each base,
more pans in the middle, and rock, reeds (slow) and pools (closed) between.

    python3 tools/saltmarch_map.py saltmarch

The AI's build order lives in the same file, under `ai:`; this script keeps
whatever `ai:` block the file already has.
"""

import random
import sys
from collections import deque
from pathlib import Path

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "saltmarch")
W, H = 80, 50

AI_DEFAULT = """ai:
  # The computer opponent's plan, read by src/55-ai.ys. It thinks every
  # `think` seconds and does the next thing of `order` once it can afford
  # it, then loops over `then`. Names are prefabs (units it trains, buildings a raker
  # puts up near its hall).
  think: 0.5
  order: [rake, rake, rake, cairn, rake, rake, muster, pike, rake, pike, sling, cairn, pike, sling, rake, pike, muster, sling, cairn]
  then: [pike, sling, pike, cairn, pike, sling, muster, cairn]
  # Soldiers waiting at home before it sends them all at your nearest
  # building; each wave needs `grow` more.
  attack-at: 16
  grow: 6
  # The most rakers it trains; a cairn in the plan is skipped while there is
  # room for eight more.
  rakers: 20
"""


def mirror(x, y):
    return W - 1 - x, H - 1 - y


def main():
    rnd = random.Random(7)
    g = [["." for _ in range(W)] for _ in range(H)]

    def put(x, y, t):
        if 0 <= x < W and 0 <= y < H:
            g[y][x] = t
            mx, my = mirror(x, y)
            g[my][mx] = t

    # edges are rock
    for x in range(W):
        put(x, 0, "#")
    for y in range(H):
        put(0, y, "#")
    # blobs: rock, pools of brine water, reeds
    for kind, n, size in (("#", 14, 5), ("~", 8, 6), (",", 16, 8)):
        for _ in range(n):
            cx, cy = rnd.randrange(4, W - 4), rnd.randrange(4, H // 2 + 6)
            for _ in range(size * 3):
                x = cx + rnd.randrange(-size // 2, size // 2 + 1)
                y = cy + rnd.randrange(-size // 3, size // 3 + 1)
                if g[y][x] == "." or kind == ",":
                    put(x, y, kind)
    # keep the bases and the middle clear
    bases = [(9, 9)]
    for bx, by in bases:
        for y in range(by - 7, by + 8):
            for x in range(bx - 7, bx + 9):
                if 0 < x < W - 1 and 0 < y < H - 1:
                    put(x, y, ".")
    for y in range(20, 30):
        for x in range(32, 48):
            put(x, y, "." if g[y][x] != "," else ",")
    # salt pans: one by each base, two between, one in the middle
    for px, py in ((15, 4), (6, 16), (24, 20), (38, 23)):
        for y in range(py, py + 3):
            for x in range(px, px + 3):
                put(x, y, "$")
    # every open cell must reach every other
    start = (9, 13)
    seen = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and g[ny][nx] not in "#~":
                seen.add((nx, ny))
                q.append((nx, ny))
    for y in range(H):
        for x in range(W):
            if g[y][x] not in "#~" and (x, y) not in seen:
                g[y][x] = "#"
    assert mirror(*start) in seen

    ents = []
    for team, (bx, by) in enumerate(((9, 9), mirror(9, 9))):
        # hall: 3 x 3 cells, given by its top-left cell
        hx, hy = (bx - 1, by - 1) if team == 0 else (bx - 1, by - 1)
        ents.append(f"- {{id: hall-{team}, prefab: hall, pos: [{hx}, {hy}], props: {{team: {team}}}}}")
        for k in range(5):
            ux = bx - 2 + k if team == 0 else bx + 2 - k
            uy = by + 3 if team == 0 else by - 3
            ents.append(f"- {{id: rake-{team}-{k}, prefab: rake, pos: [{ux}, {uy}], props: {{team: {team}}}}}")

    path = GAME / "scenes" / "marsh.yaml"
    ai = AI_DEFAULT
    if path.exists():
        old = path.read_text()
        if "\nai:\n" in old:
            ai = "ai:\n" + old.split("\nai:\n", 1)[1]
    rows = "\n".join(f"  - '{''.join(r)}'" for r in g)
    out = f"""# Saltmarch's map, written by tools/saltmarch_map.py (it keeps the ai: block).
# Cells are 12 px; positions below are cells (a building's top-left one).
size: [{W * 12}, {H * 12}]
layers:
- tilemap: ground
  sheet: tiles
  tile: 12
  rows:
{rows}
  legend: {{'.': grass, ',': reeds, '~': pool, '#': rock, '$': salt}}
entities:
{chr(10).join(ents)}
{ai}"""
    path.write_text(out)
    print("wrote", path)


if __name__ == "__main__":
    main()
