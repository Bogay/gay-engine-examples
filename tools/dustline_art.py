#!/usr/bin/env python3
"""Make Dustline's textures, billboard images and sounds.

    python3 tools/dustline_art.py dustline

Writes dustline/assets/: road, kerb-less sand, barrier stripes, the boost
pad, the start line, mesa rock and the grandstand for the meshes; cacti,
a dry bush, a flag and the sun for the billboards; the engine loop and the
race sounds. Drawn from a fixed seed, so it is the same every run.
"""

import math
import os
import random
import struct
import sys
import wave

from PIL import Image, ImageDraw

R = random.Random(11)


def noise_img(w, h, base, spread):
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            k = R.uniform(-spread, spread)
            px[x, y] = tuple(max(0, min(255, int(c + k))) for c in base) + (255,)
    return im


def road():
    # One 6 m piece of road: u across (0 = left edge), v along. A dashed
    # centre line on the first half of the piece, edge lines all along.
    im = noise_img(64, 64, (78, 76, 74), 9)
    d = ImageDraw.Draw(im)
    for _ in range(60):
        x, y = R.randrange(64), R.randrange(64)
        d.point((x, y), fill=(110, 106, 100, 255))
    d.rectangle([31, 0, 32, 31], fill=(236, 226, 190, 255))
    d.rectangle([2, 0, 3, 63], fill=(230, 230, 226, 255))
    d.rectangle([60, 0, 61, 63], fill=(230, 230, 226, 255))
    return im


def sand():
    im = noise_img(64, 64, (214, 176, 122), 10)
    d = ImageDraw.Draw(im)
    for _ in range(14):
        y = R.randrange(64)
        x = R.randrange(64)
        d.line([(x, y), (x + R.randint(6, 16), y + R.choice([-1, 0, 1]))], fill=(196, 156, 104, 255))
    return im


def barrier():
    im = Image.new("RGBA", (32, 16))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 15, 15], fill=(220, 50, 40, 255))
    d.rectangle([16, 0, 31, 15], fill=(240, 240, 236, 255))
    d.line([(0, 0), (31, 0)], fill=(90, 90, 96, 255))
    d.line([(0, 15), (31, 15)], fill=(90, 90, 96, 255))
    return im


def boost():
    im = Image.new("RGBA", (32, 32), (40, 40, 48, 255))
    d = ImageDraw.Draw(im)
    for k in range(3):
        y = 4 + k * 9
        d.polygon([(4, y + 6), (16, y), (28, y + 6), (28, y + 9), (16, y + 3), (4, y + 9)], fill=(255, 200, 40, 255))
    return im


def checker():
    im = Image.new("RGBA", (32, 8))
    d = ImageDraw.Draw(im)
    for i in range(8):
        for j in range(2):
            c = (240, 240, 240, 255) if (i + j) % 2 == 0 else (24, 24, 28, 255)
            d.rectangle([i * 4, j * 4, i * 4 + 3, j * 4 + 3], fill=c)
    return im


def mesa():
    im = noise_img(64, 64, (178, 102, 70), 8)
    d = ImageDraw.Draw(im)
    y = 0
    while y < 64:
        band = R.randint(3, 8)
        c = R.choice([(196, 120, 80), (160, 88, 60), (206, 150, 100), (150, 80, 56)])
        d.rectangle([0, y, 63, y + band], fill=c + (255,))
        y += band + 1
    for _ in range(300):
        x, yy = R.randrange(64), R.randrange(64)
        r, g, b, a = im.getpixel((x, yy))
        k = R.randint(-14, 14)
        im.putpixel((x, yy), (max(0, r + k), max(0, g + k), max(0, b + k), a))
    return im


def stand():
    im = Image.new("RGBA", (64, 32), (60, 70, 92, 255))
    d = ImageDraw.Draw(im)
    for row in range(4):
        for i in range(16):
            c = R.choice([(230, 80, 60), (250, 220, 90), (90, 160, 220), (240, 240, 240), (60, 60, 60)])
            d.rectangle([i * 4 + 1, row * 8 + 2, i * 4 + 2, row * 8 + 5], fill=c + (255,))
    return im


