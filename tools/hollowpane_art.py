#!/usr/bin/env python3
"""Hollowpane's images: stone, iron, crate, door and icon tiles, drawn in code.

Run from the examples repo root: python3 tools/hollowpane_art.py
"""
import random
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "hollowpane" / "assets"
N = 64


def noise(img, rng, amount):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            d = rng.randint(-amount, amount)
            px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)), a)


def pale(rng):
    """Pale lumen stone: four slabs with soft grout, the stone panes take to."""
    img = Image.new("RGBA", (N, N), (222, 214, 198, 255))
    d = ImageDraw.Draw(img)
    for i in (0, N // 2):
        d.line([(0, i), (N, i)], fill=(176, 166, 150, 255), width=2)
        d.line([(i, 0), (i, N)], fill=(176, 166, 150, 255), width=2)
    d.rectangle([0, 0, N - 1, N - 1], outline=(160, 150, 134, 255), width=2)
    noise(img, rng, 6)
    return img


def iron(rng):
    """Dark riveted iron that panes won't take to."""
    img = Image.new("RGBA", (N, N), (58, 60, 70, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, N - 1, N - 1], outline=(36, 37, 44, 255), width=3)
    d.line([(0, N // 2), (N, N // 2)], fill=(40, 41, 49, 255), width=2)
    for x in (6, N // 2 - 1, N - 7):
        for y in (6, N // 2 - 6, N // 2 + 6, N - 7):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(92, 94, 106, 255))
    noise(img, rng, 5)
    return img


def crate(rng):
    """The counterweight: a banded oak block."""
    img = Image.new("RGBA", (N, N), (150, 104, 62, 255))
    d = ImageDraw.Draw(img)
    for y in range(0, N, 8):
        d.line([(0, y), (N, y)], fill=(122, 82, 46, 255), width=1)
    d.rectangle([0, 0, N - 1, N - 1], outline=(70, 70, 80, 255), width=6)
    d.line([(6, 6), (N - 7, N - 7)], fill=(70, 70, 80, 255), width=5)
    noise(img, rng, 7)
    return img


def door(rng):
    """A bronze shutter, closed until its plates are pressed."""
    img = Image.new("RGBA", (N, N), (150, 112, 52, 255))
    d = ImageDraw.Draw(img)
    for x in range(0, N, 8):
        d.line([(x, 0), (x, N)], fill=(110, 80, 34, 255), width=2)
    d.rectangle([0, 0, N - 1, N - 1], outline=(84, 60, 26, 255), width=4)
    noise(img, rng, 6)
    return img


def icon():
    img = Image.new("RGBA", (32, 32), (21, 19, 28, 255))
    d = ImageDraw.Draw(img)
    d.ellipse([3, 6, 15, 26], outline=(255, 111, 145, 255), width=3)
    d.ellipse([17, 6, 29, 26], outline=(63, 214, 160, 255), width=3)
    return img


def main():
    rng = random.Random(7)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, f in (("pale", pale), ("iron", iron), ("crate", crate), ("door", door)):
        f(rng).save(OUT / f"{name}.png")
    icon().save(OUT / "icon.png")


if __name__ == "__main__":
    main()
