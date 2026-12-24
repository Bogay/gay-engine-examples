#!/usr/bin/env python3
"""The posters on the walls of Eaveline's Taiwan, eaveline/assets/posters.png: ten in two rows.

    python3 tools/eaveline_posters.py SHEETS_DIR YujiSyuku-Regular.ttf LXGWWenKaiTC-Bold.ttf

SHEETS_DIR holds one picture for each, painted by an image model without any writing, after Japanese posters of 1903
to 1913. The words are set here, so that every character is a real one. They run from right to left or downwards, in
the characters of the time, Japanese on some and Chinese on others. They name goods and no real firm; the last is a
joke. Needs Pillow. Where each lies is known to `poster-uv` in eaveline/plugins/taiwan/10-materials.ys as well.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "eaveline" / "assets" / "posters.png"
W, H = 240, 360     # one of them on the sheet
K = 4               # set this many times larger, then made small
RED, BROWN, INK, NAVY, CREAM, GOLD = "#b3261c", "#6e2114", "#231815", "#1f3a63", "#f4e8c8", "#f0c65a"

# Name, the part of the picture inside its paper's edge, a round mark (sign, x, y, radius, colour) or None, and lines
# of words: (words, x, y, size, colour, "across" or "down"), across from the right. Places are parts of W and H.
# "plain" after them sets signs of many strokes with the second font, whose strokes don't run together when small.
POSTERS = [
    ("tea", (0.04, 0.021, 0.966, 0.982), ("茗", 0.845, 0.85, 0.09, RED), [("烏龍茶", 0.845, 0.34, 0.275, INK, "down", "plain")]),
    ("train", (0.078, 0.075, 0.923, 0.938), None, [("鐵道旅行", 0.5, 0.079, 0.2, CREAM, "across"), ("臺灣縱貫線", 0.5, 0.945, 0.11, INK, "across")]),
    ("light", (0.04, 0.027, 0.96, 0.977), None, [("電燈", 0.82, 0.2, 0.26, CREAM, "down"), ("夜モ晝ノ如シ", 0.6, 0.165, 0.075, GOLD, "down")]),
    ("puppet", (0.045, 0.056, 0.952, 0.956), None, [("布袋戲", 0.5, 0.148, 0.215, RED, "across"), ("今夜開演", 0.5, 0.248, 0.095, INK, "across")]),
    ("soap", (0.022, 0.019, 0.985, 0.99), ("鷺", 0.165, 0.87, 0.09, RED), [("白鷺石鹼", 0.165, 0.4, 0.215, NAVY, "down")]),
    ("herbs", (0.04, 0.021, 0.973, 0.98), None, [("漢藥", 0.5, 0.138, 0.265, INK, "across", "plain"), ("草藥丸散", 0.5, 0.264, 0.115, RED, "across", "plain")]),
    ("ship", (0.074, 0.056, 0.945, 0.965), None, [("汽船出帆", 0.5, 0.083, 0.2, CREAM, "across"), ("基隆神戸間", 0.5, 0.925, 0.13, NAVY, "across")]),
    ("lanterns", (0.05, 0.056, 0.938, 0.954), None, [("元宵觀燈", 0.155, 0.43, 0.215, GOLD, "down")]),
    ("banana", (0.03, 0.035, 0.955, 0.975), ("果", 0.8, 0.88, 0.085, BROWN), [("臺灣バナナ", 0.8, 0.41, 0.2, RED, "down")]),
    ("machine", (0.062, 0.02, 0.945, 0.97), ("ク", 0.115, 0.05, 0.055, RED), [
        ("アンソロピック商會謹製", 0.58, 0.045, 0.071, INK, "across"), ("萬事問答機", 0.5, 0.108, 0.105, INK, "across"),
        ("クロード號", 0.5, 0.197, 0.19, RED, "across"), ("何デモ御尋ネ下サイ", 0.5, 0.945, 0.095, CREAM, "across")]),
]


def poster(folder, name, box, mark, lines, brush, bold):
    im = Image.open(folder / f"{name}.jpg").convert("RGB")
    im = im.crop([int(b * (im.width, im.height)[i % 2]) for i, b in enumerate(box)]).resize((W * K, H * K), Image.LANCZOS)
    draw = ImageDraw.Draw(im)

    def sign(char, x, y, size, colour, source):
        draw.text((x, y), char, font=ImageFont.truetype(source, int(size)), fill=colour, anchor="mm", stroke_width=int(size / (75 if source == bold else 40)), stroke_fill=colour)

    for words, x, y, size, colour, way, *plain in lines:
        source = bold if plain else brush
        size *= W * K
        for i, char in enumerate(words):
            off = (i - (len(words) - 1) / 2) * size
            if way == "down":
                sign(char, x * W * K, y * H * K + off * 1.04, size, colour, source)
            else:
                sign(char, x * W * K - off, y * H * K, size, colour, source)
    if mark:
        char, x, y, r, colour = mark
        x, y, r = x * W * K, y * H * K, r * W * K
        draw.ellipse((x - r, y - r, x + r, y + r), outline=colour, width=int(r / 6))
        sign(char, x, y, r * 1.25, colour, bold)
    return im.resize((W, H), Image.LANCZOS)


def main(folder, brush, bold):
    out = Image.new("RGB", (W * 5, H * 2))
    for i, (name, *rest) in enumerate(POSTERS):
        out.paste(poster(Path(folder), name, *rest, brush, bold), (i % 5 * W, i // 5 * H))
    out.quantize(128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(OUT, optimize=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
