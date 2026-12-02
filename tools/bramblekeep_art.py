#!/usr/bin/env python3
"""Draw Bramblekeep's tiles, sprites and sounds.

    python3 tools/bramblekeep_art.py bramblekeep

Writes assets/tiles.png (+ atlas): the ground tiles; assets/sprites.png (+
atlas): the plants at three levels, the bugs (two frames, facing right; the
game turns them), the keep, the burrows, thorns and seeds; assets/icon.png;
and a few short WAV sounds.
"""

import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "bramblekeep")
A = GAME / "assets"

INK = (28, 26, 30, 255)
CLEAR = (0, 0, 0, 0)


def rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


GRASS, GRASS_D, GRASS_L = rgb("4f8a3c"), rgb("447a33"), rgb("5f9c48")
DIRT, DIRT_D = rgb("9a7a4e"), rgb("856841")
MUD, MUD_D = rgb("5e4a36"), rgb("4c3b2b")
WATER, WATER_L = rgb("3a6ea8"), rgb("6c9fd4")
ROCK, ROCK_D, ROCK_L = rgb("7b7f86"), rgb("5c5f66"), rgb("9ca0a6")


def speckle(d, base, dots, seed):
    d.rectangle((0, 0, 15, 15), fill=base)
    r = random.Random(seed)
    for _ in range(10):
        d.point((r.randrange(16), r.randrange(16)), fill=dots)


def t_grass(d):
    speckle(d, GRASS, GRASS_D, 1)
    for x, y in ((3, 5), (11, 10), (7, 13)):
        d.line((x, y, x, y - 2), fill=GRASS_L)


def t_grass_b(d):
    speckle(d, GRASS, GRASS_D, 2)


def t_flowers(d):
    t_grass_b(d)
    for (x, y), c in zip(((3, 3), (11, 5), (6, 10), (13, 13), (2, 13)),
                         ("f2e86d", "f4f4f4", "e98bd0", "f2e86d", "f4f4f4")):
        d.point((x, y), fill=rgb(c))
        d.point((x + 1, y), fill=rgb(c))


def t_dirt(d):
    speckle(d, DIRT, DIRT_D, 3)


def t_mud(d):
    speckle(d, MUD, MUD_D, 4)
    d.ellipse((3, 4, 8, 7), fill=MUD_D)
    d.ellipse((9, 10, 13, 12), fill=MUD_D)


def t_water(frame):
    def f(d):
        d.rectangle((0, 0, 15, 15), fill=WATER)
        for y in (3, 9):
            x0 = (frame * 4 + y) % 16
            d.line((x0, y, x0 + 4, y), fill=WATER_L)
            d.line((x0 - 12, y + 3, x0 - 9, y + 3), fill=WATER_L)
    return f


def t_rock(d):
    d.rectangle((0, 0, 15, 15), fill=GRASS_D)
    d.polygon([(1, 13), (3, 4), (8, 1), (13, 3), (15, 12), (10, 15), (3, 15)], fill=ROCK, outline=ROCK_D)
    d.line((5, 5, 9, 3), fill=ROCK_L)


TILES = [("grass", t_grass), ("flowers", t_flowers), ("dirt", t_dirt), ("mud", t_mud),
         ("water", t_water(0)), ("water-1", t_water(1)), ("rock", t_rock), ("grass-b", t_grass_b)]


def pips(d, lv, col):
    for i in range(lv + 1):
        d.rectangle((2 + i * 4, 13, 3 + i * 4, 14), fill=col)


def pad(d):
    d.ellipse((1, 2, 14, 15), fill=(40, 52, 30, 140))


def p_hedge(lv):
    def f(d):
        g = [rgb("2f6b2a"), rgb("2a7d36"), rgb("348f40")][lv]
        d.rectangle((1, 2, 14, 14), fill=g, outline=INK)
        for x, y in ((4, 5), (10, 4), (7, 9), (12, 10), (3, 11)):
            d.point((x, y), fill=rgb("5fbf5a"))
    return f


def p_thorn(lv):
    def f(d):
        pad(d)
        d.ellipse((3, 3, 12, 12), fill=rgb("3f7a2c"), outline=INK)
        n = 5 + lv * 2
        for i in range(n):
            a = i * 2 * math.pi / n
            d.line((7.5 + 4 * math.cos(a), 7.5 + 4 * math.sin(a), 7.5 + 7 * math.cos(a), 7.5 + 7 * math.sin(a)), fill=rgb("d8d0a0"))
        d.ellipse((6, 6, 9, 9), fill=rgb("c03a4a"))
        pips(d, lv, rgb("f2e86d"))
    return f


