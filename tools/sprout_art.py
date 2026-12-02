#!/usr/bin/env python3
"""Draw Sprout's pixel art and sounds.

Stands in for the artist: it writes what Aseprite's File > Export Sprite Sheet
would write for the hero (a PNG plus a JSON Array with tags and a pivot slice),
the tile sheet with its atlas, a nine-slice UI panel, a parallax hill strip,
and the sound effects and music loop as WAV files.

    python3 tools/sprout_art.py sprout

Run it from the repo root; it overwrites the files under the game folder.
The hero's atlas and clips are then made by the engine's aseprite-import:

    gay-engine edit sprout --cmd '[{cmd: aseprite-import, file: aseprite/hero.json}]'
"""

import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "sprout")

# A small palette, picked for this game.
INK = (26, 28, 44, 255)
SEED = (236, 214, 160, 255)
SEED_D = (190, 158, 104, 255)
LEAF = (110, 200, 90, 255)
LEAF_D = (60, 140, 70, 255)
CHEEK = (240, 140, 130, 255)
GRASS = (98, 186, 84, 255)
GRASS_D = (60, 140, 70, 255)
DIRT = (140, 96, 64, 255)
DIRT_D = (108, 72, 52, 255)
STONE = (120, 128, 150, 255)
STONE_D = (84, 90, 112, 255)
BRICK = (170, 84, 72, 255)
BRICK_D = (120, 56, 52, 255)
WOOD = (176, 122, 69, 255)
WOOD_D = (128, 86, 50, 255)
GOLD = (255, 213, 74, 255)
GOLD_D = (210, 150, 40, 255)
SLUG = (176, 110, 210, 255)
SLUG_D = (120, 70, 160, 255)
WHITE = (240, 240, 232, 255)
RED = (224, 72, 80, 255)
CLEAR = (0, 0, 0, 0)


def px(d, pts, c):
    for x, y in pts:
        d.point((x, y), fill=c)


# --- the hero: 16x16 frames -------------------------------------------------

def hero_frame(kind, i):
    im = Image.new("RGBA", (16, 16), CLEAR)
    d = ImageDraw.Draw(im)
    bob = 0
    squash = 0
    if kind == "idle":
        bob = i  # breathe
    if kind == "run":
        bob = [0, 1, 0, 1][i]
    if kind == "jump":
        squash = -1
    if kind == "fall":
        squash = 0
    top = 6 + bob - squash
    # body: a seed
    d.ellipse((3, top, 12, 15), fill=SEED, outline=INK)
    d.line((4, 13, 11, 13), fill=SEED_D)
    # eyes and cheeks
    ey = top + 3
    if kind == "hurt":
        px(d, [(6, ey), (5, ey - 1), (7, ey + 1), (9, ey), (10, ey - 1), (8, ey + 1)], INK)
    else:
        px(d, [(6, ey), (6, ey + 1), (9, ey), (9, ey + 1)], INK)
    px(d, [(5, ey + 2), (10, ey + 2)], CHEEK)
    # the sprout on top: a stem and two leaves
    d.line((7, top - 3, 7, top), fill=LEAF_D)
    up = kind in ("jump", "fall")
    flap = (i % 2) if kind == "fall" else 0
    if up:
        d.polygon([(7, top - 3), (3, top - 6 + flap), (5, top - 2)], fill=LEAF, outline=LEAF_D)
        d.polygon([(8, top - 3), (12, top - 6 + flap), (10, top - 2)], fill=LEAF, outline=LEAF_D)
    else:
        sway = [0, 1, 0, -1][i % 4] if kind == "run" else 0
        d.polygon([(7, top - 2), (2 + sway, top - 4), (4, top - 1)], fill=LEAF, outline=LEAF_D)
        d.polygon([(8, top - 3), (13 + sway, top - 5), (11, top - 2)], fill=LEAF, outline=LEAF_D)
    # feet
    if kind == "run":
        f = [(4, 9), (5, 10), (4, 10), (6, 9)][i]
        d.line((f[0], 15, f[0] + 1, 15), fill=INK)
        d.line((f[1] + 4, 15, f[1] + 5, 15), fill=INK)
    elif kind in ("jump", "fall"):
        px(d, [(5, 15), (10, 15)], INK)
    else:
        d.line((4, 15, 5, 15), fill=INK)
        d.line((10, 15, 11, 15), fill=INK)
    if kind == "hurt" and i == 0:
        # flash white
        for y in range(16):
            for x in range(16):
                p = im.getpixel((x, y))
                if p[3]:
                    im.putpixel((x, y), WHITE if p != INK else RED)
    return im


