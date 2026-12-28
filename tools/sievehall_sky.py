#!/usr/bin/env python3
"""Sievehall's sky: the primes on Ulam's spiral, as stars. Writes sievehall/assets/ulam.png,
an equirectangular panorama (its middle is straight ahead, its top row straight up).

    python3 tools/sievehall_sky.py
"""
import math
import os
from PIL import Image, ImageDraw

W, H, CELL = 2048, 1024, 8


def is_prime(n):
    return n > 1 and all(n % k for k in range(2, int(math.isqrt(n)) + 1))


def spiral(turns):
    """Yield (n, x, y) along Ulam's spiral, n from 1 at (0, 0)."""
    x = y = 0
    n = 1
    yield n, x, y
    step = 1
    while step < turns:
        for dx, dy in ((1, 0), (0, -1)):
            for _ in range(step):
                x, y, n = x + dx, y + dy, n + 1
                yield n, x, y
        step += 1
        for dx, dy in ((-1, 0), (0, 1)):
            for _ in range(step):
                x, y, n = x + dx, y + dy, n + 1
                yield n, x, y
        step += 1


def main():
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)                      # 0 straight up, 0.5 the horizon, 1 straight down
        glow = math.exp(-((t - 0.5) / 0.09) ** 2)
        r = 8 + 22 * glow + 10 * (1 - t)
        g = 10 + 20 * glow + 8 * (1 - t)
        b = 22 + 40 * glow + 26 * (1 - t)
        for x in range(W):
            px[x, y] = (int(r), int(g), int(b))
    draw = ImageDraw.Draw(img)
    cx, cy = W // 2, int(H * 0.30)           # the spiral's heart: ahead, a third of the way up
    for n, gx, gy in spiral(W // CELL + 2):
        x, y = cx + gx * CELL, cy + gy * CELL
        if not (0 <= x < W and 0 <= y < H * 0.49) or not is_prime(n):
            continue
        fade = min(1.0, y / (H * 0.12)) * min(1.0, (H * 0.49 - y) / (H * 0.06))
        k = fade * (0.55 + 0.45 * ((n * 7919) % 100) / 100)
        size = 1 if (n * 31) % 5 else 2
        col = (int(255 * k), int(226 * k), int(150 * k))
        draw.ellipse((x - size, y - size, x + size, y + size), fill=col)
    out = os.path.join(os.path.dirname(__file__), "..", "sievehall", "assets", "ulam.png")
    img.quantize(64).save(out)
    print(out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
