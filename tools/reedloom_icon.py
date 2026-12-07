#!/usr/bin/env python3
"""Write Reedloom's window icon into reedloom/assets/icon.png.

    python3 tools/reedloom_icon.py

Reedloom has no sound files: the synth tracks' waves are made in the game
with `sound-make` (reedloom/src/35-synth.ys) and the drums with the engine's
synth plugin (reedloom/src/36-drums.ys).
"""

from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(__file__).resolve().parent.parent / "reedloom"


def icon():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2, 2, 61, 61], radius=10, fill=(28, 24, 36, 255))
    on = {(0, 0), (1, 1), (2, 2), (3, 0), (0, 3), (2, 1), (3, 3)}
    for r in range(4):
        for c in range(4):
            colour = (240, 178, 92, 255) if (c, r) in on else (70, 62, 84, 255)
            x, y = 9 + c * 12, 9 + r * 12
            d.rounded_rectangle([x, y, x + 9, y + 9], radius=2, fill=colour)
    img.save(GAME / "assets" / "icon.png")


if __name__ == "__main__":
    (GAME / "assets").mkdir(parents=True, exist_ok=True)
    icon()
    print("wrote", GAME / "assets" / "icon.png")
