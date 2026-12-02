#!/usr/bin/env python3
"""Write Tidecairn's sounds, sea loop and window icon into tidecairn/assets/.

    python3 tools/tidecairn_assets.py

Everything is made here from a few lines of synthesis (no outside files),
so it can be changed and run again.
"""

import math
import random
import struct
import wave
from pathlib import Path

from PIL import Image

GAME = Path(__file__).resolve().parent.parent / "tidecairn"
RATE = 22050


def write_wav(name, samples):
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def tone(f0, f1, secs, vol=0.25, kind="sine", decay=1.0):
    n = int(secs * RATE)
    out, ph = [], 0.0
    for i in range(n):
        k = i / n
        ph += (f0 + (f1 - f0) * k) / RATE
        if kind == "noise":
            v = random.uniform(-1, 1)
        elif kind == "tri":
            v = 4 * abs((ph % 1) - 0.5) - 1
        else:
            v = math.sin(2 * math.pi * ph)
        out.append(vol * v * (1 - k) ** decay)
    return out


def mix(*parts):
    n = max(len(p) for p in parts)
    return [sum(p[i] for p in parts if i < len(p)) for i in range(n)]


def lowpass(s, k):
    out, y = [], 0.0
    for v in s:
        y += k * (v - y)
        out.append(y)
    return out


def sounds():
    random.seed(5)
    # Digging: a soft crunch. Placing: a dull knock. Lighting: a rising chime.
    write_wav("dig", mix(lowpass(tone(0, 0, 0.16, 0.7, "noise", 2), 0.25), tone(120, 70, 0.12, 0.3, "sine", 2)))
    write_wav("place", mix(tone(180, 140, 0.1, 0.45, "tri", 3), lowpass(tone(0, 0, 0.05, 0.3, "noise", 2), 0.5)))
    write_wav("light", tone(392, 392, 0.18, 0.22) + tone(523, 523, 0.18, 0.22) + tone(659, 659, 0.18, 0.22)
              + mix(tone(784, 784, 0.9, 0.22, "sine", 0.6), tone(1568, 1568, 0.9, 0.06, "sine", 0.8)))
    # The sea: 12 seconds of slow surf (filtered noise swelling and ebbing),
    # looped by the game.
    n = 12 * RATE
    noise = lowpass([random.uniform(-1, 1) for _ in range(n)], 0.04)
    sea = []
    for i, v in enumerate(noise):
        t = i / RATE
        swell = 0.35 + 0.65 * (0.5 - 0.5 * math.cos(2 * math.pi * t / 6)) ** 2
        sea.append(2.2 * v * swell)
    fade = RATE // 4  # blend the ends so the loop has no click
    for i in range(fade):
        k = i / fade
        sea[i] = sea[i] * k + sea[n - fade + i] * (1 - k)
    write_wav("sea", sea[: n - fade])


def icon():
    # A cairn of three blocks with an ember on top, on a sea-blue square.
    im = Image.new("RGBA", (32, 32), (40, 92, 120, 255))
    px = im.load()

    def block(x0, y0, w, h, c):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                px[x, y] = c

    block(0, 26, 32, 6, (54, 72, 88, 255))
    block(8, 20, 16, 6, (230, 227, 209, 255))
    block(10, 14, 12, 6, (84, 61, 46, 255))
    block(12, 8, 8, 6, (92, 148, 97, 255))
    block(14, 3, 4, 5, (255, 140, 46, 255))
    im.resize((64, 64), Image.NEAREST).save(GAME / "assets" / "icon.png")


if __name__ == "__main__":
    (GAME / "assets").mkdir(exist_ok=True)
    sounds()
    icon()