def p_gourd(lv):
    def f(d):
        pad(d)
        c = [rgb("d9822b"), rgb("e46f1f"), rgb("f05a24")][lv]
        d.ellipse((2, 4, 13, 13), fill=c, outline=INK)
        d.line((7, 5, 7, 12), fill=rgb("a8521a"))
        d.line((7, 4, 9, 1), fill=rgb("3f7a2c"), width=2)
        pips(d, lv, rgb("f2e86d"))
    return f


def p_mint(lv):
    def f(d):
        pad(d)
        c = [rgb("8fe0d0"), rgb("a6ecf0"), rgb("c8f4ff")][lv]
        d.polygon([(7, 1), (12, 7), (7, 13), (3, 7)], fill=c, outline=INK)
        d.line((7, 3, 7, 11), fill=rgb("4fa8a0"))
        pips(d, lv, rgb("ffffff"))
    return f


def p_firefly(lv):
    def f(d):
        pad(d)
        d.rectangle((4, 3, 11, 12), fill=rgb("4a3b2a"), outline=INK)
        c = [rgb("f5e26a"), rgb("ffe95a"), rgb("fff4a0")][lv]
        d.rectangle((5, 5, 10, 10), fill=c)
        d.line((7, 1, 8, 1), fill=INK)
        pips(d, lv, rgb("ffffff"))
    return f


def bug(body, dark, legs, frame, big=False, shape="oval"):
    def f(d):
        k = 1 if frame else -1
        for x in (5, 8, 11):
            d.line((x, 4, x + k, 1), fill=legs)
            d.line((x, 11, x - k, 14), fill=legs)
        if shape == "oval":
            d.ellipse((2, 4, 13, 11), fill=body, outline=INK)
            d.line((4, 7, 11, 7), fill=dark)
            d.ellipse((12, 6, 15, 9), fill=dark)
        elif shape == "ant":
            for x0 in (2, 6, 10):
                d.ellipse((x0, 5, x0 + 4, 10), fill=body, outline=INK)
        if big:
            d.line((14, 5, 16, 3), fill=legs, width=2)
            d.line((14, 10, 16, 12), fill=legs, width=2)
    return f


def snail(frame):
    def f(d):
        d.ellipse((1 + frame, 10, 15, 14), fill=rgb("c7b38a"), outline=INK)
        d.ellipse((2, 2, 12, 12), fill=rgb("9a5b3a"), outline=INK)
        d.arc((4, 4, 10, 10), 0, 300, fill=rgb("e0b080"))
        d.line((13, 10, 15, 7), fill=INK)
    return f


def moth(frame):
    def f(d):
        w = 6 if frame else 4
        d.ellipse((4, 8 - w, 10, 7), fill=rgb("d8c8e8"), outline=INK)
        d.ellipse((4, 8, 10, 8 + w), fill=rgb("d8c8e8"), outline=INK)
        d.ellipse((6, 6, 13, 9), fill=rgb("6a5a7a"), outline=INK)
    return f


def keep(d):
    d.rectangle((2, 6, 29, 30), fill=rgb("b8a27a"), outline=INK)
    for x in range(2, 30, 6):
        d.rectangle((x, 2, x + 3, 6), fill=rgb("b8a27a"), outline=INK)
    d.rectangle((12, 18, 19, 30), fill=rgb("5a3a24"), outline=INK)
    d.ellipse((13, 9, 18, 14), fill=rgb("f2e86d"), outline=INK)
    d.line((5, 24, 9, 24), fill=rgb("5fbf5a"), width=2)
    d.line((22, 22, 27, 22), fill=rgb("5fbf5a"), width=2)


def burrow(d):
    d.ellipse((1, 3, 14, 14), fill=rgb("5a4030"), outline=INK)
    d.ellipse((4, 6, 11, 12), fill=rgb("1a1210"))


def dot(c, r):
    def f(d):
        d.ellipse((8 - r, 8 - r, 7 + r, 7 + r), fill=c)
    return f


def thorn_bolt(d):
    d.polygon([(2, 7), (13, 8), (2, 9)], fill=rgb("e8e0b0"), outline=INK)


def white(d):
    d.rectangle((0, 0, 15, 15), fill=(255, 255, 255, 255))


SPRITES = []
for kind, fn in (("hedge", p_hedge), ("thorn", p_thorn), ("gourd", p_gourd), ("mint", p_mint), ("firefly", p_firefly)):
    for lv in range(3):
        SPRITES.append((f"{kind}-{lv}", fn(lv), 16))
for fr in range(2):
    SPRITES += [
        (f"beetle-{fr}", bug(rgb("a8323a"), rgb("6a1c22"), INK, fr), 16),
        (f"ant-{fr}", bug(rgb("3a2a22"), INK, INK, fr, shape="ant"), 16),
        (f"snail-{fr}", snail(fr), 16),
        (f"moth-{fr}", moth(fr), 16),
        (f"stag-{fr}", bug(rgb("3a4a8a"), rgb("1e2a5a"), INK, fr, big=True), 16),
    ]
