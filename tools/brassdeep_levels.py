#!/usr/bin/env python3
"""Write Brassdeep's levels: python3 tools/brassdeep_levels.py brassdeep

Each level is drawn here as text and written to scenes/<name>.yaml: the walls
as a tilemap layer (one cell is 2 x 2 world units), everything else as
entities with [x y z] positions, so the scene editor's 3D tool can move
them. After this first write, the scene files are the source: edit them in
the editor (or by hand) and don't run this again unless you mean to start a
level over. It also checks each map: closed, every thing on an open cell,
and the exit reachable once the gates it needs are open.

Walls: # brass  % rust  = stone  | pipes   R red gate  B blue gate  X exit
Things: P start  t ticker  s stomper  g gazer  h tonic  a rivets  c shells
        W scatter cannon  r red cog  b blue cog  L lamp (on the ceiling)
"""

import sys
from collections import deque
from pathlib import Path

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "brassdeep")

LEVELS = {
    "intake": """
############################
#P.......#.........#.......#
#...L....#....L....#...L...#
#..............t...........#
#...a....#.........#..t....#
#........#....h....#.......#
######.#####.....#####.#####
     #.#   #######   #.#
     #.#             #.#
######.###############.####
#..........................#
#....t.........L......t....#
#...L.....%%%%RR%%%%.......#
#....h....%........%...a...#
#.........%...L....%.......#
#####.#####...g....%%%%%%%%#
    #.#   %........%
    #.#   %%%%XX%%%%
    #.#
    #.#
  ###.###
  #.....#
  #..r..#
  #t.L.t#
  #######
""",
    "boiler-hall": """
################################
#P....#.....................#..#
#.....#....L.......====.....#..#
#..a..........t....=..=..g.....#
#.....#............=h.=........#
#..L..#............==.=...L....#
#.....#.....................#..#
###.#######.#######.#########B##
  #.#     #.#     #.#       #.#
  #.#   ###.###   #.#   #####.####
  #.#   |.....|   #.#   #........#
  #.#   |..W..|   #.#   #..s..L..#
  #.#   |..L..|   #.#   #........#
  #.#   |.c.a.|   #.#   #...s....#
  #.#   |||.|||   #.#   #..h.....#
  #.#     #.#     #.#   #...XX...#
  #.#######.#######.#   #######g##
  #.................#         #.#
  #..t....L....b....#         ###
  #.....h......t....#
  ###################
""",
    "mainspring": """
##################################
#P....#....................#.....#
#..L..|....L..........L....|..b..#
#.....|..==..........==....R..s..#
#..a..|..==....g.....==....|.....#
#.....|....................|..L..#
#.....|.........##.........|..c..#
###.###...t.....##.....t...#######
  #.# |....................|
  #.# |....s.....L......c..|
  #.# |..==............==..|
  #.# |..==...h....g...==..|
  #.# |....................|
  #.# ||||.|||||||||||||B|||
  #.######.##          #.#
  #.........#        ###.#####
  #..L..r...#        #.......#
  #...t..a..#        #.s...s.#
  #####.#####        #...L...#
      #.#            #.......#
     ##.##           ####.####
     #...#              #.#   
     #.h.#         %%%%%%.%%%%%%
     #####         %...........%
                   %..L...g....%
                   %....h......%
                   %%%%%XXX%%%%%
""",
}

WALLS = {"#": "brass", "%": "rust", "=": "stone", "|": "pipes", "R": "gate-red", "B": "gate-blue", "X": "exit"}
THINGS = {
    "P": ("start", None), "t": ("ticker", "foe"), "s": ("stomper", "foe"), "g": ("gazer", "foe"),
    "h": ("tonic", "item"), "a": ("rivets", "item"), "c": ("shells", "item"), "W": ("scatter", "item"),
    "r": ("cog-red", "item"), "b": ("cog-blue", "item"), "L": ("lamp", "lamp"),
}
CELL = 2
# Which way the player faces at the start (yaw: 0 looks to -z, -1.5708 to +x).
START_YAW = {"intake": -1.5708, "boiler-hall": 3.1416, "mainspring": -1.5708}


def parse(text):
    rows = [r for r in text.strip("\n").split("\n")]
    w = max(len(r) for r in rows)
    rows = [r.ljust(w) for r in rows]
    walls, things = [], []
    for y, r in enumerate(rows):
        line = ""
        for x, ch in enumerate(r):
            if ch in THINGS:
                things.append((ch, x, y))
                line += "."
            elif ch == ".":
                line += "."
            elif ch in WALLS:
                line += ch
            else:
                line += " "
        walls.append(line)
    return walls, things


