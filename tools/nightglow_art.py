#!/usr/bin/env python3
"""Draw Nightglow's sprites and sounds.

    python3 tools/nightglow_art.py nightglow

Writes assets/sprites.png (+ atlas, 16 px cells, pivot in the middle): the
lantern wisp (two frames), three kinds of gloom (two frames each), the
mote, the ember, the shards, the heart and the ground tiles; assets/glow.png
(a soft dot for particles); assets/icon.png; and short WAV sounds.
"""

import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "nightglow")

INK = (14, 12, 24, 255)
CLEAR = (0, 0, 0, 0)
GOLD = (255, 214, 102, 255)
GOLD_L = (255, 244, 200, 255)
GOLD_D = (214, 140, 50, 255)
GRASS = (22, 34, 40, 255)
GRASS_D = (17, 27, 33, 255)
GRASS_L = (32, 48, 52, 255)
VIOLET = (96, 64, 150, 255)
VIOLET_D = (60, 38, 100, 255)
TEAL = (60, 150, 160, 255)
TEAL_D = (36, 92, 104, 255)
RED = (190, 60, 80, 255)
RED_D = (120, 34, 56, 255)
EYE = (255, 236, 160, 255)


def wisp(frame):
    def f(d):
        # A small lantern: a cap, a glass body with a flame, a ring on top.
        d.ellipse((6, 0, 9, 3), outline=GOLD_D)
        d.rectangle((4, 3, 11, 4), fill=GOLD_D, outline=INK)
        d.rounded_rectangle((4, 5, 11, 13), 2, fill=(70, 50, 30, 255), outline=INK)
        flame = (6, 6 + frame, 9, 12) if frame == 0 else (6, 7, 9, 12)
        d.ellipse(flame, fill=GOLD, outline=GOLD_D)
        d.point((7, 9 + frame), fill=GOLD_L)
        d.rectangle((5, 13, 10, 14), fill=GOLD_D, outline=INK)
    return f


