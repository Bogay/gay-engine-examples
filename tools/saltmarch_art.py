#!/usr/bin/env python3
"""Draw Saltmarch's tiles, units, buildings and fog, and its sounds.

    python3 tools/saltmarch_art.py saltmarch

Writes assets/tiles.png (12 px cells: grass, reeds, pool, rock, salt, raked),
assets/units.png (8 px: rake, pike, sling for each side, pivot in the middle),
assets/buildings.png (hall, muster, cairn for each side, and a site),
assets/fog.png (two 12 px cells: explored, never seen), assets/icon.png and
short WAV sounds.
"""

import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "saltmarch")
RATE = 22050
CLEAR = (0, 0, 0, 0)
INK = (20, 22, 18, 255)
TEAM = [((70, 150, 235, 255), (36, 84, 160, 255)), ((232, 96, 70, 255), (150, 50, 40, 255))]
SALT = (236, 236, 226, 255)
SALT_D = (190, 192, 186, 255)
WOOD = (150, 108, 66, 255)
WOOD_D = (96, 66, 40, 255)
STONE = (128, 124, 116, 255)
STONE_D = (84, 80, 76, 255)


def save(img, name, regions):
    img.save(GAME / "assets" / f"{name}.png")
    (GAME / "assets" / f"{name}.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")


def tiles():
    rnd = random.Random(3)
    T = 12
    names = ["grass", "reeds", "pool", "rock", "salt", "raked"]
    img = Image.new("RGBA", (T * len(names), T), CLEAR)
    d = ImageDraw.Draw(img)
    regions = {}
    for i, n in enumerate(names):
        x0 = i * T
        base = {"grass": (78, 104, 64), "reeds": (88, 96, 52), "pool": (46, 84, 104), "rock": (92, 88, 82),
                "salt": (214, 214, 200), "raked": (120, 124, 96)}[n]
        d.rectangle((x0, 0, x0 + T - 1, T - 1), fill=base + (255,))
        for _ in range(10):
            x, y = x0 + rnd.randrange(T), rnd.randrange(T)
            k = rnd.choice((-12, 10))
            img.putpixel((x, y), tuple(max(0, min(255, c + k)) for c in base) + (255,))
        if n == "reeds":
            for x in range(x0 + 1, x0 + T, 3):
                d.line((x, T - 2, x + 1, 3), fill=(140, 150, 70, 255))
        if n == "pool":
            d.line((x0 + 2, 4, x0 + 6, 4), fill=(90, 140, 160, 255))
            d.line((x0 + 5, 8, x0 + 9, 8), fill=(90, 140, 160, 255))
        if n == "rock":
            d.ellipse((x0 + 1, 1, x0 + 10, 10), fill=(120, 116, 108, 255), outline=(60, 58, 54, 255))
        if n == "salt":
            for x, y in ((2, 2), (7, 3), (4, 7), (9, 8)):
                d.rectangle((x0 + x, y, x0 + x + 1, y + 1), fill=(255, 255, 255, 255))
        regions[n] = [x0, 0, T, T]
    save(img, "tiles", regions)


def units():
    S = 9
    kinds = ["rake", "pike", "sling"]
    img = Image.new("RGBA", (S * 3, S * 2), CLEAR)
    d = ImageDraw.Draw(img)
    regions = {}
    for t in range(2):
        hi, lo = TEAM[t]
        for i, k in enumerate(kinds):
            x0, y0 = i * S, t * S
            d.ellipse((x0 + 1, y0 + 1, x0 + 7, y0 + 7), fill=hi, outline=INK)
            if k == "rake":
                d.line((x0 + 2, y0 + 4, x0 + 6, y0 + 4), fill=SALT)
            elif k == "pike":
                d.line((x0 + 4, y0 + 1, x0 + 4, y0 + 7), fill=SALT)
                d.line((x0 + 2, y0 + 3, x0 + 6, y0 + 3), fill=lo)
            else:
                d.ellipse((x0 + 3, y0 + 3, x0 + 5, y0 + 5), fill=SALT)
            regions[f"{k}-{t}"] = {"rect": [x0, y0, S, S], "pivot": [0.5, 0.5]}
    save(img, "units", regions)