def check(name, walls, things):
    h, w = len(walls), len(walls[0])
    for y in range(h):
        for x in range(w):
            if walls[y][x] == ".":
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if not (0 <= xx < w and 0 <= yy < h) or walls[yy][xx] == " ":
                        raise SystemExit(f"{name}: open cell {x},{y} leaks to the outside")
    start = [(x, y) for ch, x, y in things if ch == "P"]
    assert len(start) == 1, f"{name}: one start"

    def reach(open_gates):
        seen = {start[0]}
        q = deque([start[0]])
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c = (x + dx, y + dy)
                ch = walls[c[1]][c[0]]
                if c not in seen and (ch == "." or ch in open_gates):
                    seen.add(c)
                    q.append(c)
        return seen

    # Open the gates as their cogs come within reach; the exit must touch an open cell.
    gates = set()
    while True:
        seen = reach(gates)
        got = {("R" if ch == "r" else "B") for ch, x, y in things if ch in "rb" and (x, y) in seen}
        if got <= gates:
            break
        gates |= got
    exits = [(x, y) for y in range(h) for x in range(w) if walls[y][x] == "X"]
    ok = any((x + dx, y + dy) in seen for x, y in exits for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    assert ok, f"{name}: the exit can't be reached"
    lost = [(ch, x, y) for ch, x, y in things if (x, y) not in seen]
    assert not lost, f"{name}: things out of reach: {lost}"
    return len(seen)


def world(x, y, height=0):
    return [x * CELL + CELL / 2, height, y * CELL + CELL / 2]


def yaml_scene(name, walls, things):
    out = [f"# {name}: written by tools/brassdeep_levels.py, then edited in the scene editor.",
           "# One wall cell is 2 x 2 world units: cell (col, row) is centred on x = col * 2 + 1, z = row * 2 + 1.",
           "format: 2", "size: [%d, %d]" % (len(walls[0]) * 16, len(walls) * 16), "layers:",
           "- tilemap: walls", "  sheet: map", "  tile: 16", "  rows:"]
    out += [f"  - '{r}'" for r in walls]
    legend = ", ".join(f"'{k}': {v}" for k, v in WALLS.items())
    out += [f"  legend: {{{legend}, '.': null, ' ': null}}", "entities:"]
    count = {}
    for ch, x, y in sorted(things, key=lambda t: (t[2], t[1])):
        kind, tag = THINGS[ch]
        count[kind] = count.get(kind, 0) + 1
        ident = kind if kind == "start" else f"{kind}{count[kind]}"
        height = 2.2 if kind == "lamp" else 0
        p = world(x, y, height)
        pos = "[%g, %g, %g]" % tuple(p)
        if kind == "start":
            out.append(f"- {{id: start, pos: {pos}, rot: {START_YAW[name]}, tags: [start]}}")
        else:
            out.append(f"- {{id: {ident}, prefab: {kind}, pos: {pos}}}")
    return "\n".join(out) + "\n"


PREFABS = {
    "ticker": "look: {mesh: ticker-0, unlit: true}\ntags: [foe]\nprops: {kind: ticker}\n",
    "stomper": "look: {mesh: stomper-0, unlit: true}\ntags: [foe]\nprops: {kind: stomper}\n",
    "gazer": "look: {mesh: gazer-0, unlit: true}\ntags: [foe]\nprops: {kind: gazer}\n",
    "lamp": "look: {mesh: lamp, unlit: true}\ntags: [lamp]\nprops: {radius: 9, color: '#ffd890'}\n",
}
for item in ("tonic", "rivets", "shells", "scatter", "cog-red", "cog-blue"):
    PREFABS[item] = f"look: {{mesh: {item}, unlit: true}}\ntags: [item]\nprops: {{kind: {item}}}\n"


def main():
    (GAME / "scenes").mkdir(parents=True, exist_ok=True)
    (GAME / "prefabs").mkdir(parents=True, exist_ok=True)
    for name, text in LEVELS.items():
        walls, things = parse(text)
        n = check(name, walls, things)
        (GAME / "scenes" / f"{name}.yaml").write_text(yaml_scene(name, walls, things))
        print(f"{name}: {len(walls[0])} x {len(walls)} cells, {n} reachable, {len(things)} things")
    for name, body in PREFABS.items():
        (GAME / "prefabs" / f"{name}.yaml").write_text(body)


if __name__ == "__main__":
    main()
