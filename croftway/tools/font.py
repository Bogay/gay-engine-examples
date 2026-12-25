#!/usr/bin/env python3
"""Cuts assets/noto.ttf down to the letters this game shows: python3 tools/font.py NotoSansTC[wght].ttf

The font is Noto Sans TC (OFL, https://github.com/google/fonts, ofl/notosanstc). Run it again
after a change to lang/ or to a plot's words. Needs fontTools.
"""
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent.parent
texts = [p.read_text() for p in [*HERE.glob("lang/*.yaml"), *HERE.glob("assets/plots/*/plot.yaml")]]
letters = {ord(c) for t in texts for c in t if c >= " "} | set(range(32, 127))
font = instantiateVariableFont(TTFont(sys.argv[1]), {"wght": 700})
missing = [chr(c) for c in letters if c not in font.getBestCmap()]
if missing:
    sys.exit(f"the font has no {' '.join(missing)}")
cut = subset.Subsetter(subset.Options(layout_features=[], hinting=False))
cut.populate(unicodes=letters)
cut.subset(font)
font.save(HERE / "assets" / "noto.ttf")
