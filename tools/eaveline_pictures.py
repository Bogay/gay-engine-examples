#!/usr/bin/env python3
"""The painted things of Eaveline's Taiwan in one picture, eaveline/assets/pictures.png: shop boards, cloth signs,
and glazed tiles. And the tiles of the small game, glaze.png.

    python3 tools/eaveline_pictures.py SHEETS_DIR LXGWWenKaiTC-Bold.ttf

SHEETS_DIR holds boards.jpg, cloths.jpg and tiles.jpg, eight things each on white, painted by an image
model without any writing. The words are set here with the font, so that every character is a real one.
They name goods, not shops, and run from right to left as they did then. Needs Pillow and numpy.
The posters are on a sheet of their own (tools/eaveline_posters.py). Where each thing lies is known to
`taiwan/picture-at` in eaveline/plugins/taiwan/10-materials.ys as well.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "eaveline" / "assets" / "pictures.png"
GOLD, INK, RED, PAPER = "#f0c65a", "#1d1512", "#8e2419", "#f3e6c6"
# A trade: what its board says, its cloth, and which board of the sheet it has.
TRADES = [("清香茶行", "清香茶葉", 2), ("綾羅布莊", "各色布料", 1), ("百草藥舖", "草藥丸散", 3), ("應時糕餅", "甜鹹糕餅", 0),
          ("南北雜貨", "南北雜貨", 4), ("上等白米", "上等白米", 7), ("金紙線香", "金紙線香", 5), ("竹籃木桶", "竹籃木桶", 6)]


def spans(line, least):
    """The runs of True in a row of them, [from, to), that are long enough."""
    edges = np.flatnonzero(np.diff(np.concatenate([[0], line.astype(np.int8), [0]])))
    return [(a, b) for a, b in zip(edges[::2], edges[1::2]) if b - a >= least]


def cells(path):
    """The things on a sheet, row by row."""
    im = Image.open(path).convert("RGB")
    there = np.asarray(im).min(axis=2) < 215
    found = []
    for y0, y1 in spans(there.mean(axis=1) > 0.05, 60):
        for x0, x1 in spans(there[y0:y1].mean(axis=0) > 0.3, 60):
            found.append(im.crop((x0 + 4, y0 + 4, x1 - 4, y1 - 4)))
    assert len(found) == 8, f"{path}: {len(found)} things found, not 8"
    return found


def tile_cells(path):
    """The tiles touch each other, so their sheet is cut by measure."""
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(int)
    colour = (a.max(axis=2) - a.min(axis=2)) > 40
    ys, xs = np.flatnonzero(colour.mean(axis=1) > 0.02), np.flatnonzero(colour.mean(axis=0) > 0.02)
    x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]
    w, h = (x1 - x0) / 4, (y1 - y0) / 2
    return [im.crop((int(x0 + c * w + 12), int(y0 + r * h + 12), int(x0 + (c + 1) * w - 12), int(y0 + (r + 1) * h - 12))) for r in range(2) for c in range(4)]


def letter(im, sign, x, y, size, fill, edge, source):
    ImageDraw.Draw(im).text((x, y), sign, font=ImageFont.truetype(source, int(size)), fill=fill, anchor="mm", stroke_width=max(1, int(size / 22)), stroke_fill=edge)


# Patterns for the tiles that are turned (eaveline/plugins/taiwan/50-tiles-game.ys): which tile of the sheet, its middle and half
# its width as parts of the sheet's width, and which eighth of it is mirrored to and fro.
QUARTERS = [((0.146, 0.402, 0.115), 5), ((0.853, 0.399, 0.1145), 4), ((0.151, 0.159, 0.1025), 2), ((0.85, 0.15, 0.1025), 4)]
EIGHTHS = [(1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0), (-1, 0, 0, 1), (-1, 0, 0, -1), (0, -1, -1, 0), (0, 1, -1, 0), (1, 0, 0, -1)]


def quarter(sheet, middle, eighth, n=256):
    """A quarter of a flower, its heart top left. One eighth of the painted tile makes both halves, so all four turns of
    it join without a step."""
    a = np.asarray(sheet)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    far, near = np.maximum(x, y), np.minimum(x, y)
    m, (cx, cy, half) = EIGHTHS[eighth], middle
    px = (cx + half * (m[0] * far + m[1] * near)) * sheet.width
    py = (cy + half * (m[2] * far + m[3] * near)) * sheet.width
    return Image.fromarray(a[py.astype(int), px.astype(int)])


def glaze(sheets):
    out = Image.new("RGB", (1024, 256))
    sheet = Image.open(sheets / "tiles.jpg").convert("RGB")
    for i, (middle, eighth) in enumerate(QUARTERS):
        out.paste(quarter(sheet, middle, eighth), (i * 256, 0))
    # On the board a tile is 108 pixels wide, on the wall less.
    small(out.resize((512, 128), Image.LANCZOS)).save(OUT.parent / "glaze.png", optimize=True)
    regions = {f"p{i}": [i * 128 + 1, 1, 126, 126] for i in range(4)}
    (OUT.parent / "glaze.atlas.json").write_text(json.dumps({"regions": regions}) + "\n")


def small(im):
    """256 colours take a third of the room, and nobody sees it."""
    return im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)


def main(sheets, source):
    glaze(Path(sheets))
    sheets = Path(sheets)
    out = Image.new("RGB", (2048, 1024), INK)

    def put(im, x, y, w, h):
        out.paste(im.resize((w, h), Image.LANCZOS), (x, y))

    boards, cloths = cells(sheets / "boards.jpg"), cells(sheets / "cloths.jpg")
    for i, (board, cloth, which) in enumerate(TRADES):
        im = boards[which]
        light = np.asarray(im).mean() > 100
        for k, sign in enumerate(reversed(board)):
            letter(im, sign, im.width * (0.29 + 0.14 * k), im.height * 0.5, im.height * 0.62, RED if light else GOLD, PAPER if light else INK, source)
        put(im, (i % 2) * 512, (i // 2) * 128, 512, 128)
        im = cloths[i]
        light = np.asarray(im).mean() > 150
        for k, sign in enumerate(cloth):
            letter(im, sign, im.width * 0.5, im.height * (0.215 + 0.18 * k), im.width * 0.62, INK if light else PAPER, PAPER if light else INK, source)
        put(im, 1024 + i * 128, 0, 128, 512)
    for i, im in enumerate(tile_cells(sheets / "tiles.jpg")):
        put(im, (i % 4) * 256, 512 + (i // 4) * 256, 256, 256)
    small(out.resize((1024, 512), Image.LANCZOS)).save(OUT, optimize=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
