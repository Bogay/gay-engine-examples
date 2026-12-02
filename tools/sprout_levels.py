#!/usr/bin/env python3
"""Write Sprout's level files from one ASCII map per level.

Each level is drawn here as a single picture; this splits it into the scene
file's three tilemap layers (back, ground and the hidden `things` markers)
and its entities. After that the scene files are the source: edit them in
`gay-engine edit sprout` (Tiles tool) or by hand, and only rerun this to
start a level over.

    python3 tools/sprout_levels.py sprout
"""

import sys
from pathlib import Path

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "sprout")

GROUND = {"#": "grass", "=": "dirt", "o": "stone", "m": "mossy", "b": "brick", "^": "spikes", "-": "plank"}
BACK = {"B": "bush", "f": "flower", "S": "sign", "w": "backwall", "C": "cloud"}
THINGS = {"*": "seed", "s": "slug", "c": "check", "F": "flag", "@": "start"}
# Entities: X a crate, P a moving platform (its path is given per level below).
ENTITY = {"X", "P"}

LEVELS = {
    "level1": {
        "title": "Meadow",
        "hint": "Collect seeds, hop on slugs, reach the flag.",
        "map": r"""
....C...........................C...........................C..................C......
......................................................................................
.....................................***..............................................
...................................-----.................*.*.*........................
......................................................#######.........................
..........*.*.*..............-----.......C.....-----..=======..........*.*............
...S.....#######......................................................#####.B......F..
.@......#=======#..f.......................***.....f.....c............=====......#####
########=========#####....s.....##############...s....#######....#############.##=====
======================##########==============########=======....=============.=======
=============================================================^^^^=============^=======
======================================================================================
""",
    },
    "level2": {
        "title": "Quarry",
        "hint": "Push crates. Ride the lifts.",
        "map": r"""
oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo
o.................................................................................o.....o
o...........................***.................................***...............o..F..o
o.................................................................................o.oooo
o...............................................*..*..*...........................o....o
o........................................................................*.*..........o
o.@...............ooo.........P.......c........oooooooo.....P.....oooo................oo
o.........*.*...........................................................................
ooooo...X........ooo.....................oooooo..........................oooooooooo.oooo
ooooooooooooo..X.oooo..................ooooooooo....s.......ooo..........o........o.oooo
ooooooooooooooooooooo^^^^^^^^^^^^^^^^^^oooooooooooooooooo^^^^^^^^^^^^^^^^o..s.....o.oooo
oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo
""",
        "platforms": {"P": [[0, -48], 2.5]},
    },
    "level3": {
        "title": "Old Tower",
        "hint": "Climb in the dark. Watch for spikes.",
        "dark": True,
        "map": r"""
bbbbbbbbbbbbbbbbbbbbbbbb
bwwwwwwwwwwwwwwwwwwwwwwb
bwwwwwwwwwwFwwwwwwwwwwwb
bwwwwwwwwwbbbbwwwwwwwwwb
bwwww*wwwwwwwwwwwwww*wwb
bwwww--wwwwwwwwwwwwbbwwb
bww*wwwwwwwwwwwwwwwwwwwb
bwwbbbwwwwwww--wwwwwwwwb
bwwwwwwwwwwwwwwwwwwwwwwb
bwwwwwwwww---wwwww*wwwwb
bwwwwwwwwwwwwwwwwwbbbwwb
bwwwwwwcwwwwwwwwwwwwwwwb
bwwwbbbbbbbwwwwwwwwwwwwb
bwwwwwwwwwwwwwwwwwwwwwwb
bwww*wwwwwwwwwwwwwwwwwwb
bbbbbwwwwwwwwwwPwwwwwwwb
bwwwwwwwwwwwwwwwwwwwwwwb
bwwwwwwwwwwwwwwwwww--wwb
bwwwwwwww*wwwwwwwwwwwwwb
bwwwwwbbbbbbbwwwwwwwwwwb
bwwwwwwwwwwwwwwwwwwwwwwb
bwwbbwwwwwwwwwwwwwwwwwwb
bwwwwwwwwwwwwwwwbbbbwwwb
bwwwwwwwwwwwwwwwwwwwwwwb
bwwwwwwwwww*wwwwwwwwwwwb
bwwwwwwwwbbbbbwwwwwwwwwb
bww*wwwwwwwwwwwwwwwwwwwb
bwbbbbwwwwwwwwwwwwwwwwwb
bwwwwwwwwwwwwwwwwwwwwwwb
bwwwwwwwwwwwwwwwwwbbbwwb
bwwwwwwwwwwwswwwwwwwwwwb
bwwwwwwwwbbbbbbbwwwwwwwb
bww@wwwwwwwwwwwwwwwwwwwb
bbbbbbb^^^^bbbbbbbbbbbbb
""",
        "platforms": {"P": [[64, 0], 3]},
    },
}


