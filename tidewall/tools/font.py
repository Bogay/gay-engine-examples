#!/usr/bin/env python3
"""Makes assets/ui.ttf: Noto Sans TC Bold (SIL Open Font License) with the characters that the game's .ys files use.

    python3 tools/font.py NotoSansTC[wght].ttf     (from github.com/google/fonts, ofl/notosanstc)

Needs fontTools. Run it again after a change to the game's text."""
import sys
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

GAME = Path(__file__).resolve().parents[1]
text = "".join(f.read_text() for f in [*GAME.glob("src/*.ys"), GAME / "main.ys"])
chars = {ord(c) for c in text if ord(c) >= 32} | set(range(32, 127))
font = TTFont(sys.argv[1])
s = subset.Subsetter(subset.Options(layout_features=["kern"], name_IDs=[0, 1, 2, 13, 14]))
s.populate(unicodes=chars)
s.subset(font)
font = instancer.instantiateVariableFont(font, {"wght": 700})
font.save(GAME / "assets/ui.ttf")
left = [chr(c) for c in chars if c not in font.getBestCmap()]
print(len(chars), "characters, missing:", "".join(left) or "none")
