#!/usr/bin/env python3
"""Draw Foundry's tiles, buildings, items and sounds.

    python3 tools/foundry_art.py foundry

Writes assets/tiles.png (+ atlas): ground, ore, belts (two frames), the
buildings and the items, and a few short WAV sounds.
"""

import json
import math
import struct
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "foundry")

INK = (24, 24, 32, 255)
GROUND = (58, 64, 54, 255)
GROUND_D = (50, 55, 47, 255)
IRON = (150, 160, 178, 255)
IRON_D = (96, 104, 122, 255)
COPPER = (214, 128, 72, 255)
COPPER_D = (150, 84, 48, 255)
BELT = (70, 72, 84, 255)
BELT_L = (230, 190, 60, 255)
STEEL = (120, 126, 140, 255)
STEEL_D = (80, 84, 98, 255)
FIRE = (255, 140, 40, 255)
GREEN = (80, 200, 120, 255)
BLUE = (90, 150, 230, 255)
CLEAR = (0, 0, 0, 0)


def ground(d):
    d.rectangle((0, 0, 15, 15), fill=GROUND)
    for x, y in ((3, 4), (11, 2), (7, 11), (13, 13), (1, 9)):
        d.point((x, y), fill=GROUND_D)


def ore(col, dark):
    def f(d):
        ground(d)
        for x, y, r in ((4, 4, 2), (11, 6, 2), (6, 11, 3), (12, 12, 1)):
            d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=dark)
    return f


def belt(frame):
    # Points right; the game turns it with rot.
    def f(d):
        d.rectangle((0, 2, 15, 13), fill=BELT)
        d.line((0, 2, 15, 2), fill=INK)
        d.line((0, 13, 15, 13), fill=INK)
        for x in range(-4 + frame * 4, 16, 8):
            d.line((x, 5, x + 3, 8), fill=BELT_L)
            d.line((x + 3, 8, x, 10), fill=BELT_L)
    return f


def box(fill, dark):
    def f(d):
        d.rectangle((1, 1, 14, 14), fill=fill, outline=INK)
        d.rectangle((3, 3, 12, 12), outline=dark)
    return f


def arrow(d):
    d.polygon([(11, 5), (15, 8), (11, 11)], fill=BELT_L, outline=INK)


def miner(d):
    box(STEEL, STEEL_D)(d)
    d.ellipse((4, 4, 11, 11), fill=STEEL_D, outline=INK)
    d.line((7, 4, 8, 11), fill=BELT_L)
    arrow(d)


def furnace(d):
    box((150, 90, 70, 255), (100, 60, 50, 255))(d)
    d.rectangle((5, 7, 10, 12), fill=INK)
    d.rectangle((6, 9, 9, 12), fill=FIRE)
    arrow(d)


def assembler(d):
    box((70, 110, 150, 255), (50, 70, 110, 255))(d)
    for a in range(0, 360, 45):
        x = 7.5 + 3 * math.cos(math.radians(a))
        y = 7.5 + 3 * math.sin(math.radians(a))
        d.point((round(x), round(y)), fill=BELT_L)
    d.ellipse((6, 6, 9, 9), outline=BELT_L)
    arrow(d)


def hub(d):
    d.rectangle((0, 0, 15, 15), fill=(60, 120, 80, 255), outline=INK)
    d.rectangle((3, 3, 12, 12), fill=(40, 90, 60, 255), outline=GREEN)
    d.line((5, 8, 7, 10), fill=GREEN)
    d.line((7, 10, 11, 5), fill=GREEN)


def item(kind):
    def f(d):
        if kind == "iron-ore":
            d.ellipse((4, 4, 11, 11), fill=IRON, outline=IRON_D)
        elif kind == "copper-ore":
            d.ellipse((4, 4, 11, 11), fill=COPPER, outline=COPPER_D)
        elif kind == "plate":
            d.rectangle((3, 5, 12, 10), fill=IRON, outline=INK)
        elif kind == "wire":
            d.arc((3, 3, 12, 12), 0, 300, fill=COPPER, width=2)
        elif kind == "gear":
            d.ellipse((3, 3, 12, 12), fill=STEEL, outline=INK)
            d.ellipse((6, 6, 9, 9), fill=STEEL_D)
        elif kind == "circuit":
            d.rectangle((3, 3, 12, 12), fill=GREEN, outline=INK)
            d.line((5, 6, 10, 6), fill=COPPER)
            d.line((5, 9, 10, 9), fill=COPPER)
    return f


def cursor(d):
    d.rectangle((0, 0, 15, 15), outline=(255, 255, 255, 220))


TILES = [
    ("ground", ground), ("iron", ore(IRON, IRON_D)), ("copper", ore(COPPER, COPPER_D)),
    ("belt-0", belt(0)), ("belt-1", belt(1)), ("miner", miner), ("furnace", furnace),
    ("assembler", assembler), ("hub", hub), ("cursor", cursor),
    ("iron-ore", item("iron-ore")), ("copper-ore", item("copper-ore")), ("plate", item("plate")),
    ("wire", item("wire")), ("gear", item("gear")), ("circuit", item("circuit")),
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
        regions[name] = {"rect": [x, y, 16, 16], "pivot": [0.5, 0.5]}
    (GAME / "assets").mkdir(parents=True, exist_ok=True)
    sheet.save(GAME / "assets" / "tiles.png")
    (GAME / "assets" / "tiles.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")
    icon = Image.new("RGBA", (16, 16), CLEAR)
    assembler(ImageDraw.Draw(icon))
    icon.resize((32, 32), Image.NEAREST).save(GAME / "assets" / "icon.png")


RATE = 22050


def write_wav(name, samples):
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def blip(f0, f1, secs, vol=0.25):
    n = int(secs * RATE)
    out = []
    ph = 0.0
    for i in range(n):
        k = i / n
        ph += (f0 + (f1 - f0) * k) / RATE
        out.append(vol * (1 if ph % 1 < 0.5 else -1) * (1 - k))
    return out


def write_sounds():
    write_wav("place", blip(330, 220, 0.06))
    write_wav("remove", blip(200, 90, 0.1))
    write_wav("deliver", blip(880, 1320, 0.05, 0.12))
    write_wav("goal", blip(440, 880, 0.2) + blip(660, 1320, 0.3))


if __name__ == "__main__":
    write_tiles()
    write_sounds()
    print("wrote art and sounds under", GAME)
