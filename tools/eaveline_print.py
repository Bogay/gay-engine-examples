#!/usr/bin/env python3
"""The four blocks of the colour print in Eaveline's Edo, eaveline/assets/print.png.

    python3 tools/eaveline_print.py PICTURE.jpg

PICTURE is a print painted by an image model in flat colours: black lines, yellow, red and blue on cream paper, and
green where blue lies over yellow. This takes it apart into what each block prints, white where it does: the lines and
yellow above, red and blue below. As on real blocks, colours go on a little under the lines, so that no paper shows
between them. The blue of the sky's upper edge fades out, which a printer does by wiping the block. Needs Pillow and numpy.
Where each lies is known to the shader `edo/print` in eaveline/plugins/edo/52-print.ys as well.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "eaveline" / "assets" / "print.png"
W, H = 500, 360                       # one block on the sheet
BOX = (0.0355, 0.0635, 0.9665, 0.957)   # the picture with its frame, as parts of the painted sheet
SKY = 0.045                           # where the sky's band ends, and how far down it fades
FADE = 0.17
# What is seen, and which blocks printed it: lines, yellow, red, blue.
SEEN = {
    (247, 241, 226): "", (228, 168, 45): "y", (232, 78, 52): "r", (44, 101, 166): "b", (36, 120, 78): "yb", (22, 20, 22): "k"}


def main(picture):
    im = Image.open(picture).convert("RGB")
    im = im.crop([round(b * (im.width, im.height)[i % 2]) for i, b in enumerate(BOX)]).resize((W * 3, H * 3), Image.LANCZOS)
    px = np.asarray(im.filter(ImageFilter.MedianFilter(5)), dtype=np.int32)
    near = np.argmin([((px - np.array(c)) ** 2).sum(-1) for c in SEEN], axis=0)
    lines = near == list(SEEN.values()).index("k")
    # Under a line lies the colour beside it, for some pixels.
    under = near.copy()
    open_ = lines.copy()
    for _ in range(9):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            by, was = np.roll(under, (dy, dx), (0, 1)), np.roll(open_, (dy, dx), (0, 1))
            take = open_ & ~was
            under[take] = by[take]
            open_ &= ~take
    under[open_] = 0
    blocks = [lines] + [np.isin(under, [i for i, by in enumerate(SEEN.values()) if ink in by]) for ink in "yrb"]
    out = Image.new("L", (W * 2, H * 2))
    for i, block in enumerate(blocks):
        tile = np.asarray(Image.fromarray((block * 255).astype(np.uint8)).resize((W, H), Image.BOX), dtype=np.float32)
        if i == 3:
            y = np.arange(H)[:, None] / H
            sky = np.broadcast_to(np.clip(1 - (y - SKY * 0.3) / FADE, 0, 1) ** 1.6 * 255, (H, W))
            tile = np.where(y < FADE + SKY * 0.3, sky, tile)
        if i == 0:
            tile = tile.copy()
            tile[:3], tile[-3:], tile[:, :3], tile[:, -3:] = 255, 255, 255, 255
        out.paste(Image.fromarray((np.round(tile / 17) * 17).astype(np.uint8)), ((i % 2) * W, (i // 2) * H))
    out.convert("P", palette=Image.Palette.ADAPTIVE, colors=16).save(OUT, optimize=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