def split(level):
    # In a dark level the back wall goes on behind markers, planks and spikes too.
    lines = [l for l in level["map"].strip("\n").split("\n")]
    width = max(len(l) for l in lines)
    lines = [l.ljust(width, ".") for l in lines]
    back, ground, things, ents = [], [], [], []
    fill = "w" if level.get("dark") else "."
    for y, line in enumerate(lines):
        b, g, t = [], [], []
        for x, ch in enumerate(line):
            b.append(ch if ch in BACK else (fill if ch in THINGS or ch in ENTITY or ch == "-" or ch == "^" else "."))
            g.append(ch if ch in GROUND else ".")
            t.append(ch if ch in THINGS else ".")
            if ch in ENTITY:
                ents.append((ch, x, y))
        back.append("".join(b))
        ground.append("".join(g))
        things.append("".join(t))
    return width, len(lines), back, ground, things, ents


def legend(d):
    return "{" + ", ".join(f"'{k}': {v}" for k, v in d.items()) + ", '.': null}"


def rows(rs):
    return "\n".join(f"  - '{r}'" for r in rs)


def write(name, level):
    w, h, back, ground, things, ents = split(level)
    dark = level.get("dark")
    out = [f"# {level['title']}: written by tools/sprout_levels.py, then edited as a scene file.",
           "format: 2",
           f"size: [{w * 16}, {h * 16}]",
           f"props: {{title: {level['title']}, hint: '{level['hint']}'}}"]
    if dark:
        out.append("ambient: '#30304a'")
    out += ["camera:",
            "  follow: hero",
            "  limits: tilemap",
            "  smoothing: 8",
            "  drag: [24, 20]",
            "  offset: [0, -16]",
            "  snap: true",
            "  shake: {max: 6, rot: 0.02}",
            "layers:"]
    if not dark:
        out += ["- {image: hills-far, y: 70, parallax: 0.2, repeat: x}",
                "- {image: hills-near, y: 100, parallax: 0.45, repeat: x}"]
    out += ["- tilemap: back", "  sheet: tiles", "  tile: 16", f"  legend: {legend(BACK)}", "  rows:", rows(back),
            "- tilemap: ground", "  sheet: tiles", "  tile: 16", f"  legend: {legend(GROUND)}", "  rows:", rows(ground),
            "- tilemap: things", "  hidden: true", "  sheet: tiles", "  tile: 16", f"  legend: {legend(THINGS)}", "  rows:", rows(things),
            "entities:",
            "# The hero is a character body; main.ys draws it. pos is set from the @ marker."]
    start = next((x, y) for y, r in enumerate(things) for x, c in enumerate(r) if c == "@")
    hero = f"- {{id: hero, prefab: hero, pos: [{start[0] * 16 + 8}, {start[1] * 16 + 8}]"
    hero += ", look: {light: 110, color: '#ffe0a0', energy: 1.1}}" if dark else "}"
    out.append(hero)
    n = {"X": 0, "P": 0}
    for ch, x, y in ents:
        n[ch] += 1
        if ch == "X":
            out.append(f"- {{id: crate{n[ch]}, prefab: crate, pos: [{x * 16 + 8}, {y * 16 + 8}]}}")
        if ch == "P":
            path, period = level["platforms"]["P"]
            out.append(f"- {{id: lift{n[ch]}, prefab: lift, pos: [{x * 16 + 8}, {y * 16 + 3}], "
                       f"props: {{path: {path}, period: {period}}}}}")
    (GAME / "scenes").mkdir(parents=True, exist_ok=True)
    (GAME / "scenes" / f"{name}.yaml").write_text("\n".join(out) + "\n")
    print(name, w, "x", h)


for name, level in LEVELS.items():
    write(name, level)