HERO_TAGS = [
    ("idle", 2, 400, "pingpong", None),
    ("run", 4, 100, "forward", None),
    ("jump", 1, 100, "forward", None),
    ("fall", 2, 120, "forward", None),
    ("hurt", 2, 80, "forward", "3"),
]


def write_hero():
    frames = []
    for name, n, dur, _, _ in HERO_TAGS:
        for i in range(n):
            frames.append((hero_frame(name, i), dur))
    sheet = Image.new("RGBA", (16 * len(frames), 16), CLEAR)
    out_frames = []
    for i, (im, dur) in enumerate(frames):
        sheet.paste(im, (i * 16, 0))
        out_frames.append({
            "filename": f"sprout {i}.aseprite",
            "frame": {"x": i * 16, "y": 0, "w": 16, "h": 16},
            "rotated": False, "trimmed": False,
            "spriteSourceSize": {"x": 0, "y": 0, "w": 16, "h": 16},
            "sourceSize": {"w": 16, "h": 16},
            "duration": dur,
        })
    tags = []
    at = 0
    for name, n, _, direction, repeat in HERO_TAGS:
        t = {"name": name, "from": at, "to": at + n - 1, "direction": direction, "color": "#000000ff"}
        if repeat:
            t["repeat"] = repeat
        tags.append(t)
        at += n
    meta = {
        "app": "https://www.aseprite.org/", "version": "1.3.7-x64",
        "image": "../assets/hero.png", "format": "RGBA8888",
        "size": {"w": sheet.width, "h": 16}, "scale": "1",
        "frameTags": tags,
        "layers": [{"name": "Layer 1", "opacity": 255, "blendMode": "normal"}],
        "slices": [{"name": "feet", "color": "#0000ffff", "keys": [
            {"frame": 0, "bounds": {"x": 4, "y": 15, "w": 8, "h": 1}, "pivot": {"x": 4, "y": 1}}]}],
    }
    (GAME / "assets").mkdir(parents=True, exist_ok=True)
    (GAME / "aseprite").mkdir(parents=True, exist_ok=True)
    sheet.save(GAME / "assets" / "hero.png")
    frames[0][0].resize((32, 32), Image.NEAREST).save(GAME / "assets" / "icon.png")
    (GAME / "aseprite" / "hero.json").write_text(json.dumps({"frames": out_frames, "meta": meta}, indent=1) + "\n")


# --- tiles ------------------------------------------------------------------

def tile_grass(d):
    d.rectangle((0, 0, 15, 15), fill=DIRT)
    for x in range(16):
        h = 4 + (x * 7 % 3 == 0)
        d.line((x, 0, x, h), fill=GRASS)
        d.point((x, h + 1), fill=GRASS_D)
    px(d, [(3, 9), (10, 12), (13, 7), (6, 13)], DIRT_D)


def tile_dirt(d):
    d.rectangle((0, 0, 15, 15), fill=DIRT)
    px(d, [(3, 3), (10, 5), (13, 10), (6, 12), (1, 8), (8, 9)], DIRT_D)


def tile_stone(d):
    d.rectangle((0, 0, 15, 15), fill=STONE)
    d.rectangle((0, 0, 15, 15), outline=STONE_D)
    d.line((0, 7, 15, 7), fill=STONE_D)
    d.line((7, 0, 7, 7), fill=STONE_D)
    d.line((3, 8, 3, 15), fill=STONE_D)
    d.line((11, 8, 11, 15), fill=STONE_D)


def tile_brick(d):
    d.rectangle((0, 0, 15, 15), fill=BRICK)
    for y in (3, 7, 11, 15):
        d.line((0, y, 15, y), fill=BRICK_D)
    for row, y in enumerate((0, 4, 8, 12)):
        off = 0 if row % 2 == 0 else 4
        for x in range(off, 16, 8):
            d.line((x, y, x, y + 2), fill=BRICK_D)


def tile_spikes(d):
    for i in range(4):
        x = i * 4
        d.polygon([(x, 15), (x + 2, 6), (x + 3, 15)], fill=WHITE, outline=STONE_D)


