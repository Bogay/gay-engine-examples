#!/usr/bin/env python3
"""Hushfield's font: Huninn (OFL), from quirewell/assets, with the letters its texts use. Run after a change to them.

    python3 tools/hushfield_font.py
"""
from pathlib import Path

from fontTools import subset

ROOT = Path(__file__).resolve().parent.parent
text = "".join(p.read_text() for p in (ROOT / "hushfield" / "src").glob("*.ys")) + "".join(map(chr, range(32, 127)))
options = subset.Options()
font = subset.load_font(str(ROOT / "quirewell" / "assets" / "huninn.ttf"), options)
cut = subset.Subsetter(options)
cut.populate(text=text)
cut.subset(font)
subset.save_font(font, str(ROOT / "hushfield" / "assets" / "huninn.ttf"), options)
