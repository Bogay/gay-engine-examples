#!/usr/bin/env python3
"""Draw Wickline's street tiles, its icon and its sounds.

    python3 tools/wickline_art.py wickline

Writes machine/assets/street.png (+ atlas): cobbles, three houses, the canal
(two frames), the well, a dark and a lit lamp and the two wicks; assets/icon.png;
and a few short WAV sounds in assets/.
"""

import json
import math
import struct
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "wickline")
RATE = 22050

INK = (20, 20, 28, 255)
COBBLE = (98, 96, 104, 255)
COBBLE_D = (72, 70, 80, 255)
COBBLE_L = (124, 122, 128, 255)
ROOF = [(126, 58, 52, 255), (88, 74, 112, 255), (70, 98, 84, 255)]
WALL = (156, 136, 112, 255)
WINDOW = (52, 58, 78, 255)
WATER = (40, 72, 110, 255)
WATER_L = (78, 120, 160, 255)
STONE = (130, 128, 136, 255)
IRON = (42, 44, 52, 255)
GLASS = (70, 78, 96, 255)
FLAME = (255, 214, 120, 255)
FLAME_HOT = (255, 248, 210, 255)
BRASS = (204, 160, 72, 255)
BRASS_D = (140, 104, 44, 255)
TEAL = (84, 170, 168, 255)
TEAL_D = (50, 110, 112, 255)
CLEAR = (0, 0, 0, 0)

NAMES = ["street", "house0", "house1", "house2", "canal0", "canal1", "well", "lamp",
         "lamp-lit", "wick0", "wick1", "yard"]


def street(d):
    d.rectangle((0, 0, 15, 15), fill=COBBLE_D)
    for y in range(0, 16, 4):
        off = 0 if (y // 4) % 2 == 0 else 2
        for x in range(-off, 16, 4):
            d.rectangle((x, y, x + 2, y + 2), fill=COBBLE)
            d.point((x, y), fill=COBBLE_L)


def house(d, k):
    d.rectangle((0, 0, 15, 15), fill=WALL)
    d.polygon([(0, 7), (8, 0), (15, 7)], fill=ROOF[k])
    d.rectangle((0, 7, 15, 8), fill=ROOF[k])
    d.rectangle((3, 10, 5, 13), fill=WINDOW)
    d.rectangle((10, 10, 12, 13), fill=WINDOW)
    d.line((0, 15, 15, 15), fill=INK)


def yard(d):
    d.rectangle((0, 0, 15, 15), fill=(44, 40, 46, 255))
    for x, y in ((2, 3), (9, 1), (12, 9), (5, 12), (14, 14)):
        d.point((x, y), fill=(58, 54, 60, 255))


def canal(d, f):
    d.rectangle((0, 0, 15, 15), fill=WATER)
    for y in (3, 8, 13):
        x0 = (y * 3 + f * 4) % 16
        d.line((x0, y, x0 + 4, y), fill=WATER_L)


def well(d):
    street(d)
    d.ellipse((2, 3, 13, 14), fill=STONE, outline=INK)
    d.ellipse((5, 6, 10, 11), fill=WATER)
    d.line((3, 2, 12, 2), fill=IRON)
    d.line((3, 2, 3, 7), fill=IRON)
    d.line((12, 2, 12, 7), fill=IRON)


def lamp(d, lit):
    street(d)
    d.rectangle((7, 6, 8, 15), fill=IRON)
    d.rectangle((5, 14, 10, 15), fill=IRON)
    d.rectangle((5, 1, 10, 6), fill=FLAME if lit else GLASS, outline=IRON)
    if lit:
        d.rectangle((7, 3, 8, 4), fill=FLAME_HOT)
    d.line((4, 1, 11, 1), fill=IRON)


def wick(d, body, dark):
    d.ellipse((4, 5, 11, 14), fill=body, outline=INK)
    d.rectangle((6, 8, 9, 9), fill=dark)
    d.point((6, 8), fill=FLAME_HOT)
    d.point((9, 8), fill=FLAME_HOT)
    d.line((12, 2, 12, 12), fill=BRASS_D)
    d.rectangle((11, 0, 13, 2), fill=FLAME)


def sheet():
    img = Image.new("RGBA", (16 * 6, 32), CLEAR)
    regions = {}
    for k, name in enumerate(NAMES):
        x, y = (k % 6) * 16, (k // 6) * 16
        tile = Image.new("RGBA", (16, 16), CLEAR)
        d = ImageDraw.Draw(tile)
        if name == "street":
            street(d)
        elif name.startswith("house"):
            house(d, int(name[-1]))
        elif name.startswith("canal"):
            canal(d, int(name[-1]))
        elif name == "well":
            well(d)
        elif name == "lamp":
            lamp(d, False)
        elif name == "lamp-lit":
            lamp(d, True)
        elif name == "wick0":
            wick(d, BRASS, BRASS_D)
        elif name == "wick1":
            wick(d, TEAL, TEAL_D)
        elif name == "yard":
            yard(d)
        img.paste(tile, (x, y))
        regions[name] = {"rect": [x, y, 16, 16], "pivot": [0.5, 0.5]}
    out = GAME / "machine" / "assets"
    out.mkdir(parents=True, exist_ok=True)
    img.save(out / "street.png")
    (out / "street.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")


def icon():
    img = Image.new("RGBA", (32, 32), (20, 22, 34, 255))
    d = ImageDraw.Draw(img)
    d.ellipse((4, 2, 27, 25), fill=(80, 60, 30, 255))
    d.rectangle((15, 12, 16, 30), fill=IRON)
    d.rectangle((11, 4, 20, 12), fill=FLAME, outline=IRON)
    d.rectangle((14, 7, 17, 9), fill=FLAME_HOT)
    d.rectangle((11, 29, 20, 30), fill=IRON)
    (GAME / "assets").mkdir(parents=True, exist_ok=True)
    img.save(GAME / "assets" / "icon.png")


def write_wav(name, samples):
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def tone(f0, f1, secs, vol=0.25, shape="sine"):
    n = int(secs * RATE)
    out, ph = [], 0.0
    for i in range(n):
        k = i / n
        ph += (f0 + (f1 - f0) * k) / RATE
        v = math.sin(2 * math.pi * ph) if shape == "sine" else (1 if ph % 1 < 0.5 else -1)
        env = min(1, i / (0.005 * RATE)) * (1 - k) ** 2
        out.append(vol * v * env)
    return out


def sounds():
    write_wav("run", tone(330, 660, 0.12, 0.2) + tone(660, 880, 0.08, 0.15))
    write_wav("lit", tone(523, 523, 0.12) + tone(659, 659, 0.12) + tone(784, 784, 0.12) + tone(1047, 1047, 0.4))
    write_wav("fault", tone(220, 110, 0.3, 0.25, "square"))
    write_wav("out", tone(392, 330, 0.18) + tone(330, 262, 0.3))


if __name__ == "__main__":
    sheet()
    icon()
    sounds()
