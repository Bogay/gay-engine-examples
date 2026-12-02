#!/usr/bin/env python3
"""Draw Gloamwell's tiles, delvers, monsters and items, and its sounds.

    python3 tools/gloamwell_art.py gloamwell

Writes assets/tiles.png (+ atlas, 16 px cells, pivot in the middle), with
regions named after what they are; assets/glow.png (a soft dot);
assets/icon.png; and short WAV sounds.
"""

import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "gloamwell")

INK = (12, 10, 18, 255)
CLEAR = (0, 0, 0, 0)
STONE = (74, 70, 90, 255)
STONE_L = (104, 98, 124, 255)
STONE_D = (50, 46, 64, 255)
FLOOR = (36, 32, 44, 255)
FLOOR_L = (46, 42, 56, 255)
GOLD = (250, 206, 92, 255)
GOLD_D = (180, 120, 40, 255)
SKIN = (240, 200, 160, 255)
P1 = (80, 150, 230, 255)
P1_D = (44, 90, 160, 255)
P2 = (236, 132, 60, 255)
P2_D = (160, 76, 34, 255)
GREEN = (110, 200, 90, 255)
GREEN_D = (50, 120, 50, 255)
BONE = (226, 222, 200, 255)
BONE_D = (140, 136, 120, 255)
RAT = (130, 104, 90, 255)
RAT_D = (84, 64, 56, 255)
RED = (220, 60, 70, 255)
CYAN = (120, 230, 240, 255)


