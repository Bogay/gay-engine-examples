#!/usr/bin/env python3
"""Millrace's item sheet: seven shapes, 32 px each, drawn at 4x and scaled down.

python3 tools/millrace_art.py   writes millrace/assets/items.png and items.atlas.json
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

S, K = 32, 4
OUT = Path(__file__).resolve().parent.parent / "millrace" / "assets"


def poly(n, r, turn=0.0, wobble=None):
    c = S * K / 2
    pts = []
    for i in range(n):
        q = r * K * (wobble[i % len(wobble)] if wobble else 1)
        pts.append((c + q * cos(turn + i * 2 * pi / n), c + q * sin(turn + i * 2 * pi / n)))
    return pts


def cell(shape, color):
    im = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark = tuple(int(int(color[i:i + 2], 16) * 0.55) for i in (1, 3, 5))
    c, w = S * K / 2, 2 * K
    box = lambda rx, ry: [c - rx * K, c - ry * K, c + rx * K, c + ry * K]
    if shape == "ore":
        d.polygon(poly(9, 14, 0.3, [1, 0.82, 0.95]), fill=color, outline=dark, width=w)
    elif shape == "plate":
        d.rounded_rectangle(box(14, 9), 3 * K, fill=color, outline=dark, width=w)
    elif shape == "gear":
        d.polygon(poly(32, 15, 0, [1, 1, 0.76, 0.76]), fill=color, outline=dark, width=w)
        d.ellipse(box(5, 5), fill=dark)
    elif shape == "board":
        d.rectangle(box(13, 13), fill=color, outline=dark, width=w)
        d.rectangle(box(5, 5), fill=dark)
    else:
        d.polygon(poly(6, 15, pi / 6), fill=color, outline=dark, width=w)
        d.line([c - 9 * K, c, c + 9 * K, c], fill=dark, width=3 * K)
    return im.resize((S, S), Image.LANCZOS)


ITEMS = [
    ("iron-ore", "ore", "#7fa6d0"), ("copper-ore", "ore", "#e08a55"),
    ("iron-plate", "plate", "#d5e6f5"), ("copper-plate", "plate", "#ffc09a"),
    ("gear", "gear", "#f2da6e"), ("board", "board", "#6fe39b"), ("kit", "kit", "#ff7fa8"),
]

sheet = Image.new("RGBA", (S * len(ITEMS), S), (0, 0, 0, 0))
regions = {}
for i, (name, shape, color) in enumerate(ITEMS):
    sheet.paste(cell(shape, color), (i * S, 0))
    regions[name] = {"rect": [i * S, 0, S, S], "pivot": [0.5, 0.5]}
OUT.mkdir(parents=True, exist_ok=True)
sheet.save(OUT / "items.png")
(OUT / "items.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")
