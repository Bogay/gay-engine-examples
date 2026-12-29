#!/usr/bin/env python3
"""Does Eaveline still look as it did? Plays the same recordings with two versions and compares.

    python3 tools/town_shots.py [--was origin/main] [--gay path/to/gay] [--only ring,night]

Run it from this repository's top folder, with Pillow and PyYAML installed. A version is the folder as it is now, the other
the one in the commit --was names. The same recording gives the same pixels each time, so every
difference comes from the change. For each picture that differs, out/town-shots/ gets the old one, the new one and
where they differ, side by side. The exit code is 1 when any does. All pictures as they are now go on one sheet
out/town-shots/eaveline.png, to see that the plays still show what they are for.
"""
import argparse
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from PIL import Image, ImageChops, ImageDraw

MARKS = {"eaveline": "Eaveline town "}
OUT = Path("out/town-shots")

# A play begins with a town: a sample's name, or None for bare land. In Eaveline "taiwan/first"
# is a sample of another culture, and "taiwan/" its bare land. Then its steps, each one of
#   ("wait", ticks)   ("key", name)   ("wheel", steps)   ("turn", dx)
#   ("draw", tool's key, [x y] points the hand goes through)
#   ("hold", key, ticks)   ("move", x, y)   ("click", x, y)
# The recording hides the sheet's seals first; a play that is about them begins with ("key", "h").
RING = [(420, 300), (640, 250), (860, 300), (880, 460), (640, 540), (410, 460), (420, 302)]
PLAYS = {
    "first": ("first", [("wait", 420)]),
    "second": ("second", [("wait", 420), ("wheel", -4), ("wait", 60)]),
    "night": ("first", [("key", "n"), ("key", "n"), ("key", "r"), ("wait", 600)]),
    "close": ("first", [("wait", 240), ("wheel", 14), ("turn", 260), ("wait", 200)]),
    "street": (None, [("draw", "1", [(300, 330), (640, 300), (1000, 340)]), ("draw", "2", [(280, 420), (1010, 430)]),
                      ("draw", "2", [(640, 200), (650, 600)]), ("draw", "7", [(500, 300)]), ("wait", 300)]),
    "ring": (None, [("draw", "1", RING), ("draw", "2", [(640, 600), (640, 400)]), ("wait", 300)]),
    "water": (None, [("draw", "3", [(200, 420), (640, 380), (1100, 430)]), ("draw", "2", [(640, 220), (640, 600)]),
                     ("draw", "2", [(900, 250), (900, 380)]), ("draw", "1", [(300, 340), (560, 320)]), ("draw", "4", [(760, 520), (900, 540)]),
                     ("wait", 300)]),
    "slope": (None, [("draw", "-", [(520, 340), (760, 360)])] * 3 + [("draw", "4", [(420, 380), (640, 300), (860, 380)]), ("draw", "4", [(420, 470), (860, 470)]),
                     ("draw", "2", [(640, 620), (650, 330)]), ("wait", 300)]),
    "fence": (None, [("draw", "5", RING), ("draw", "6", [(300, 300), (330, 420)]), ("draw", "6", [(950, 330)]), ("wait", 300)]),
    "lone": (None, [("draw", "1", [(400, 300)]), ("draw", "1", [(640, 420)]), ("draw", "1", [(860, 300)]), ("draw", "7", [(860, 296)]), ("wait", 300)]),
    "changed": ("first", [("wait", 240), ("draw", "9", [(640, 330), (660, 400)]), ("draw", "8", [(420, 330), (470, 340)]), ("draw", "8", [(560, 250), (600, 260)]),
                          ("key", "ctrl+z"), ("key", "ctrl+z"), ("wait", 240)]),
    "rubbed": ("first", [("wait", 240), ("draw", "8", [(420, 330), (470, 340)]), ("draw", "8", [(560, 250), (600, 260)]), ("wait", 240)]),
    "growing": ("first", [("wait", 45)]),
    "turned": ("first", [("wait", 240), ("move", 500, 300), ("key", "f"), ("wait", 240)]),
    "follow": ("second", [("key", "h"), ("wait", 300), ("key", "v"), ("wait", 150)]),
    "seals": ("first", [("key", "h"), ("wait", 240), ("key", "f3"), ("move", 54, 180), ("wait", 5)]),
    "sheet": ("first", [("key", "h"), ("wait", 120), ("key", "b"), ("wait", 60)]),
    "hint": ("first", [("key", "h"), ("wait", 120), ("key", "b"), ("wait", 10), ("click", 334, 165), ("wait", 10)]),
}
# What only one of them has.
MORE = {
    "eaveline": {
        "castle": (None, [("draw", "0", RING), ("draw", "2", [(640, 620), (640, 420)]), ("wait", 400)]),
        "third": ("third", [("wait", 500)]),
        "pond": (None, [("draw", "3", RING), ("draw", "2", [(640, 180), (640, 620)]), ("wait", 300)]),
        "moat": (None, [("draw", "3", [(250, 440), (1040, 440)]), ("draw", "0", [(330, 350), (940, 350)]), ("draw", "2", [(640, 200), (640, 620)]), ("wait", 300)]),
        "summer": ("second", [("key", "t"), ("wait", 600)]),
        "autumn": ("second", [("key", "t"), ("key", "t"), ("key", "n"), ("key", "n"), ("wait", 600)]),
        "winter": ("first", [("key", "t"), ("key", "t"), ("key", "t"), ("wait", 600)]),
        "tablet": ("second", [("key", "h"), ("wait", 260), ("hold", "w", 35), ("hold", "a", 20), ("wait", 30), ("click", 636, 190), ("wait", 90)]),
        **{f"taiwan-{name}": (f"taiwan/{town or ''}", steps) for name, (town, steps) in PLAYS.items() if name in ("first", "night", "close", "street", "ring", "water", "slope", "fence", "follow", "sheet")},
        **{f"europe-{name}": (f"europe/{town or ''}", steps) for name, (town, steps) in PLAYS.items() if name in ("first", "second", "night", "close", "street", "ring", "water", "slope", "fence", "sheet")},
        "europe-lock": ("europe/", [("draw", "3", [(150, 420), (1100, 330)]), ("key", "-"), ("move", 480, 340), ("hold", "mouse-left", 130), ("wait", 60),
                                    ("draw", "1", [(610, 300), (740, 285)]), ("wait", 900)]),
        "europe-castle": ("europe/", [("draw", "0", RING), ("draw", "2", [(640, 620), (640, 420)]), ("wait", 400)]),
        **{f"venice-{name}": (f"venice/{town or ''}", steps) for name, (town, steps) in PLAYS.items() if name in ("first", "second", "night", "close", "street", "ring", "water", "slope", "fence", "lone", "sheet")},
        "venice-castle": ("venice/", [("draw", "3", [(250, 440), (1040, 440)]), ("draw", "0", RING), ("draw", "2", [(640, 620), (640, 400)]), ("wait", 400)]),
        "venice-winter": ("venice/first", [("key", "t"), ("key", "t"), ("key", "t"), ("wait", 600)]),
        **{f"yazd-{name}": (f"yazd/{town or ''}", steps) for name, (town, steps) in PLAYS.items() if name in ("first", "second", "night", "close", "street", "ring", "water", "slope", "fence", "lone", "sheet")},
        "yazd-castle": ("yazd/", [("draw", "0", RING), ("draw", "2", [(640, 620), (640, 420)]), ("wait", 400)]),
        **{f"dong-{name}": (f"dong/{town or ''}", steps) for name, (town, steps) in PLAYS.items() if name in ("first", "second", "night", "close", "street", "ring", "water", "slope", "fence", "lone", "sheet")},
        "dong-racks": ("dong/", [("draw", "0", RING), ("draw", "2", [(640, 180), (640, 300)]), ("wait", 300)]),
        "dong-autumn": ("dong/first", [("key", "t"), ("key", "t"), ("wait", 600)]),
        **{f"iceland-{name}": (f"iceland/{town or ''}", steps) for name, (town, steps) in PLAYS.items() if name in ("first", "second", "night", "close", "street", "ring", "water", "slope", "fence", "lone", "sheet")},
        "iceland-racks": ("iceland/", [("draw", "0", RING), ("draw", "2", [(640, 180), (640, 300)]), ("wait", 300)]),
        **{f"reef-{name}": (f"reef/{town or ''}", steps) for name, (town, steps) in PLAYS.items() if name in ("first", "second", "night", "close", "street", "ring", "water", "slope", "fence", "lone", "sheet")},
        **{f"santa-{name}": (f"santa/{town or ''}", steps) for name, (town, steps) in PLAYS.items() if name in ("first", "second", "night", "close", "street", "ring", "water", "slope", "fence", "lone", "sheet")},
        "santa-rink": ("santa/", [("draw", "0", RING), ("key", "n"), ("wait", 300)]),
        **{f"planet-{name}": (f"planet/{town or ''}", steps) for name, (town, steps) in PLAYS.items() if name in ("first", "second", "night", "close", "street", "ring", "water", "slope", "fence", "lone", "sheet")},
        "planet-pad": ("planet/", [("draw", "0", RING), ("wait", 300)]),
        "reef-wall": ("reef/", [("draw", "5", RING), ("draw", "2", [(640, 180), (640, 300)]), ("wait", 300)]),
        # The walk in first person, a little way along the street.
        **{f"{place}-stroll" if place else "stroll": (f"{place}/first" if place else "first", [("wait", 420), ("key", "c"), ("wait", 80), ("hold", "w", 60), ("wait", 20)])
           for place in ("", "taiwan", "europe", "venice", "yazd", "dong", "iceland", "reef", "santa", "planet")},
        **{style: ("first", [("key", "g")] * n + [("wait", 300)]) for n, style in enumerate(("poster", "litho", "gouache", "watercolour", "comic"), 1)},
        **{f"{place}-model" if place else "model": (f"{place}/first" if place else "second", [("wait", 420), ("key", "m"), ("wait", 5)])
           for place in ("", "taiwan", "europe", "venice", "yazd", "dong", "iceland", "reef", "santa", "planet")},
        "taiwan-litho": ("taiwan/first", [("key", "g"), ("wait", 300)]),
        "taiwan-tiles": ("taiwan/first", [("key", "h"), ("wait", 300), ("click", 119, 316), ("wait", 90)]),
    },
}


