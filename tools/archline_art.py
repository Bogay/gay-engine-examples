#!/usr/bin/env python3
"""Archline's icon, and its font cut down to the signs it uses.

    python3 tools/archline_art.py LXGWWenKaiTC-Bold.ttf

The font: https://github.com/google/fonts/tree/main/ofl/lxgwwenkaitc (OFL). Needs Pillow and fontTools.
The sounds are Eaveline's (tools/eaveline_art.py).
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "archline" / "assets"
SIGNS = "厝道川田籬樹樓消拉退進時夜日雨晴街白冊人亭仔腳見聞店隘天井燈橋船池福原石粉墨圖磚花水影瀑"


def icon():
    k = 4
    im = Image.new("RGBA", (64 * k, 64 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box = lambda c, *r: d.rectangle([v * k for v in r], fill=c)
    ink, brick, lime = "#2a211c", "#a8492f", "#ead9b8"
    d.rounded_rectangle([0, 0, 64 * k - 1, 64 * k - 1], 10 * k, fill="#efe2c2")
    box(brick, 10, 20, 54, 58)
    d.polygon([(v * k, w * k) for v, w in ((18, 20), (22, 14), (28, 12), (32, 6), (36, 12), (42, 14), (46, 20))], fill=lime, outline=ink)
    box(lime, 8, 18, 56, 22)
    box(lime, 10, 34, 54, 37)
    for x in (16, 28, 40):
        d.pieslice([x * k, 24 * k, (x + 8) * k, 32 * k], 180, 360, fill=ink)
        box(ink, x, 28, x + 8, 33)
    d.pieslice([17 * k, 40 * k, 47 * k, 58 * k], 180, 360, fill=ink)
    box(ink, 17, 49, 47, 58)
    im.resize((64, 64), Image.LANCZOS).save(OUT / "icon.png")


def font(source):
    text = "".join(map(chr, range(32, 127))) + SIGNS
    subprocess.run(["pyftsubset", source, f"--text={text}", "--layout-features=kern", "--no-hinting", f"--output-file={OUT / 'kai.ttf'}"], check=True)


if __name__ == "__main__":
    icon()
    if len(sys.argv) > 1:
        font(sys.argv[1])
