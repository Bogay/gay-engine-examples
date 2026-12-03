#!/usr/bin/env python3
"""Make Skerrywind's textures, billboard images and sounds.

    python3 tools/skerrywind_art.py skerrywind

Writes skerrywind/assets/: textures for the meshes (ground detail, rock,
planks, water, lighthouse stripes), images for the billboards (the kites,
clouds, gulls, grass tufts, the cairn flag, the beacon's glow) and the
sounds (jump, landing, kite, splash, checkpoint, win and a wind loop).
Everything is drawn from a fixed seed, so running it again gives the same
files.
"""

import math
import os
import random
import struct
import sys
import wave

from PIL import Image, ImageDraw

R = random.Random(7)


def noise_img(w, h, base, spread, speckle=0.0):
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            k = R.uniform(-spread, spread)
            if speckle and R.random() < speckle:
                k -= spread * 2
            px[x, y] = tuple(max(0, min(255, int(c + k))) for c in base) + (255,)
    return im


def ground():
    # Near-white detail, multiplied by the terrain's vertex colours (sand, grass).
    im = noise_img(128, 128, (226, 226, 226), 18, 0.05)
    d = ImageDraw.Draw(im)
    for _ in range(140):
        x, y = R.randrange(128), R.randrange(128)
        d.line([(x, y), (x + R.choice([-1, 0, 1]), y - R.randint(2, 4))], fill=(255, 255, 255, 255))
    return im


def rock():
    im = noise_img(64, 128, (150, 140, 128), 10)
    d = ImageDraw.Draw(im)
    y = 0
    while y < 128:
        band = R.randint(6, 14)
        shade = R.randint(-26, 14)
        for yy in range(y, min(128, y + band)):
            for x in range(64):
                r, g, b, a = im.getpixel((x, yy))
                im.putpixel((x, yy), (max(0, r + shade), max(0, g + shade), max(0, b + shade), a))
        d.line([(0, y), (63, y + R.randint(-2, 2))], fill=(92, 84, 76, 255))
        y += band
    # Moss and bird lime near the top (v = 0 is the top row of the image).
    for _ in range(90):
        x, yy = R.randrange(64), R.randrange(10)
        im.putpixel((x, yy), (96, 140, 70, 255) if R.random() < 0.7 else (232, 232, 224, 255))
    return im


def planks():
    im = Image.new("RGBA", (64, 64))
    d = ImageDraw.Draw(im)
    for i in range(4):
        base = (150 + R.randint(-12, 12), 104 + R.randint(-10, 10), 62)
        d.rectangle([0, i * 16, 63, i * 16 + 15], fill=base + (255,))
        for _ in range(5):
            y = i * 16 + R.randint(2, 13)
            d.line([(R.randint(0, 30), y), (R.randint(34, 63), y)], fill=(base[0] - 22, base[1] - 18, 48, 255))
        d.line([(0, i * 16 + 15), (63, i * 16 + 15)], fill=(70, 46, 28, 255))
        for x in (6, 57):
            d.point([(x, i * 16 + 4), (x, i * 16 + 11)], fill=(60, 60, 66, 255))
    return im


def water():
    im = noise_img(64, 64, (56, 128, 168), 6)
    d = ImageDraw.Draw(im)
    for _ in range(26):
        x, y = R.randrange(64), R.randrange(64)
        n = R.randint(4, 10)
        d.line([(x, y), (x + n, y)], fill=(150, 206, 226, 255))
    return im


def stripes():
    # Lighthouse: white and red bands around the cylinder (the built-in
    # cylinder's v runs along its height).
    im = Image.new("RGBA", (32, 96))
    d = ImageDraw.Draw(im)
    for i in range(6):
        col = (236, 232, 220, 255) if i % 2 == 0 else (196, 52, 46, 255)
        d.rectangle([0, i * 16, 31, i * 16 + 15], fill=col)
    for y in range(96):
        for x in range(32):
            r, g, b, a = im.getpixel((x, y))
            k = R.randint(-8, 8)
            im.putpixel((x, y), (max(0, r + k), max(0, g + k), max(0, b + k), a))
    return im


def kite(body, trim):
    im = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(16, 1), (29, 13), (16, 30), (3, 13)], fill=body, outline=(40, 30, 30, 255))
    d.line([(16, 1), (16, 30)], fill=trim)
    d.line([(3, 13), (29, 13)], fill=trim)
    pts = [(16, 30), (13, 35), (18, 39), (14, 43), (17, 47)]
    d.line(pts, fill=(250, 240, 220, 255))
    for p in pts[1:]:
        d.rectangle([p[0] - 1, p[1] - 1, p[0] + 1, p[1]], fill=trim)
    return im


def cloud():
    im = Image.new("RGBA", (96, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(9):
        x, y, r = R.randint(18, 78), R.randint(18, 30), R.randint(9, 16)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 250, 255, 235))
    d.rectangle([10, 30, 86, 40], fill=(0, 0, 0, 0))
    for x in range(12, 84):
        d.point((x, 30), fill=(214, 222, 238, 235))
    return im


