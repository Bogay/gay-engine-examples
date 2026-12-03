#!/usr/bin/env python3
"""Make Quillmoot's two images: the paper's dot tile and the window icon.

    python3 tools/quillmoot_art.py quillmoot
"""
import sys
from PIL import Image, ImageDraw

game = sys.argv[1]
dot = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
ImageDraw.Draw(dot).rectangle([0, 0, 1, 1], fill=(217, 212, 199, 255))
dot.save(f"{game}/assets/dot.png")

icon = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
d = ImageDraw.Draw(icon)
d.rounded_rectangle([2, 2, 61, 61], 10, fill=(247, 245, 239, 255), outline=(38, 35, 31, 255), width=3)
d.rectangle([10, 10, 34, 30], fill=(255, 241, 168, 255))
d.rectangle([10, 10, 34, 13], fill=(224, 176, 0, 255))
d.line([(14, 50), (24, 40), (34, 48), (52, 22)], fill=(214, 51, 108, 255), width=5, joint="curve")
d.polygon([(52, 14), (56, 26), (46, 22)], fill=(214, 51, 108, 255))
icon.save(f"{game}/assets/icon.png")