def blob(body, dark, frame, size):
    # A gloom: a soft blob with two eyes; frame 1 squashes it.
    def f(d):
        h = size - frame
        top = 15 - h
        x0 = (16 - size) // 2 - frame
        x1 = 15 - (16 - size) // 2 + frame
        d.ellipse((x0, top, x1, 15), fill=body, outline=INK)
        d.ellipse((x0 + 2, top + 2, x1 - 4, top + h // 2), fill=dark)
        ey = top + h // 2
        cx = 7.5
        d.point((round(cx - 2), ey), fill=EYE)
        d.point((round(cx + 2), ey), fill=EYE)
    return f


def mite(frame):
    # Small and quick: a spiky ball.
    def f(d):
        r = 4
        for a in range(0, 360, 45):
            ang = math.radians(a + frame * 22)
            d.line((7.5, 7.5, 7.5 + 7 * math.cos(ang), 7.5 + 7 * math.sin(ang)), fill=TEAL_D)
        d.ellipse((7.5 - r, 7.5 - r, 7.5 + r, 7.5 + r), fill=TEAL, outline=INK)
        d.point((6, 7), fill=EYE)
        d.point((9, 7), fill=EYE)
    return f


def mote(d):
    d.ellipse((5, 5, 10, 10), fill=GOLD, outline=GOLD_D)
    d.point((7, 7), fill=GOLD_L)


def ember(d):
    d.ellipse((3, 3, 12, 12), fill=(255, 140, 60, 255), outline=(160, 60, 30, 255))
    d.ellipse((6, 5, 10, 9), fill=GOLD)


def shard(col, dark):
    def f(d):
        d.polygon([(7.5, 3), (11, 7.5), (7.5, 12), (4, 7.5)], fill=col, outline=dark)
        d.point((7, 6), fill=(255, 255, 255, 255))
    return f


def heart(d):
    d.ellipse((3, 4, 8, 9), fill=RED, outline=RED_D)
    d.ellipse((7, 4, 12, 9), fill=RED, outline=RED_D)
    d.polygon([(3, 7), (12, 7), (7.5, 12)], fill=RED)
    d.point((5, 6), fill=(255, 200, 200, 255))


def ground(seed):
    def f(d):
        d.rectangle((0, 0, 15, 15), fill=GRASS)
        rnd = random.Random(seed)
        for _ in range(6):
            x, y = rnd.randrange(16), rnd.randrange(16)
            d.point((x, y), fill=GRASS_D if rnd.random() < 0.5 else GRASS_L)
        if seed == 2:
            d.line((4, 12, 4, 9), fill=GRASS_L)
            d.line((6, 12, 7, 8), fill=GRASS_L)
        if seed == 3:
            d.point((10, 6), fill=(140, 120, 200, 255))
            d.point((9, 7), fill=(140, 120, 200, 255))
            d.point((11, 7), fill=(140, 120, 200, 255))
            d.point((10, 8), fill=(140, 120, 200, 255))
            d.point((10, 7), fill=GOLD)
    return f


SPRITES = [
    ("wisp-0", wisp(0)), ("wisp-1", wisp(1)),
    ("gloom-0", blob(VIOLET, VIOLET_D, 0, 12)), ("gloom-1", blob(VIOLET, VIOLET_D, 1, 12)),
    ("mite-0", mite(0)), ("mite-1", mite(1)),
    ("brute-0", blob(RED, RED_D, 0, 15)), ("brute-1", blob(RED, RED_D, 1, 15)),
    ("mote", mote), ("ember", ember),
    ("shard", shard((120, 220, 255, 255), (40, 110, 170, 255))),
    ("shard-big", shard((180, 255, 160, 255), (60, 150, 70, 255))),
    ("heart", heart),
    ("ground-0", ground(0)), ("ground-1", ground(1)), ("ground-2", ground(2)), ("ground-3", ground(3)),
]


def write_sprites():
    cols = 8
    rows = (len(SPRITES) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * 16, rows * 16), CLEAR)
    regions = {}
    for i, (name, draw) in enumerate(SPRITES):
        im = Image.new("RGBA", (16, 16), CLEAR)
        draw(ImageDraw.Draw(im))
        x, y = (i % cols) * 16, (i // cols) * 16
        sheet.paste(im, (x, y))
        regions[name] = {"rect": [x, y, 16, 16], "pivot": [0.5, 0.5]}
    out = GAME / "assets"
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / "sprites.png")
    (out / "sprites.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")
    # A soft white dot for particles and the lantern's halo.
    g = Image.new("RGBA", (32, 32), CLEAR)
    for y in range(32):
        for x in range(32):
            r = math.hypot(x - 15.5, y - 15.5) / 16
            a = max(0.0, 1 - r) ** 2
            g.putpixel((x, y), (255, 255, 255, int(a * 255)))
    g.save(out / "glow.png")
    # The ground: 8x8 ground tiles, mostly plain, some with grass or a
    # flower, drawn as one repeating sprite under everything.
    rnd = random.Random(3)
    tiles = {n: sheet.crop((r["rect"][0], r["rect"][1], r["rect"][0] + 16, r["rect"][1] + 16))
             for n, r in regions.items() if n.startswith("ground-")}
    ground_im = Image.new("RGBA", (128, 128), CLEAR)
    for ty in range(8):
        for tx in range(8):
            k = rnd.random()
            name = "ground-3" if k < 0.04 else "ground-2" if k < 0.14 else "ground-1" if k < 0.5 else "ground-0"
            ground_im.paste(tiles[name], (tx * 16, ty * 16))
    ground_im.save(out / "ground.png")
    icon = Image.new("RGBA", (16, 16), CLEAR)
    wisp(0)(ImageDraw.Draw(icon))
    icon.resize((32, 32), Image.NEAREST).save(out / "icon.png")


RATE = 22050


def write_wav(name, samples):
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def tone(f0, f1, secs, vol=0.25, wave_="sine"):
    n = int(secs * RATE)
    out = []
    ph = 0.0
    for i in range(n):
        k = i / n
        ph += (f0 + (f1 - f0) * k) / RATE
        if wave_ == "square":
            v = 1 if ph % 1 < 0.5 else -1
        elif wave_ == "noise":
            v = random.uniform(-1, 1)
        else:
            v = math.sin(2 * math.pi * ph)
        out.append(vol * v * (1 - k))
    return out


def write_sounds():
    random.seed(7)
    write_wav("shoot", tone(1200, 700, 0.05, 0.08))
    write_wav("pop", tone(500, 120, 0.08, 0.15, "square"))
    write_wav("pickup", tone(1400, 1900, 0.04, 0.08))
    write_wav("hurt", tone(220, 80, 0.18, 0.3, "noise"))
    write_wav("level", tone(523, 523, 0.08, 0.2) + tone(659, 659, 0.08, 0.2) + tone(784, 1046, 0.2, 0.2))
    write_wav("pulse", tone(300, 900, 0.15, 0.2))
    write_wav("over", tone(392, 196, 0.6, 0.25, "square"))
    # A slow, quiet night loop: two soft notes over a hum, 8 seconds.
    n = 8 * RATE
    notes = [220, 262, 196, 247]
    music = []
    for i in range(n):
        t = i / RATE
        f = notes[int(t // 2) % 4]
        env = math.sin(math.pi * ((t % 2) / 2)) ** 2
        music.append(0.06 * math.sin(2 * math.pi * 55 * t) + 0.08 * env * math.sin(2 * math.pi * f * t)
                     + 0.04 * env * math.sin(2 * math.pi * f * 1.5 * t))
    write_wav("night", music)


if __name__ == "__main__":
    write_sprites()
    write_sounds()
    print("wrote art and sounds under", GAME)
