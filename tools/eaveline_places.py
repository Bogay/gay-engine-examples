#!/usr/bin/env python3
"""Makes the pictures on the page that begins a new town in Eaveline, eaveline/assets/place-*.png.

    python3 tools/eaveline_places.py [--gay path/to/gay]

Run it from this repository's top folder, with Pillow and PyYAML installed, after a culture's houses have
changed their look. Each is a piece of one play of tools/town_shots.py.
"""
import argparse
import tempfile
from pathlib import Path

import town_shots
from PIL import Image

# {picture: (the play, the piece of it)}
PLACES = {"edo": ("close", (60, 70, 1100, 655)), "taiwan": ("taiwan-close", (40, 90, 1080, 675)),
          "europe": ("europe-close", (100, 60, 1140, 645)), "venice": ("venice-close", (150, 60, 1190, 645)), "yazd": ("yazd-second", (50, 60, 1090, 645)),
          "dong": ("dong-close", (310, 60, 1190, 555)), "iceland": ("iceland-first", (340, 75, 1190, 553)), "reef": ("reef-first", (310, 140, 890, 466)),
          "santa": ("santa-first", (320, 40, 1180, 524)),
          "planet": ("planet-first", (220, 30, 1180, 570))}
SIZE = (400, 225)

args = argparse.ArgumentParser()
args.add_argument("--gay", default="gay")
args = args.parse_args()
plays = town_shots.PLAYS | town_shots.MORE["eaveline"]
with tempfile.TemporaryDirectory() as tmp:
    for name, (play, piece) in PLACES.items():
        clicks = Path(tmp, f"{name}.jsonl")
        clicks.write_text(town_shots.recording("eaveline", plays[play]))
        picture = town_shots.shot(args.gay, "eaveline", clicks, Path(tmp, f"{name}.png"))
        small = picture.crop(piece).resize(SIZE, Image.LANCZOS)
        small.quantize(128, dither=Image.Dither.FLOYDSTEINBERG).save(f"eaveline/assets/place-{name}.png", optimize=True)