SPRITES += [("burrow", burrow, 16), ("thorn", thorn_bolt, 16), ("seed", dot(rgb("f0a040"), 3), 16),
            ("puff", dot((255, 255, 255, 255), 6), 16), ("white", white, 16), ("keep", keep, 32)]


def sheet(items, name, cols):
    cell = 16
    # 32 px items take a 2x2 block at the end of their own row.
    small = [i for i in items if i[2] == 16]
    bigs = [i for i in items if i[2] == 32]
    rows = (len(small) + cols - 1) // cols
    img = Image.new("RGBA", (cols * cell, rows * cell + 32 * len(bigs)), CLEAR)
    regions = {}
    for n, (rname, fn, _) in enumerate(small):
        x, y = (n % cols) * cell, (n // cols) * cell
        tile = Image.new("RGBA", (16, 16), CLEAR)
        fn(ImageDraw.Draw(tile))
        img.paste(tile, (x, y), tile)
        regions[rname] = {"rect": [x, y, 16, 16], "pivot": [0.5, 0.5]}
    for k, (rname, fn, _) in enumerate(bigs):
        y = rows * cell + 32 * k
        tile = Image.new("RGBA", (32, 32), CLEAR)
        fn(ImageDraw.Draw(tile))
        img.paste(tile, (0, y), tile)
        regions[rname] = {"rect": [0, y, 32, 32], "pivot": [0.5, 0.5]}
    img.save(A / f"{name}.png")
    (A / f"{name}.atlas.json").write_text(json.dumps({"regions": regions}, indent=1))


def tiles():
    img = Image.new("RGBA", (16 * len(TILES), 16), CLEAR)
    regions = {}
    for n, (rname, fn) in enumerate(TILES):
        t = Image.new("RGBA", (16, 16), CLEAR)
        fn(ImageDraw.Draw(t))
        img.paste(t, (n * 16, 0))
        regions[rname] = {"rect": [n * 16, 0, 16, 16]}
    img.save(A / "tiles.png")
    (A / "tiles.atlas.json").write_text(json.dumps({"regions": regions}, indent=1))


def icon():
    img = Image.new("RGBA", (32, 32), CLEAR)
    keep(ImageDraw.Draw(img))
    img.save(A / "icon.png")


RATE = 22050


def tone(name, parts, vol=0.4):
    """parts: (secs, f0, f1, kind) pieces; kind is sine, square or noise."""
    out = []
    r = random.Random(len(name))
    for secs, f0, f1, kind in parts:
        n = int(RATE * secs)
        ph = 0.0
        for i in range(n):
            t = i / n
            f = f0 + (f1 - f0) * t
            ph += 2 * math.pi * f / RATE
            if kind == "sine":
                v = math.sin(ph)
            elif kind == "square":
                v = 1.0 if math.sin(ph) > 0 else -1.0
            else:
                v = r.uniform(-1, 1)
            env = min(1.0, i / 60) * (1 - t) ** 2
            out.append(int(32767 * vol * v * env))
    with wave.open(str(A / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(struct.pack(f"<{len(out)}h", *out))


def sounds():
    tone("thorn", [(0.05, 1400, 900, "square")], 0.12)
    tone("boom", [(0.25, 120, 40, "noise")], 0.35)
    tone("zap", [(0.09, 2200, 600, "square")], 0.15)
    tone("chill", [(0.2, 900, 1300, "sine")], 0.2)
    tone("pop", [(0.06, 500, 200, "sine")], 0.3)
    tone("leak", [(0.2, 300, 120, "square")], 0.3)
    tone("build", [(0.06, 300, 500, "sine"), (0.06, 500, 700, "sine")], 0.35)
    tone("sell", [(0.06, 700, 500, "sine"), (0.06, 500, 300, "sine")], 0.35)
    tone("no", [(0.12, 160, 140, "square")], 0.2)
    tone("horn", [(0.4, 220, 230, "square"), (0.3, 330, 320, "square")], 0.2)
    tone("win", [(0.15, 523, 523, "sine"), (0.15, 659, 659, "sine"), (0.3, 784, 784, "sine")], 0.35)
    tone("lose", [(0.2, 392, 380, "sine"), (0.2, 330, 320, "sine"), (0.4, 262, 250, "sine")], 0.35)


def main():
    A.mkdir(parents=True, exist_ok=True)
    tiles()
    sheet(SPRITES, "sprites", 10)
    icon()
    sounds()


if __name__ == "__main__":
    main()