def gull(up):
    im = Image.new("RGBA", (24, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if up:
        d.line([(1, 2), (6, 6), (12, 7), (18, 6), (23, 2)], fill=(250, 250, 250, 255), width=2)
    else:
        d.line([(1, 8), (6, 6), (12, 7), (18, 6), (23, 8)], fill=(250, 250, 250, 255), width=2)
    d.point([(12, 8)], fill=(60, 60, 60, 255))
    return im


def tuft():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(7):
        x = R.randint(3, 12)
        d.line([(x, 15), (x + R.randint(-3, 3), R.randint(3, 9))], fill=(78 + R.randint(0, 40), 140 + R.randint(0, 40), 60, 255))
    return im


def flag(lit):
    im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(3, 2), (3, 31)], fill=(90, 70, 50, 255), width=2)
    d.polygon([(4, 2), (15, 6), (4, 10)], fill=(250, 200, 60, 255) if lit else (150, 150, 160, 255))
    return im


def glow():
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    for y in range(64):
        for x in range(64):
            r = math.hypot(x - 31.5, y - 31.5) / 32
            a = max(0.0, 1 - r) ** 2
            im.putpixel((x, y), (255, 236, 170, int(255 * a)))
    return im


def icon():
    im = Image.new("RGBA", (32, 32), (120, 190, 230, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 22, 31, 31], fill=(56, 128, 168, 255))
    d.rectangle([12, 10, 19, 26], fill=(150, 140, 128, 255))
    k = kite((240, 90, 70, 255), (255, 220, 120, 255)).resize((16, 24))
    im.alpha_composite(k, (14, 0))
    return im


RATE = 22050


def write_wav(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def tone(freqs, secs, decay=6.0, kind="sine"):
    n = int(RATE * secs)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / RATE
        f = freqs[0] + (freqs[1] - freqs[0]) * (t / secs)
        ph += 2 * math.pi * f / RATE
        v = math.sin(ph) if kind == "sine" else (1 if math.sin(ph) > 0 else -1) * 0.5
        out.append(v * math.exp(-decay * t) * min(1, t * 200))
    return out


def noise(secs, decay, lp=0.2):
    out, y = [], 0.0
    for i in range(int(RATE * secs)):
        t = i / RATE
        y += lp * (R.uniform(-1, 1) - y)
        out.append(y * 2.5 * math.exp(-decay * t) * min(1, t * 80))
    return out


def mix(*parts):
    n = max(len(p) for p in parts)
    return [sum(p[i] for p in parts if i < len(p)) for i in range(n)]


def wind_loop(secs=8.0):
    # Low filtered noise whose loudness swells twice per loop, so it loops cleanly.
    n = int(RATE * secs)
    out, y, y2 = [], 0.0, 0.0
    for i in range(n):
        t = i / n
        y += 0.03 * (R.uniform(-1, 1) - y)
        y2 += 0.08 * (y - y2)
        swell = 0.55 + 0.45 * math.sin(2 * math.pi * 2 * t) ** 2
        out.append(y2 * 9 * swell)
    # Cross-fade the ends so the loop has no click.
    f = int(RATE * 0.3)
    for i in range(f):
        k = i / f
        out[i] = out[i] * k + out[n - f + i] * (1 - k)
    return out[: n - f]


def main(game):
    a = os.path.join(game, "assets")
    os.makedirs(a, exist_ok=True)
    ims = {
        "ground": ground(), "rock": rock(), "planks": planks(), "water": water(), "stripes": stripes(),
        "kite": kite((240, 90, 70, 255), (255, 220, 120, 255)),
        "kite-got": kite((90, 90, 100, 120), (120, 120, 130, 120)),
        "cloud": cloud(), "gull-up": gull(True), "gull-down": gull(False), "tuft": tuft(),
        "flag": flag(False), "flag-lit": flag(True), "glow": glow(), "icon": icon(),
    }
    for name, im in ims.items():
        im.save(os.path.join(a, name + ".png"))
    sounds = {
        "jump": tone((330, 620), 0.18, 12),
        "land": noise(0.12, 30, 0.35),
        "kite": mix(tone((880, 880), 0.25, 8), [0] * 2200 + tone((1320, 1320), 0.3, 8)),
        "splash": noise(0.6, 5, 0.5),
        "check": mix(tone((523, 523), 0.2, 9), [0] * 1800 + tone((784, 784), 0.3, 7)),
        "win": mix(*[[0] * (i * 3300) + tone((f, f), 0.6, 4) for i, f in enumerate((523, 659, 784, 1047))]),
        "wind": wind_loop(),
    }
    for name, s in sounds.items():
        write_wav(os.path.join(a, name + ".wav"), [v * 0.6 for v in s])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "skerrywind")
