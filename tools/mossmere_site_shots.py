#!/usr/bin/env python3
"""Take the screenshots mossmere-site shows: a morning, a night and the game in Chinese.

    GE=path/to/gay-engine python3 tools/mossmere_site_shots.py

Each one is `gay-engine shot mossmere` after a recording from make_input.py, scaled up
2x with nearest-neighbour so the pixels stay sharp, into mossmere-site/public/shots/.
The night one runs half an hour of game ticks headless (about 30 s).
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import make_input  # noqa: E402

GE = os.environ.get("GE", "gay-engine")
OUT = ROOT / "mossmere-site" / "public" / "shots"

# New farm, then Space through Gran's letter (eight lines).
START = ["10", "1 enter", "20"] + ["1 space", "10"] * 8

SHOTS = {
    # The farmhand (B) tills and plants the first morning.
    "morning": (START + ["1 b", "3000"], 3120, []),
    # Nobody plays, so the clock runs to 10:37 pm: lamps, the lantern and shadows.
    "night": (START + ["60 down", "100"], 30000, []),
    # The farmhand walks to the mere on day 3, in Traditional Chinese.
    "zh-tw": (START + ["1 b", "3000"], 9000, ["--locale", "zh-TW"]),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, (steps, ticks, extra) in SHOTS.items():
            rec = Path(tmp) / f"{name}.jsonl"
            make_input.main(str(rec), steps)
            png = Path(tmp) / f"{name}.png"
            subprocess.run([GE, "shot", str(ROOT / "mossmere"), "--input", str(rec), "--ticks", str(ticks),
                            "--out", str(png), *extra], check=True, stdout=subprocess.DEVNULL)
            im = Image.open(png).convert("RGB")
            im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(OUT / f"{name}.png", optimize=True)
            print(OUT / f"{name}.png")


if __name__ == "__main__":
    main()