def cactus(arms):
    im = Image.new("RGBA", (24, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g, dg = (74, 140, 70, 255), (48, 100, 50, 255)
    d.rounded_rectangle([9, 2, 15, 39], 3, fill=g, outline=dg)
    if arms:
        d.rounded_rectangle([2, 12, 7, 24], 2, fill=g, outline=dg)
        d.rectangle([5, 22, 10, 25], fill=g)
        d.rounded_rectangle([17, 8, 22, 20], 2, fill=g, outline=dg)
        d.rectangle([14, 18, 19, 21], fill=g)
    for y in range(5, 38, 4):
        d.point((12, y), fill=dg)
    return im


def bush():
    im = Image.new("RGBA", (32, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(26):
        x = R.randint(4, 27)
        d.line([(16, 19), (x, R.randint(3, 12))], fill=(150 + R.randint(0, 40), 120 + R.randint(0, 30), 70, 255))
    return im


def flag():
    im = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(2, 0), (2, 47)], fill=(200, 200, 205, 255), width=2)
    d.polygon([(3, 1), (15, 5), (3, 10)], fill=(240, 70, 60, 255))
    return im


def sun():
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    for y in range(64):
        for x in range(64):
            r = math.hypot(x - 31.5, y - 31.5) / 32
            a = 255 if r < 0.45 else int(255 * max(0, 1 - (r - 0.45) / 0.55) ** 2 * 0.6)
            im.putpixel((x, y), (255, 244, 210, a))
    return im


def icon():
    im = Image.new("RGBA", (32, 32), (150, 200, 235, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 18, 31, 31], fill=(214, 176, 122, 255))
    d.polygon([(10, 31), (14, 18), (18, 18), (22, 31)], fill=(78, 76, 74, 255))
    d.rectangle([11, 20, 20, 26], fill=(230, 70, 50, 255))
    d.rectangle([13, 17, 18, 21], fill=(40, 40, 50, 255))
    return im


RATE = 22050


def write_wav(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def engine_loop():
    # A buzzy 110 Hz hum with firing pulses; exactly 22 cycles, so it loops.
    f = 110.0
    n = int(RATE * 22 / f)
    out = []
    for i in range(n):
        t = i / RATE
        ph = 2 * math.pi * f * t
        v = 0.5 * math.sin(ph) + 0.3 * math.sin(2 * ph + 0.4) + 0.2 * (1 if math.sin(ph * 0.5) > 0 else -1)
        out.append(v * 0.5)
    return out


def tone(f0, f1, secs, decay):
    out, ph = [], 0.0
    n = int(RATE * secs)
    for i in range(n):
        t = i / RATE
        f = f0 + (f1 - f0) * t / secs
        ph += 2 * math.pi * f / RATE
        out.append(math.sin(ph) * math.exp(-decay * t) * min(1, t * 300))
    return out


def noise(secs, decay, lp):
    out, y = [], 0.0
    for i in range(int(RATE * secs)):
        t = i / RATE
        y += lp * (R.uniform(-1, 1) - y)
        out.append(y * 2.5 * math.exp(-decay * t) * min(1, t * 200))
    return out


def mix(*parts):
    n = max(len(p) for p in parts)
    return [sum(p[i] for p in parts if i < len(p)) for i in range(n)]


def main(game):
    a = os.path.join(game, "assets")
    os.makedirs(a, exist_ok=True)
    ims = {
        "road": road(), "sand": sand(), "barrier": barrier(), "boost": boost(), "checker": checker(),
        "mesa": mesa(), "stand": stand(), "cactus": cactus(True), "cactus-small": cactus(False),
        "bush": bush(), "flag": flag(), "sun": sun(), "icon": icon(),
    }
    for name, im in ims.items():
        im.save(os.path.join(a, name + ".png"))
    sounds = {
        "engine": engine_loop(),
        "beep": tone(660, 660, 0.25, 6),
        "go": tone(990, 990, 0.6, 3),
        "boost": mix(tone(300, 900, 0.5, 3), noise(0.5, 5, 0.3)),
        "bump": noise(0.25, 14, 0.4),
        "lap": mix(tone(784, 784, 0.2, 8), [0] * 2400 + tone(1047, 1047, 0.35, 6)),
        "finish": mix(*[[0] * (i * 3000) + tone(f, f, 0.5, 4) for i, f in enumerate((523, 659, 784, 1047, 1319))]),
    }
    for name, s in sounds.items():
        write_wav(os.path.join(a, name + ".wav"), [v * 0.6 for v in s])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dustline")
