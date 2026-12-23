#!/usr/bin/env python3
"""Rulewright's item sheet: six shapes, 48 px each, drawn at 4x and scaled down.

python3 tools/rulewright_art.py   writes rulewright/assets/items.png and items.atlas.json
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

S, K = 48, 4
OUT = Path(__file__).resolve().parent.parent / "rulewright" / "assets"
INK = "#2a2723"


def poly(n, r, turn=0.0, wobble=(1,)):
    c = S * K / 2
    return [
        (c + r * K * wobble[i % len(wobble)] * cos(turn + i * 2 * pi / n),
         c + r * K * wobble[i % len(wobble)] * sin(turn + i * 2 * pi / n))
        for i in range(n)
    ]


def cell(name):
    im = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, w = S * K / 2, 3 * K
    if name == "ore":
        d.polygon(poly(8, 20, 0.3, (1, 0.8, 0.95)), fill="#a9b7c4", outline=INK, width=w)
        d.line([(c - 8 * K, c - 6 * K), (c + 1 * K, c), (c - 2 * K, c + 9 * K)], fill=INK, width=2 * K)
    elif name == "coal":
        d.polygon(poly(6, 20, 0.1, (1, 0.86)), fill="#3b3733", outline=INK, width=w)
        d.line([(c - 7 * K, c - 5 * K), (c + 4 * K, c - 9 * K)], fill="#8b847b", width=2 * K)
    elif name == "heat":
        flame = [(0, -21), (9, -8), (14, 4), (9, 16), (0, 20), (-9, 16), (-14, 4), (-7, -4), (-5, -12)]
        d.polygon([(c + x * K, c + y * K) for x, y in flame], fill="#ef7a2f", outline=INK, width=w)
        d.ellipse([c - 5 * K, c + 2 * K, c + 5 * K, c + 14 * K], fill="#ffd166")
    elif name == "plate":
        d.rounded_rectangle([c - 20 * K, c - 12 * K, c + 20 * K, c + 12 * K], 4 * K, fill="#e9edf0", outline=INK, width=w)
        d.line([(c - 11 * K, c - 4 * K), (c + 5 * K, c - 4 * K)], fill="#9aa5ae", width=2 * K)
    elif name == "gear":
        d.polygon(poly(32, 21, 0, (1, 1, 0.76, 0.76)), fill="#f0b429", outline=INK, width=w)
        d.ellipse([c - 6 * K, c - 6 * K, c + 6 * K, c + 6 * K], fill=INK)
    elif name == "screw":
        d.polygon([(c + x * K, c + y * K) for x, y in [(-6, -8), (6, -8), (6, 13), (0, 21), (-6, 13)]], fill="#b9c3cb", outline=INK, width=w)
        for y in (-1, 6, 13):
            d.line([(c - 8 * K, c + (y + 2) * K), (c + 8 * K, c + (y - 2) * K)], fill=INK, width=2 * K)
        d.rounded_rectangle([c - 14 * K, c - 20 * K, c + 14 * K, c - 8 * K], 4 * K, fill="#e9edf0", outline=INK, width=w)
    return im.resize((S, S), Image.LANCZOS)


def main():
    names = ["ore", "coal", "heat", "plate", "gear", "screw"]
    sheet = Image.new("RGBA", (S * len(names), S), (0, 0, 0, 0))
    for i, name in enumerate(names):
        sheet.paste(cell(name), (i * S, 0))
    sheet.save(OUT / "items.png")
    atlas = {"regions": {name: {"rect": [i * S, 0, S, S], "pivot": [0.5, 0.5]} for i, name in enumerate(names)}}
    (OUT / "items.atlas.json").write_text(json.dumps(atlas, indent=1) + "\n")


if __name__ == "__main__":
    main()