def wall(d):
    d.rectangle((0, 0, 15, 15), fill=STONE)
    for y in (0, 5, 10):
        d.line((0, y, 15, y), fill=STONE_D)
        off = 0 if (y // 5) % 2 == 0 else 4
        for x in range(off, 16, 8):
            d.line((x, y, x, y + 4), fill=STONE_D)
    d.line((0, 15, 15, 15), fill=INK)
    d.line((0, 1, 15, 1), fill=STONE_L)


def floor(seed):
    def f(d):
        d.rectangle((0, 0, 15, 15), fill=FLOOR)
        rnd = random.Random(seed)
        for _ in range(4):
            d.point((rnd.randrange(16), rnd.randrange(16)), fill=FLOOR_L)
        if seed == 2:
            d.line((3, 11, 7, 11), fill=FLOOR_L)
            d.line((7, 11, 9, 9), fill=FLOOR_L)
    return f


def stairs(d):
    d.rectangle((0, 0, 15, 15), fill=FLOOR)
    for i, y in enumerate((3, 6, 9, 12)):
        d.rectangle((2 + i, y, 13 - i, y + 2), fill=STONE_D if i % 2 else STONE, outline=INK)
    d.rectangle((6, 13, 9, 15), fill=INK)


def delver(body, dark, frame):
    def f(d):
        # A hooded delver with a lamp on a stick, seen from the front.
        bob = frame
        d.ellipse((4, 2 + bob, 11, 9 + bob), fill=body, outline=INK)
        d.rectangle((6, 5 + bob, 9, 8 + bob), fill=SKIN)
        d.point((6, 6 + bob), fill=INK)
        d.point((9, 6 + bob), fill=INK)
        d.polygon([(4, 9 + bob), (11, 9 + bob), (12, 14), (3, 14)], fill=dark, outline=INK)
        legs = [(5, 14, 6, 15), (9, 14, 10, 15)] if frame == 0 else [(4, 14, 5, 15), (10, 14, 11, 15)]
        for r in legs:
            d.rectangle(r, fill=INK)
        d.line((13, 4 + bob, 13, 12), fill=GOLD_D)
        d.ellipse((11, 1 + bob, 15, 5 + bob), fill=GOLD, outline=GOLD_D)
    return f


def downed(body, dark):
    def f(d):
        d.ellipse((2, 8, 13, 14), fill=dark, outline=INK)
        d.ellipse((1, 7, 6, 12), fill=body, outline=INK)
        d.point((3, 9), fill=INK)
    return f


def rat(frame):
    def f(d):
        y = 8 + frame
        d.ellipse((3, y, 12, y + 6), fill=RAT, outline=INK)
        d.ellipse((10, y - 1, 14, y + 3), fill=RAT, outline=INK)
        d.point((12, y), fill=RED)
        d.line((3, y + 3, 0, y + 1 - frame), fill=RAT_D)
    return f


def skull(frame):
    def f(d):
        y = 2 + frame
        d.ellipse((3, y, 12, y + 9), fill=BONE, outline=INK)
        d.rectangle((5, y + 8, 10, y + 11), fill=BONE, outline=INK)
        d.rectangle((5, y + 4, 6, y + 5), fill=INK)
        d.rectangle((9, y + 4, 10, y + 5), fill=INK)
        d.point((6, y + 4), fill=RED)
        d.point((9, y + 4), fill=RED)
        d.line((7, y + 10, 8, y + 10), fill=BONE_D)
    return f


def slime(frame):
    def f(d):
        top = 6 + frame
        d.ellipse((2 - frame, top, 13 + frame, 15), fill=GREEN, outline=INK)
        d.ellipse((4, top + 2, 8, top + 4), fill=(180, 240, 160, 255))
        d.point((6, top + 5), fill=INK)
        d.point((10, top + 5), fill=INK)
    return f


def potion(d):
    d.rectangle((6, 2, 9, 5), fill=BONE_D, outline=INK)
    d.ellipse((3, 5, 12, 14), fill=RED, outline=INK)
    d.point((5, 8), fill=(255, 200, 200, 255))


def coin(d):
    d.ellipse((4, 4, 11, 11), fill=GOLD, outline=GOLD_D)
    d.line((7, 6, 7, 9), fill=GOLD_D)


def heartstone(d):
    d.polygon([(7.5, 1), (13, 6), (7.5, 14), (2, 6)], fill=CYAN, outline=INK)
    d.polygon([(7.5, 3), (10, 6), (7.5, 10), (5, 6)], fill=(220, 255, 255, 255))


def slash(d):
    # A swing to the right; the game turns it.
    d.arc((0, 1, 15, 14), -70, 70, fill=(255, 255, 255, 230), width=2)
    d.arc((2, 3, 13, 12), -50, 50, fill=(255, 240, 180, 160), width=1)


TILES = [
    ("wall", wall), ("floor-0", floor(0)), ("floor-1", floor(1)), ("floor-2", floor(2)), ("stairs", stairs),
    ("p1-0", delver(P1, P1_D, 0)), ("p1-1", delver(P1, P1_D, 1)), ("p1-down", downed(P1, P1_D)),
    ("p2-0", delver(P2, P2_D, 0)), ("p2-1", delver(P2, P2_D, 1)), ("p2-down", downed(P2, P2_D)),
    ("rat-0", rat(0)), ("rat-1", rat(1)), ("skull-0", skull(0)), ("skull-1", skull(1)),
    ("slime-0", slime(0)), ("slime-1", slime(1)),
    ("potion", potion), ("coin", coin), ("heartstone", heartstone), ("slash", slash),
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
    out = GAME / "assets"
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / "tiles.png")
    (out / "tiles.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")
    g = Image.new("RGBA", (32, 32), CLEAR)
    for y in range(32):
        for x in range(32):
            r = math.hypot(x - 15.5, y - 15.5) / 16
            g.putpixel((x, y), (255, 255, 255, int(max(0.0, 1 - r) ** 2 * 255)))
    g.save(out / "glow.png")
    icon = Image.new("RGBA", (16, 16), CLEAR)
    heartstone(ImageDraw.Draw(icon))
    icon.resize((32, 32), Image.NEAREST).save(out / "icon.png")


RATE = 22050


def write_wav(name, samples):
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def tone(f0, f1, secs, vol=0.25, kind="sine"):
    n = int(secs * RATE)
    out, ph = [], 0.0
    for i in range(n):
        k = i / n
        ph += (f0 + (f1 - f0) * k) / RATE
        v = (1 if ph % 1 < 0.5 else -1) if kind == "square" else random.uniform(-1, 1) if kind == "noise" else math.sin(2 * math.pi * ph)
        out.append(vol * v * (1 - k))
    return out


def write_sounds():
    random.seed(11)
    write_wav("swing", tone(900, 300, 0.07, 0.12, "noise"))
    write_wav("hit", tone(300, 120, 0.08, 0.25, "square"))
    write_wav("hurt", tone(200, 70, 0.2, 0.3, "noise"))
    write_wav("coin", tone(1200, 1800, 0.06, 0.12))
    write_wav("drink", tone(400, 800, 0.2, 0.15))
    write_wav("down", tone(330, 110, 0.5, 0.25, "square"))
    write_wav("revive", tone(330, 660, 0.3, 0.2))
    write_wav("stairs", tone(523, 392, 0.15, 0.2) + tone(392, 262, 0.25, 0.2))
    write_wav("win", tone(523, 523, 0.12, 0.2) + tone(659, 659, 0.12, 0.2) + tone(784, 1046, 0.35, 0.2))
    n = 8 * RATE
    music = []
    for i in range(n):
        t = i / RATE
        f = [110, 131, 98, 123][int(t // 2) % 4]
        env = math.sin(math.pi * ((t % 2) / 2)) ** 2
        music.append(0.07 * math.sin(2 * math.pi * 55 * t) + 0.07 * env * math.sin(2 * math.pi * f * t))
    write_wav("deep", music)


if __name__ == "__main__":
    write_tiles()
    write_sounds()
    print("wrote art and sounds under", GAME)
