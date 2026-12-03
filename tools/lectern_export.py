#!/usr/bin/env python3
"""Export a Lectern deck: one PNG per slide (every build out), and a PDF.

    python3 tools/lectern_export.py DECK [--out DIR] [--scale N] [--theme dusk|paper]

DECK is a deck's name as the picker lists it (`lectern`, `standup`) or a path
to a Markdown deck in lectern/decks/. The deck is played headless by
`gay-engine shot` (GE=path/to/gay-engine, default `gay-engine` on the PATH),
so the pictures are exactly what the audience sees: it picks the deck, jumps
to each slide by typing its number, brings out its builds and waits for the
transitions, at `--scale` (2: 2560 x 1440). The PDF needs Pillow.

Three runs of `shot`: one to find the deck in the picker, one to read the
deck (the slides and their builds, from `--state`), one to take the pictures.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GAME = os.path.join(ROOT, "lectern")
GE = os.environ.get("GE", "gay-engine")
DT = 1 / 60


class Input:
    """An input recording, a tick at a time (see tools/make_input.py)."""

    def __init__(self):
        self.lines = [json.dumps({"seed": 1})]
        self.tick = 0

    def idle(self, n):
        for _ in range(n):
            self.frame([], [])

    def press(self, key, gap=2):
        self.frame([key], [key])
        self.frame([], [], released=[key])
        self.idle(gap)

    def frame(self, keys, pressed, released=()):
        self.lines.append(json.dumps({
            "dt": DT, "tick": self.tick,
            "keys": {k: True for k in keys},
            "pressed": {k: True for k in pressed},
            "released": {k: True for k in released},
            "mouse": {"x": 0, "y": 0, "down": False, "pressed": False, "released": False,
                      "wheel": 0, "wheel-x": 0},
        }))
        self.tick += 1

    def save(self, path):
        with open(path, "w") as f:
            f.write("\n".join(self.lines) + "\n")


def shot(inp, tmp, name, at=None, scale=1):
    path = os.path.join(tmp, f"{name}.jsonl")
    inp.save(path)
    state = os.path.join(tmp, f"{name}.json")
    cmd = [GE, "shot", GAME, "--input", path, "--out", os.path.join(tmp, f"{name}.png"),
           "--state", state, "--scale", str(scale)]
    if at:
        cmd += ["--at", ",".join(str(t) for t in at)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"shot failed:\n{r.stdout}\n{r.stderr}")
    with open(state) as f:
        return json.load(f)


def open_deck(inp, index, theme):
    inp.idle(3)
    if theme:
        inp.press("t")
    for _ in range(index):
        inp.press("down")
    inp.press("enter", gap=6)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("deck")
    ap.add_argument("--out", default=None)
    ap.add_argument("--scale", type=float, default=2)
    ap.add_argument("--theme", choices=["dusk", "paper"], default=None)
    a = ap.parse_args()
    name = os.path.splitext(os.path.basename(a.deck))[0]
    out = a.out or os.path.join(ROOT, "out", f"lectern-{name}")
    os.makedirs(out, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        # 1. Where the deck is in the picker.
        inp = Input()
        inp.idle(3)
        picker = shot(inp, tmp, "picker")
        names = [d["name"] for d in picker["decks"]]
        if name not in names:
            sys.exit(f"no deck {name!r}; the picker lists {names}")
        index = names.index(name)

        # 2. The deck itself: how many slides, how many builds each.
        inp = Input()
        open_deck(inp, index, False)
        inp.idle(3)
        state = shot(inp, tmp, "deck")
        theme = a.theme or state["theme"]
        flip = theme != state["theme"]
        slides = state["deck"]["slides"]

        # 3. Each slide: type its number, Enter, every build, wait, picture.
        inp = Input()
        open_deck(inp, index, False)
        if flip:
            inp.press("t")
        at = []
        for i, sl in enumerate(slides):
            for ch in str(i + 1):
                inp.press(ch)
            inp.press("enter", gap=4)
            for _ in range(sl.get("steps", 0)):
                inp.press("space", gap=4)
            inp.idle(40)
            at.append(inp.tick)
            inp.idle(1)
        shot(inp, tmp, "slides", at=at, scale=a.scale)

        pngs = []
        for i, t in enumerate(at):
            src = os.path.join(tmp, f"slides-{t:05}.png")
            dst = os.path.join(out, f"slide-{i + 1:02}.png")
            os.replace(src, dst)
            pngs.append(dst)

    print(f"{len(pngs)} slides in {out}")
    try:
        from PIL import Image
    except ImportError:
        print("no Pillow: the PNGs are there, but no PDF (pip install pillow)")
        return
    pages = [Image.open(p).convert("RGB") for p in pngs]
    pdf = os.path.join(out, f"{name}.pdf")
    pages[0].save(pdf, save_all=True, append_images=pages[1:], resolution=144 * a.scale / 2)
    print(f"{pdf}: {os.path.getsize(pdf) // 1024} KB")


if __name__ == "__main__":
    main()