def town_text(game, town):
    """A sample town as the text a player pastes."""
    culture, _, name = (town or "").rpartition("/")
    data = {"v": 1, "lines": [], "trees": []} | ({"culture": culture} if culture else {})
    if name:
        data = yaml.safe_load(Path(game, f"data/{culture or 'towns'}.yaml").read_text())[name]
    return MARKS[game] + json.dumps(data)


def recording(game, play):
    """The play as an input recording: the seed's line, then one a tick."""
    town, steps = play
    lines, last = [{"seed": 1}], set()
    at = [640, 60]

    def tick(keys=(), paste=None, wheel=0, dx=0):
        nonlocal last
        now = set(keys)
        new, gone = now - last, last - now
        line = {"dt": 1 / 60, "tick": len(lines) - 1, "keys": dict.fromkeys(sorted(now), True),
                "pressed": dict.fromkeys(sorted(new), True), "released": dict.fromkeys(sorted(gone), True),
                "mouse": {"x": at[0], "y": at[1], "dx": dx, "dy": 0, "down": "mouse-left" in now, "pressed": "mouse-left" in new,
                          "released": "mouse-left" in gone, "wheel": wheel, "wheel-x": 0}}
        lines.append(line | ({"paste": paste} if paste else {}))
        last = now

    tick()
    tick(["h"])
    tick()
    tick(paste=town_text(game, town))
    for what, *rest in steps:
        if what == "wait":
            for _ in range(rest[0]):
                tick()
        elif what == "key":
            tick(rest[0].split("+"))
            tick()
        elif what == "hold":
            for _ in range(rest[1]):
                tick([rest[0]])
            tick()
        elif what in ("move", "click"):
            at[:] = rest
            tick()
            if what == "click":
                tick(["mouse-left"])
                tick()
        elif what == "wheel":
            tick(wheel=rest[0])
        elif what == "turn":
            for _ in range(20):
                tick(["mouse-right"], dx=rest[0] / 20)
            tick()
        else:
            tool, points = rest
            tick([tool])
            at[:] = points[0]
            tick()
            tick(["mouse-left"])
            for a, b in zip(points, points[1:]):
                n = max(2, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 12))
                for i in range(1, n + 1):
                    at[:] = [a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
                    tick(["mouse-left"])
            tick()
            at[:] = [640, 60]
            tick()
    return "\n".join(map(json.dumps, lines)) + "\n"


def shot(gay, folder, clicks, picture):
    run = subprocess.run([gay, "shot", str(folder), "--input", str(clicks), "--out", str(picture)], capture_output=True, text=True, timeout=180)
    if run.returncode or not Path(picture).exists() or re.search(r"game stopped|broken shader", run.stderr + run.stdout):
        sys.exit(f"{folder}, {Path(clicks).stem}:\n{run.stdout}{run.stderr}")
    return Image.open(picture).convert("RGB")


def main():
    args = argparse.ArgumentParser()
    args.add_argument("games", nargs="*", default=[])
    args.add_argument("--was", default="origin/main")
    args.add_argument("--gay", default="gay")
    args.add_argument("--only", default="")
    args = args.parse_args()
    only = set(filter(None, args.only.split(",")))
    jobs = [(game, name, play) for game in args.games or list(MARKS) for name, play in (PLAYS | MORE[game]).items() if not only or name in only]
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        packed = subprocess.run(["git", "archive", args.was, *{game for game, _, _ in jobs}], check=True, capture_output=True).stdout
        tarfile.open(fileobj=io.BytesIO(packed)).extractall(tmp / "was", filter="data")

        def compare(job):
            game, name, play = job
            clicks = tmp / f"{game}-{name}.jsonl"
            clicks.write_text(recording(game, play))
            was = shot(args.gay, tmp / "was" / game, clicks, tmp / f"{game}-{name}-was.png")
            now = shot(args.gay, game, clicks, tmp / f"{game}-{name}-now.png")
            apart = ImageChops.difference(was, now)
            count = sum(1 for p in zip(*[iter(apart.tobytes())] * 3) if any(p))
            if apart.getbbox():
                sheet = Image.new("RGB", (was.width * 3, was.height))
                for i, part in enumerate((was, now, apart.point(lambda v: min(255, v * 8)))):
                    sheet.paste(part, (i * was.width, 0))
                sheet.save(OUT / f"{game}-{name}.png")
            return f"{game} {name}: " + (f"{count} pixels differ, {OUT}/{game}-{name}.png" if apart.getbbox() else "the same"), bool(apart.getbbox()), now.resize((640, 360))

        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(compare, jobs))
    for game in {game for game, _, _ in jobs}:
        mine = [(name, small) for (other, name, _), (_, _, small) in zip(jobs, results) if other == game]
        sheet = Image.new("RGB", (640 * 4, 360 * ((len(mine) + 3) // 4)))
        for i, (name, small) in enumerate(mine):
            ImageDraw.Draw(small).text((8, 8), name, fill="red")
            sheet.paste(small, (i % 4 * 640, i // 4 * 360))
        sheet.save(OUT / f"{game}.png")
    print("\n".join(line for line, _, _ in results))
    sys.exit(any(apart for _, apart, _ in results))


if __name__ == "__main__":
    main()
