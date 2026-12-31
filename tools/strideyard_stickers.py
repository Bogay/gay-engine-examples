#!/usr/bin/env python3
"""The stickers of strideyard's paint booth, in one picture with its atlas: six columns of squares, the ten digits first and then the emblems in the
order of STICKER-ORDER (strideyard/src/99-stickers.ys). Run from the repo root: python3 tools/strideyard_stickers.py"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

CELL, COLS, BIG = 128, 6, 4
WHITE, INK = (240, 238, 230), (24, 26, 32)
RED, YELLOW, BLUE, CYAN, ORANGE, GREEN = (200, 44, 34), (242, 188, 40), (44, 96, 200), (90, 214, 232), (236, 112, 36), (84, 168, 74)


def cell(draw, rim=5):
    """One sticker on a square of 100, with a dark rim round whatever is drawn."""
    n = CELL * BIG
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    k = n / 100
    draw(ImageDraw.Draw(im), lambda *ps: [(x * k, y * k) for x, y in ps])
    mask = im.getchannel("A").filter(ImageFilter.MaxFilter(3)).resize((n // 4, n // 4)).filter(ImageFilter.MaxFilter(rim)).resize((n, n))
    out = Image.new("RGBA", (n, n), INK + (0,))
    out.paste(INK + (255,), (0, 0), mask)
    out.alpha_composite(im)
    return out.resize((CELL, CELL), Image.LANCZOS)


# A digit is made of seven bars with cut ends, as from a stencil.
BARS = {"a": (26, 14, 74, 14), "b": (72, 17, 72, 48), "c": (72, 52, 72, 83), "d": (26, 86, 74, 86), "e": (28, 52, 28, 83), "f": (28, 17, 28, 48), "g": (30, 50, 70, 50)}
DIGITS = ["abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgecd", "abc", "abcdefg", "abcdfg"]


def digit(bars):
    def draw(d, at):
        for b in bars:
            x0, y0, x1, y1 = BARS[b]
            t = 8
            if y0 == y1:
                ps = [(x0 - 4, y0), (x0 + t - 4, y0 - t), (x1 - t + 4, y0 - t), (x1 + 4, y0), (x1 - t + 4, y0 + t), (x0 + t - 4, y0 + t)]
            else:
                ps = [(x0, y0 - 2), (x0 + t, y0 + t - 2), (x0 + t, y1 - t + 2), (x0, y1 + 2), (x0 - t, y1 - t + 2), (x0 - t, y0 + t - 2)]
            d.polygon(at(*ps), fill=WHITE)
    return draw


def ring(n, r0, r1, turn=0.0, cx=50, cy=50):
    return [(cx + (r0 if i % 2 else r1) * sin(turn + i * pi / n), cy - (r0 if i % 2 else r1) * cos(turn + i * pi / n)) for i in range(2 * n)]


def disc(d, at, x, y, r, fill):
    d.ellipse(at((x - r, y - r), (x + r, y + r)), fill=fill)


def star(d, at):
    disc(d, at, 50, 50, 42, BLUE)
    d.polygon(at(*ring(5, 15, 37)), fill=WHITE)


def bolt(d, at):
    d.polygon(at((50, 6), (93, 86), (7, 86)), fill=YELLOW)
    d.polygon(at((56, 28), (36, 60), (49, 60), (44, 80), (66, 50), (52, 50)), fill=INK)


def crystal(d, at):
    for x, w, top, tone in ((28, 13, 40, (52, 150, 190)), (72, 13, 34, (52, 150, 190)), (50, 16, 8, CYAN)):
        d.polygon(at((x, top), (x + w, top + 18), (x + w * 0.7, 90), (x - w * 0.7, 90), (x - w, top + 18)), fill=tone)
        d.polygon(at((x, top), (x + w, top + 18), (x + w * 0.7, 90), (x + 2, 90)), fill=tuple(int(c * 0.72) for c in tone))


def gear(d, at):
    n = 8
    for i in range(n):
        a = i * 2 * pi / n
        c, s = cos(a), sin(a)
        d.polygon(at(*[(50 + x * c - y * s, 50 + x * s + y * c) for x, y in ((-10, -30), (-7, -44), (7, -44), (10, -30))]), fill=ORANGE)
    disc(d, at, 50, 50, 33, ORANGE)
    disc(d, at, 50, 50, 14, INK)


def noodles(d, at):
    for x in (36, 50, 64):
        d.line(at((x, 34), (x + 5, 27), (x - 4, 19), (x + 2, 10)), fill=WHITE, width=CELL * BIG // 22, joint="curve")
    d.pieslice(at((8, 6), (92, 90)), 0, 180, fill=RED)
    d.rectangle(at((8, 42), (92, 50)), fill=WHITE)
    d.rectangle(at((34, 86), (66, 93)), fill=RED)


def leaf(d, at):
    d.polygon(at((50, 6), (78, 34), (82, 60), (50, 84), (18, 60), (22, 34)), fill=GREEN)
    d.line(at((50, 24), (50, 95)), fill=WHITE, width=CELL * BIG // 26)
    for y in (42, 60):
        d.line(at((32, y - 12), (50, y + 4), (68, y - 12)), fill=WHITE, width=CELL * BIG // 30)


def arrows(d, at):
    for i, tone in enumerate((RED, WHITE, RED)):
        x = 5 + i * 23
        d.polygon(at((x, 14), (x + 16, 14), (x + 40, 50), (x + 16, 86), (x, 86), (x + 24, 50)), fill=tone)


def bands(d, at):
    d.rectangle(at((4, 22), (96, 48)), fill=WHITE)
    d.rectangle(at((4, 54), (96, 64)), fill=ORANGE)
    d.rectangle(at((4, 70), (96, 76)), fill=WHITE)


emblems = {"star": star, "bolt": bolt, "crystal": crystal, "gear": gear, "noodles": noodles, "leaf": leaf, "arrows": arrows, "bands": bands}
cells = [cell(digit(b), 9) for b in DIGITS] + [cell(f) for f in emblems.values()]
rows = (len(cells) + COLS - 1) // COLS
sheet = Image.new("RGBA", (COLS * CELL, rows * CELL), INK + (0,))
for i, c in enumerate(cells):
    sheet.paste(c, (i % COLS * CELL, i // COLS * CELL))
sheet.quantize(96, method=Image.Quantize.FASTOCTREE).save("strideyard/assets/stickers.png", optimize=True)

regions = {name: [(10 + i) % COLS * CELL, (10 + i) // COLS * CELL, CELL, CELL] for i, name in enumerate(emblems)}
Path("strideyard/assets/stickers.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")
