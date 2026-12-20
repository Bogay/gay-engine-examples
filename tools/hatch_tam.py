#!/usr/bin/env python3
"""Draw the tonal art map (TAM) of shader-hatch-mesh.

A tonal art map (Praun et al., "Real-Time Hatching", SIGGRAPH 2001) is a row
of hatching images, light to dark, where each darker image holds every stroke
of the lighter ones plus more, so blending neighbours never makes strokes
appear or vanish at random. Six tones, packed three to an image in the red,
green and blue channels (255 paper, 0 ink):

    tam-a.png  tones 1-3: strokes across, ever denser
    tam-b.png  tones 4-6: then strokes down, then both diagonals

    python3 tools/hatch_tam.py shader-hatch-mesh

Run it from the repo root; it overwrites the game's assets/tam-*.png. The
images tile: strokes that run off one edge come back on the other.
"""

import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

SIZE = 256
SCALE = 4  # draw big, then shrink: smooth strokes


def stroke(draw, rng, angle):
    """One slightly wavy stroke at about `angle` degrees, drawn 9 times over
    (shifted by the image's size) so it wraps round the edges."""
    n = SIZE * SCALE
    x, y = rng.uniform(0, n), rng.uniform(0, n)
    length = rng.uniform(0.25, 0.6) * n
    a = math.radians(angle + rng.uniform(-4, 4))
    width = rng.choice([1, 1, 2]) * SCALE
    pts = []
    for i in range(9):
        t = i / 8 - 0.5
        wob = math.sin(t * 3 + rng.uniform(0, 6)) * SCALE * 0.6
        pts.append((x + math.cos(a) * length * t - math.sin(a) * wob,
                    y + math.sin(a) * length * t + math.cos(a) * wob))
    for dx in (-n, 0, n):
        for dy in (-n, 0, n):
            draw.line([(px + dx, py + dy) for px, py in pts], fill=0, width=width)


def main():
    game = Path(sys.argv[1] if len(sys.argv) > 1 else "shader-hatch-mesh")
    rng = random.Random(2001)
    big = Image.new("L", (SIZE * SCALE, SIZE * SCALE), 255)
    draw = ImageDraw.Draw(big)
    # How many strokes each tone adds, and which way they run.
    plan = [(20, 0), (25, 0), (35, 0), (45, 90), (55, 45), (60, -45)]
    tones = []
    for count, angle in plan:
        for _ in range(count):
            stroke(draw, rng, angle)
        tones.append(big.resize((SIZE, SIZE), Image.LANCZOS))
    out = game / "assets"
    out.mkdir(parents=True, exist_ok=True)
    Image.merge("RGB", tones[0:3]).save(out / "tam-a.png")
    Image.merge("RGB", tones[3:6]).save(out / "tam-b.png")
    print(f"wrote {out}/tam-a.png and tam-b.png")


if __name__ == "__main__":
    main()
