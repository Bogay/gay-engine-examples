#!/usr/bin/env python3
"""The boards over the show huts of Eaveline's Edo, eaveline/assets/shows.png: three, one under the other.

    python3 tools/eaveline_shows.py SHEETS_DIR YujiSyuku-Regular.ttf

SHEETS_DIR holds one picture for each, painted by an image model without any writing. The words are set here, so that
every character is a real one, and run downwards from the right. The last board is a joke. Needs Pillow. Where each lies
is known to `edo/show-board` in eaveline/plugins/edo/27-wards.ys as well.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "eaveline" / "assets" / "shows.png"
W, H = 480, 176     # one of them on the sheet
K = 3               # set this many times larger, then made small
RED, INK = "#a8281c", "#231815"

# Name, the part of the picture inside its board's edge, and columns of words: (words, x, y, size, colour), the last
# three as parts of W, H and H.
SHOWS = [
    ("whale", (0.04, 0.12, 0.965, 0.9), [("大鯨", 0.925, 0.5, 0.44, RED), ("見世物", 0.82, 0.5, 0.2, INK)]),
    ("acrobat", (0.035, 0.09, 0.965, 0.93), [("軽業", 0.915, 0.5, 0.44, RED), ("大当り", 0.8, 0.5, 0.2, INK)]),
    ("doll", (0.025, 0.06, 0.975, 0.94), [("蔵人", 0.915, 0.5, 0.44, RED), ("からくり問答", 0.79, 0.5, 0.15, INK)]),
]


def board(folder, name, box, columns, font):
    im = Image.open(folder / f"{name}.jpg").convert("RGB")
    im = im.crop([int(b * (im.width, im.height)[i % 2]) for i, b in enumerate(box)]).resize((W * K, H * K), Image.LANCZOS)
    draw = ImageDraw.Draw(im)
    for words, x, y, size, colour in columns:
        size *= H * K
        for i, char in enumerate(words):
            draw.text((x * W * K, y * H * K + (i - (len(words) - 1) / 2) * size), char, font=ImageFont.truetype(font, int(size)), fill=colour, anchor="mm", stroke_width=int(size / 40), stroke_fill=colour)
    return im.resize((W, H), Image.LANCZOS)


def main(folder, font):
    out = Image.new("RGB", (W, H * len(SHOWS)))
    for i, (name, box, columns) in enumerate(SHOWS):
        out.paste(board(Path(folder), name, box, columns, font), (0, i * H))
    out.quantize(128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(OUT, optimize=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