def tile_plank(d):
    d.rectangle((0, 0, 15, 5), fill=WOOD, outline=WOOD_D)
    px(d, [(4, 2), (11, 2)], WOOD_D)


def tile_crate(d):
    d.rectangle((0, 0, 15, 15), fill=WOOD, outline=WOOD_D)
    d.rectangle((2, 2, 13, 13), outline=WOOD_D)
    d.line((2, 2, 13, 13), fill=WOOD_D)
    d.line((13, 2, 2, 13), fill=WOOD_D)


def tile_flag(d):
    d.line((3, 0, 3, 15), fill=STONE_D)
    d.polygon([(4, 1), (14, 4), (4, 8)], fill=RED, outline=BRICK_D)


def tile_pole(d):
    d.line((3, 0, 3, 15), fill=STONE_D)
    d.rectangle((1, 13, 5, 15), fill=STONE)


def tile_seed(i):
    def f(d):
        w = [5, 3, 1, 3][i]
        d.ellipse((8 - w, 3, 8 + w - 1, 13), fill=GOLD, outline=GOLD_D)
        if w > 2:
            d.point((8 - w + 2, 6), fill=WHITE)
    return f


def tile_slug(i):
    def f(d):
        stretch = i
        d.ellipse((1 - stretch, 8, 14 + stretch, 15), fill=SLUG, outline=SLUG_D)
        d.ellipse((1 - stretch, 6, 7, 13), fill=SLUG, outline=SLUG_D)
        d.line((2, 6, 1, 3), fill=SLUG_D)
        d.line((5, 6, 6, 3), fill=SLUG_D)
        px(d, [(3, 9), (5, 9)], INK)
    return f


def tile_check(on):
    def f(d):
        d.line((7, 3, 7, 15), fill=WOOD_D)
        d.rectangle((5, 13, 9, 15), fill=STONE)
        c = LEAF if on else STONE
        d.ellipse((4, 0, 11, 6), fill=c, outline=INK)
    return f


def tile_bush(d):
    d.ellipse((0, 6, 9, 15), fill=GRASS, outline=GRASS_D)
    d.ellipse((6, 4, 15, 15), fill=GRASS, outline=GRASS_D)


def tile_flower(d):
    d.line((8, 9, 8, 15), fill=LEAF_D)
    d.ellipse((5, 4, 11, 10), fill=CHEEK)
    d.point((8, 7), fill=GOLD)


def tile_sign(d):
    d.line((8, 8, 8, 15), fill=WOOD_D)
    d.rectangle((2, 2, 13, 9), fill=WOOD, outline=WOOD_D)
    d.line((4, 5, 11, 5), fill=WOOD_D)


def tile_cloud(d):
    d.ellipse((0, 6, 9, 13), fill=WHITE)
    d.ellipse((5, 3, 15, 13), fill=WHITE)


def tile_mossy(d):
    tile_stone(d)
    for x in range(0, 16, 3):
        d.line((x, 0, x, 2 + (x % 2)), fill=GRASS)


def tile_bg_wall(d):
    d.rectangle((0, 0, 15, 15), fill=(54, 58, 82, 255))
    d.line((0, 7, 15, 7), fill=(44, 46, 68, 255))
    d.line((7, 0, 7, 7), fill=(44, 46, 68, 255))
    d.line((3, 8, 3, 15), fill=(44, 46, 68, 255))


TILES = [
    ("grass", tile_grass), ("dirt", tile_dirt), ("stone", tile_stone), ("brick", tile_brick),
    ("spikes", tile_spikes), ("plank", tile_plank), ("crate", tile_crate), ("flag", tile_flag),
    ("seed-0", tile_seed(0)), ("seed-1", tile_seed(1)), ("seed-2", tile_seed(2)), ("seed-3", tile_seed(3)),
    ("slug-0", tile_slug(0)), ("slug-1", tile_slug(1)), ("check-off", tile_check(False)), ("check-on", tile_check(True)),
    ("bush", tile_bush), ("flower", tile_flower), ("sign", tile_sign), ("cloud", tile_cloud),
    ("pole", tile_pole), ("mossy", tile_mossy), ("backwall", tile_bg_wall),
]


