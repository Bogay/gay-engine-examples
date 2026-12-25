#!/usr/bin/env python3
"""Every style of Eaveline in each culture, by day and by night, on one sheet, to look at after a change.

    python3 tools/eaveline_styles.py [--gay path/to/gay] [--out out/eaveline-styles.png]

Run it from this repository's top folder. Needs Pillow. It plays the same clicks for each style, so the pictures
differ in nothing else.
"""
import argparse
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

# Where the page of places and the seal for a town are clicked, for each culture.
TOWNS = {"edo": ("388,150", "334,654"), "taiwan": ("608,150", "278,654"), "europe": ("828,150", "334,654"), "venice": ("1048,150", "334,654"), "yazd": ("388,338", "334,654"),
         "dong": ("608,338", "334,654"), "iceland": ("828,338", "278,654"), "reef": ("388,530", "222,654"), "santa": ("608,530", "222,654"), "planet": ("828,530", "222,654")}
DAY = ["160", "14 wheel=-4", "100"]
# Two times n, which goes on from day to night. Santa's village begins by night, and there it is the other way.
NIGHT = ["100", "1 n", "60", "1 n", "20", "18 wheel=-4", "300"]


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--gay", default="gay")
    args.add_argument("--out", default="out/eaveline-styles.png")
    args = args.parse_args()
    look = Path("eaveline/src/56-styles.ys").read_text()
    count = len(re.findall(r"^- \{name: .*post:", look, re.M))
    with tempfile.TemporaryDirectory() as tmp:

        def shot(job):
            style, culture, light = job
            place, seal = TOWNS[culture]
            steps = ["3", f"1 @{place}", "1 mouse-left", "5", f"1 @{seal}", "2 mouse-left", "1 @640,300", "1 h"]
            steps += ["1 g", "1"] * style + (NIGHT if light != (culture == "santa") else DAY)
            clicks, picture = f"{tmp}/{style}-{culture}-{light}.jsonl", f"{tmp}/{style}-{culture}-{light}.png"
            subprocess.run([args.gay, "script", "tools/make_input.ys", clicks, *steps], check=True, stdout=subprocess.DEVNULL)
            subprocess.run([args.gay, "shot", "eaveline", "--input", clicks, "--out", picture], check=True, stdout=subprocess.DEVNULL)
            return Image.open(picture).convert("RGB").resize((640, 360), Image.LANCZOS)

        jobs = [(style, culture, light) for style in range(count) for culture in TOWNS for light in (0, 1)]
        with ThreadPoolExecutor(4) as pool:
            pictures = list(pool.map(shot, jobs))
    across = 2 * len(TOWNS)
    sheet = Image.new("RGB", (650 * across, 370 * count), "#2a211c")
    for i, picture in enumerate(pictures):
        sheet.paste(picture, (5 + i % across * 650, 5 + i // across * 370))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out)
    print(args.out)


if __name__ == "__main__":
    main()
