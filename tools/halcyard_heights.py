#!/usr/bin/env python3
"""Turn a grey picture into the heights of an island for Halcyard.

    python3 tools/halcyard_heights.py island.png halcyard/data/heights-mine.json --low -9 --high 90

The picture is the island from above, a kilometre a side, north at the top:
black is `low` metres and white `high` (the sea is 0). It is brought to 129 x
129 pixels, one every 8 metres. 16-bit greys make smoother slopes than 8-bit.
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

W = 129


def heights(picture, low, high):
    """Tenths of a metre, as rows of W numbers from north to south."""
    img = Image.open(picture)
    if img.mode not in ("I", "I;16", "F"):
        img = img.convert("L")
    grey = np.asarray(img, dtype="float32") / (255 if img.mode == "L" else 65535)
    if grey.shape != (W, W):
        grey = np.asarray(Image.fromarray(grey, mode="F").resize((W, W), Image.BILINEAR))
    return np.round((low + grey * (high - low)) * 10).astype(int)


def save(path, h):
    rows = ",\n".join(", ".join(map(str, r)) for r in h.tolist())
    Path(path).write_text(f'{{"heights": [\n{rows}\n]}}\n')


if __name__ == "__main__":
    args = argparse.ArgumentParser(description="A grey picture as an island's heights")
    args.add_argument("picture")
    args.add_argument("out")
    args.add_argument("--low", type=float, default=-9)
    args.add_argument("--high", type=float, default=90)
    a = args.parse_args()
    if not -20 <= a.low < a.high <= 140:
        args.error("heights go from -20 to 140 metres")
    h = heights(a.picture, a.low, a.high)
    save(a.out, h)
    print(f"{a.out}: {h.min() / 10} to {h.max() / 10} m, {(h > 0).mean() * 100:.0f}% land")
