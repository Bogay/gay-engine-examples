#!/usr/bin/env python3
"""Every style of Archline by day and by night on one sheet, to look at after a change.

    python3 tools/archline_styles.py [--gay path/to/gay] [--out out/archline-styles.png]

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

TOWN = ["5", "1 @278,654", "2 mouse-left", "1 @640,300", "1 h"]
DAY = ["160", "14 wheel=-4", "100"]
NIGHT = ["100", "1 n", "60", "1 n", "20", "18 wheel=-4", "300"]


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--gay", default="gay")
    args.add_argument("--out", default="out/archline-styles.png")
    args = args.parse_args()
    look = Path("archline/src/55-look.ys").read_text()
    count = len(re.findall(r"^- \{name: .*post:", look, re.M))
    with tempfile.TemporaryDirectory() as tmp:

        def shot(job):
            style, light = job
            steps = TOWN + ["1 g", "1"] * style + (NIGHT if light else DAY)
            clicks, picture = f"{tmp}/{style}-{light}.jsonl", f"{tmp}/{style}-{light}.png"
            subprocess.run([args.gay, "script", "tools/make_input.ys", clicks, *steps], check=True, stdout=subprocess.DEVNULL)
            subprocess.run([args.gay, "shot", "archline", "--input", clicks, "--out", picture], check=True, stdout=subprocess.DEVNULL)
            return Image.open(picture).convert("RGB").resize((800, 450), Image.LANCZOS)

        jobs = [(style, light) for style in range(count) for light in (0, 1)]
        with ThreadPoolExecutor(4) as pool:
            pictures = list(pool.map(shot, jobs))
    sheet = Image.new("RGB", (1620, 460 * count), "#2a211c")
    for (style, light), picture in zip(jobs, pictures):
        sheet.paste(picture, (5 + light * 810, 5 + style * 460))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out)
    print(args.out)


if __name__ == "__main__":
    main()
