#!/usr/bin/env python3
"""Make Glimmerward's images.

    python3 tools/glimmerward_art.py glimmerward

Writes glimmerward/assets/: the soft glow and the four-point spark that the
particles draw as billboards, the yard's flagstones, the dummies' straw and
the icon. The spells themselves are shaders, meshes, ribbons and particle
files, and the sounds come from the synth plugin, so there is nothing else
to make. Everything is drawn from a fixed seed, so running it again gives
the same files.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw

R = random.Random(11)


def glow():
    # White, so a particle's colour tints it; alpha falls off like light.
    n = 64
    im = Image.new("RGBA", (n, n))
    px = im.load()
    for y in range(n):
        for x in range(n):
            d = math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) / (n / 2)
            a = max(0.0, 1 - d) ** 2.2
            px[x, y] = (255, 255, 255, int(255 * a))
    return im


def spark():
    # A four-point star: two thin crossing beams and a small core.
    n = 64
    im = Image.new("RGBA", (n, n))
    px = im.load()
    for y in range(n):
        for x in range(n):
            dx = abs(x + 0.5 - n / 2) / (n / 2)
            dy = abs(y + 0.5 - n / 2) / (n / 2)
            beam = max(max(0.0, 1 - dx) ** 6 * max(0.0, 1 - dy * 14), max(0.0, 1 - dy) ** 6 * max(0.0, 1 - dx * 14))
            core = max(0.0, 1 - math.hypot(dx, dy) * 3) ** 2
            a = min(1.0, beam + core)
            px[x, y] = (255, 255, 255, int(255 * a))
    return im


def flagstones():
    # Grey stones with dark joints; tiles with `repeat: true`.
    n = 128
    im = Image.new("RGBA", (n, n), (52, 50, 58, 255))
    d = ImageDraw.Draw(im)
    rows = [(0, 40), (40, 36), (76, 52)]
    for y0, h in rows:
        x = R.randrange(0, 20) - 30
        while x < n:
            w = R.randrange(30, 56)
            shade = R.randrange(-14, 14)
            c = (128 + shade, 124 + shade, 132 + shade, 255)
            for dx in (-n, 0, n):
                d.rectangle([x + dx + 2, y0 + 2, x + dx + w - 2, y0 + h - 2], fill=c)
            x += w
    px = im.load()
    for y in range(n):
        for x in range(n):
            r, g, b, a = px[x, y]
            k = R.randrange(-8, 8)
            px[x, y] = (max(0, r + k), max(0, g + k), max(0, b + k), a)
    return im


def straw():
    n = 32
    im = Image.new("RGBA", (n, n), (196, 160, 92, 255))
    d = ImageDraw.Draw(im)
    for _ in range(70):
        x = R.randrange(n)
        y = R.randrange(n)
        c = R.choice([(222, 190, 116, 255), (160, 124, 66, 255), (208, 176, 100, 255)])
        d.line([x, y, x + R.randrange(-2, 3), y + R.randrange(4, 9)], fill=c)
    return im


def icon():
    # A violet ring around a gold spark on night blue.
    n = 64
    im = Image.new("RGBA", (n, n), (20, 18, 40, 255))
    d = ImageDraw.Draw(im)
    d.ellipse([8, 8, 56, 56], outline=(176, 128, 255, 255), width=4)
    s = spark().resize((44, 44))
    tint = Image.new("RGBA", s.size, (255, 214, 110, 255))
    tint.putalpha(s.getchannel("A"))
    im.alpha_composite(tint, (10, 10))
    return im


def main():
    out = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "glimmerward", "assets")
    os.makedirs(out, exist_ok=True)
    for name, im in [("glow", glow()), ("spark", spark()), ("flagstones", flagstones()), ("straw", straw()), ("icon", icon())]:
        im.save(os.path.join(out, name + ".png"))


if __name__ == "__main__":
    main()