def write_tiles():
    cols = 8
    rows = (len(TILES) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * 16, rows * 16), CLEAR)
    regions = {}
    for i, (name, draw) in enumerate(TILES):
        im = Image.new("RGBA", (16, 16), CLEAR)
        draw(ImageDraw.Draw(im))
        x, y = (i % cols) * 16, (i // cols) * 16
        sheet.paste(im, (x, y))
        regions[name] = [x, y, 16, 16]
    sheet.save(GAME / "assets" / "tiles.png")
    (GAME / "assets" / "tiles.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")


def write_ui():
    im = Image.new("RGBA", (16, 16), CLEAR)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 15, 15), radius=3, fill=(30, 34, 54, 235), outline=(236, 214, 160, 255))
    d.line((3, 2, 12, 2), fill=(70, 76, 110, 255))
    im.save(GAME / "assets" / "ui.png")
    atlas = {"regions": {"panel": {"rect": [0, 0, 16, 16], "slice": [4, 4, 4, 4]}}}
    (GAME / "assets" / "ui.atlas.json").write_text(json.dumps(atlas, indent=1) + "\n")


def write_hills():
    w, h = 320, 90
    for name, base, col, amp, seed in (("hills-far", 40, (66, 104, 120, 255), 14, 3),
                                       ("hills-near", 56, (72, 132, 96, 255), 18, 7)):
        im = Image.new("RGBA", (w, h), CLEAR)
        d = ImageDraw.Draw(im)
        for x in range(w):
            t = x / w * 2 * math.pi
            y = base - amp * (0.6 * math.sin(t * 2 + seed) + 0.4 * math.sin(t * 3 + seed * 2))
            d.line((x, int(y), x, h), fill=col)
        im.save(GAME / "assets" / f"{name}.png")


# --- sounds -----------------------------------------------------------------

RATE = 22050


def write_wav(name, samples):
    (GAME / "assets").mkdir(parents=True, exist_ok=True)
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def square(f, t):
    return 1.0 if (t * f) % 1 < 0.5 else -1.0


def tone(freqs, secs, vol=0.3, wave_fn=square, decay=4.0):
    out = []
    n = int(secs * RATE)
    for i in range(n):
        t = i / RATE
        k = i / n
        f = freqs[0] + (freqs[1] - freqs[0]) * k
        out.append(vol * wave_fn(f, t) * math.exp(-decay * k))
    return out


def noise(secs, vol=0.3, decay=6.0):
    rnd = random.Random(1)
    n = int(secs * RATE)
    return [vol * (rnd.random() * 2 - 1) * math.exp(-decay * i / n) for i in range(n)]


def notes(seq, step, vol=0.15):
    out = []
    for f in seq:
        if f:
            out += tone((f, f), step, vol, decay=2.5)
        else:
            out += [0.0] * int(step * RATE)
    return out


def write_sounds():
    write_wav("jump", tone((300, 640), 0.14, 0.25, decay=2))
    write_wav("seed", tone((988, 988), 0.06, 0.2, decay=1) + tone((1319, 1319), 0.12, 0.2))
    write_wav("hurt", [a + b for a, b in zip(noise(0.3, 0.3), tone((300, 80), 0.3, 0.2))])
    write_wav("stomp", tone((220, 90), 0.12, 0.35, decay=3))
    write_wav("check", notes([523, 659, 784], 0.08, 0.2))
    write_wav("win", notes([523, 659, 784, 1047, 0, 784, 1047], 0.11, 0.2))
    write_wav("select", tone((660, 660), 0.05, 0.15, decay=3))
    # The music: 8 bars of a bouncy loop, melody over a bass line.
    C, D, E, F, G, A, B = 262, 294, 330, 349, 392, 440, 494
    melody = [E, G, A, G, E, 0, D, E, C, E, G, E, D, 0, C, 0,
              E, G, A, B, A, G, E, G, F, A, G, E, D, E, C, 0]
    bass = [C / 2, 0, G / 2, 0, A / 2, 0, F / 2, 0] * 4
    step = 0.2
    m = notes(melody, step, 0.12)
    b = []
    for f in bass:
        b += tone((f, f), step, 0.12, wave_fn=lambda f, t: math.sin(2 * math.pi * f * t), decay=1.5) if f else [0.0] * int(step * RATE)
    n = min(len(m), len(b))
    write_wav("music", [m[i] + b[i] for i in range(n)])


if __name__ == "__main__":
    write_hero()
    write_tiles()
    write_ui()
    write_hills()
    write_sounds()
    print("wrote art and sounds under", GAME)