def buildings():
    img = Image.new("RGBA", (36 * 3 + 24 + 24, 36 * 2), CLEAR)
    d = ImageDraw.Draw(img)
    regions = {}
    for t in range(2):
        hi, lo = TEAM[t]
        y0 = t * 36
        # hall
        d.rectangle((1, y0 + 6, 34, y0 + 34), fill=WOOD, outline=INK)
        d.polygon([(0, y0 + 10), (18, y0 + 1), (35, y0 + 10)], fill=lo, outline=INK)
        d.rectangle((14, y0 + 22, 21, y0 + 34), fill=WOOD_D)
        d.rectangle((4, y0 + 13, 31, y0 + 16), fill=hi)
        regions[f"hall-{t}"] = [0, y0, 36, 36]
        # muster
        x0 = 36
        d.rectangle((x0 + 1, y0 + 1, x0 + 34, y0 + 34), fill=(110, 92, 60, 255), outline=INK)
        for x in range(x0 + 3, x0 + 34, 5):
            d.line((x, y0 + 2, x, y0 + 33), fill=WOOD_D)
        d.rectangle((x0 + 9, y0 + 9, x0 + 26, y0 + 26), fill=hi, outline=INK)
        d.line((x0 + 12, y0 + 12, x0 + 23, y0 + 23), fill=SALT, width=2)
        d.line((x0 + 23, y0 + 12, x0 + 12, y0 + 23), fill=SALT, width=2)
        regions[f"muster-{t}"] = [x0, y0, 36, 36]
        # cairn
        x0 = 72
        for k, (bx, by) in enumerate(((2, 14), (12, 14), (7, 6))):
            d.rectangle((x0 + bx, y0 + by, x0 + bx + 9, y0 + by + 8), fill=SALT if k < 2 else SALT_D, outline=INK)
        d.rectangle((x0 + 9, y0 + 2, x0 + 14, y0 + 6), fill=hi, outline=INK)
        regions[f"cairn-{t}"] = [x0, y0, 24, 24]
    # a building site: stakes and string
    x0 = 96
    d.rectangle((x0 + 1, 1, x0 + 22, 22), outline=WOOD, width=1)
    for p in ((x0 + 1, 1), (x0 + 21, 1), (x0 + 1, 21), (x0 + 21, 21)):
        d.rectangle((p[0], p[1], p[0] + 1, p[1] + 1), fill=WOOD_D)
    regions["site"] = [x0, 0, 24, 24]
    save(img, "buildings", regions)


def fog():
    img = Image.new("RGBA", (24, 12), CLEAR)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 11, 11), fill=(6, 8, 12, 150))
    d.rectangle((12, 0, 23, 11), fill=(6, 8, 12, 255))
    save(img, "fog", {"seen": [0, 0, 12, 12], "dark": [12, 0, 12, 12]})


def icon():
    img = Image.new("RGBA", (32, 32), (78, 104, 64, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((4, 18, 27, 29), fill=SALT, outline=INK)
    d.ellipse((6, 4, 16, 14), fill=TEAM[0][0], outline=INK)
    d.ellipse((16, 6, 26, 16), fill=TEAM[1][0], outline=INK)
    img.save(GAME / "assets" / "icon.png")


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


def sounds():
    random.seed(5)
    write_wav("select", tone(660, 880, 0.05, 0.12))
    write_wav("order", tone(440, 330, 0.07, 0.14, "square"))
    write_wav("clash", tone(700, 200, 0.06, 0.12, "noise"))
    write_wav("fall", tone(260, 90, 0.18, 0.2, "noise"))
    write_wav("trained", tone(523, 784, 0.12, 0.15))
    write_wav("built", tone(392, 392, 0.1, 0.18, "square") + tone(523, 523, 0.18, 0.18, "square"))
    write_wav("salt", tone(1400, 1800, 0.04, 0.08))
    write_wav("nope", tone(180, 150, 0.12, 0.18, "square"))
    write_wav("won", tone(523, 523, 0.12, 0.2) + tone(659, 659, 0.12, 0.2) + tone(784, 1046, 0.35, 0.2))
    write_wav("lost", tone(330, 110, 0.6, 0.25, "square"))


if __name__ == "__main__":
    (GAME / "assets").mkdir(parents=True, exist_ok=True)
    tiles()
    units()
    buildings()
    fog()
    icon()
    sounds()
    print("wrote art and sounds under", GAME)
