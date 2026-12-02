#!/usr/bin/env python3
"""Draw Rough Draft's sprites and sounds, and cut its font.

    python3 tools/roughdraft_art.py roughdraft [NOTO_SANS_TC.ttf]

Writes assets/sprites.png (+ atlas, 16 px cells, pivot in the middle): TODO
(the placeholder square) and the lantern spirit it becomes, the hero and its
placeholder, the village's tree, house and lantern, the "missing" checker,
the spare parts and grass; assets/icon.png; short WAV sounds and two music
loops (the placeholder beeps and the real waltz). With a Noto Sans TC file it
also writes assets/draft.ttf, cut down to the characters the game uses
(lang/*.yaml, dialogue/*.yarn, src/*.ys), which keeps the font small. Noto
Sans TC is under the SIL Open Font License (assets/draft-OFL.txt).
"""

import json
import math
import random
import re
import struct
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "roughdraft")
FONT_SRC = sys.argv[2] if len(sys.argv) > 2 else None

INK = (20, 16, 26, 255)
CLEAR = (0, 0, 0, 0)
MAG = (255, 0, 220, 255)
BLK = (24, 24, 24, 255)
GREY = (150, 150, 160, 255)
GREY_D = (100, 100, 112, 255)
GOLD = (255, 210, 110, 255)
GOLD_L = (255, 244, 200, 255)
GOLD_D = (200, 130, 50, 255)
GREEN = (90, 160, 80, 255)
GREEN_D = (50, 110, 60, 255)
GREEN_L = (130, 200, 100, 255)
BARK = (120, 80, 50, 255)
ROOF = (180, 70, 60, 255)
WALL = (230, 210, 170, 255)
BLUE = (80, 120, 200, 255)


def checker(d, a=MAG, b=BLK, n=4):
    for y in range(0, 16, n):
        for x in range(0, 16, n):
            d.rectangle((x, y, x + n - 1, y + n - 1), fill=a if (x // n + y // n) % 2 == 0 else b)


def todo(frame):
    def f(d):
        checker(d)
        d.rectangle((0, 0, 15, 15), outline=INK)
        ey = 5 + frame
        for x in (4, 10):
            d.rectangle((x, ey, x + 1, ey + 2), fill=(255, 255, 255, 255))
            d.point((x + 1, ey + 1), fill=INK)
        d.line((5, 11, 10, 11), fill=(255, 255, 255, 255))
    return f


def spirit(frame):
    def f(d):
        # A small lantern spirit: a warm drop of light with a face.
        top = 1 + frame
        d.polygon([(7.5, top), (12, 8), (11, 13), (4, 13), (3, 8)], fill=GOLD, outline=GOLD_D)
        d.polygon([(7.5, top + 3), (10, 8), (9, 11), (6, 11), (5, 8)], fill=GOLD_L)
        d.point((6, 8), fill=INK)
        d.point((9, 8), fill=INK)
        d.line((6, 10, 9, 10), fill=GOLD_D)
    return f


def hero(frame):
    def f(d):
        b = frame
        d.polygon([(3, 5 + b), (12, 5 + b), (7.5, 0 + b)], fill=BLUE, outline=INK)
        d.ellipse((5, 4 + b, 10, 9 + b), fill=(240, 200, 160, 255), outline=INK)
        d.point((6, 6 + b), fill=INK)
        d.point((9, 6 + b), fill=INK)
        d.rectangle((5, 9 + b, 10, 13), fill=GREEN_D, outline=INK)
        legs = [(5, 14, 6, 15), (9, 14, 10, 15)] if frame == 0 else [(4, 14, 5, 15), (10, 14, 11, 15)]
        for r in legs:
            d.rectangle(r, fill=INK)
    return f


def hero_box(d):
    d.rectangle((2, 1, 13, 15), fill=GREY, outline=GREY_D)
    d.text((5, 3), "?", fill=(40, 40, 50, 255))


def missing(d):
    checker(d)
    d.rectangle((0, 0, 15, 15), outline=INK)


def tree(d):
    d.rectangle((6, 10, 9, 15), fill=BARK, outline=INK)
    d.ellipse((1, 0, 14, 12), fill=GREEN, outline=GREEN_D)
    d.ellipse((4, 2, 9, 6), fill=GREEN_L)


def house(d):
    d.rectangle((2, 7, 13, 15), fill=WALL, outline=INK)
    d.polygon([(0, 8), (7.5, 1), (15, 8)], fill=ROOF, outline=INK)
    d.rectangle((6, 10, 9, 15), fill=BARK, outline=INK)
    d.rectangle((10, 9, 12, 11), fill=(120, 180, 230, 255), outline=INK)


def lantern(lit):
    def f(d):
        d.line((7, 0, 7, 3), fill=GREY_D)
        d.rectangle((4, 3, 11, 4), fill=GREY_D, outline=INK)
        glass = GOLD if lit else (70, 70, 90, 255)
        d.rectangle((4, 5, 11, 12), fill=glass, outline=INK)
        if lit:
            d.ellipse((6, 6, 9, 11), fill=GOLD_L)
        d.rectangle((3, 13, 12, 14), fill=GREY_D, outline=INK)
        d.line((7, 14, 7, 15), fill=GREY_D)
    return f


def grass(seed):
    def f(d):
        d.rectangle((0, 0, 15, 15), fill=(62, 110, 66, 255))
        rnd = random.Random(seed)
        for _ in range(5):
            x, y = rnd.randrange(16), rnd.randrange(16)
            d.point((x, y), fill=(84, 140, 80, 255))
        if seed == 2:
            d.point((5, 5), fill=(240, 220, 120, 255))
            d.point((11, 10), fill=(240, 160, 200, 255))
    return f


def part_box(d):
    d.rounded_rectangle((0, 3, 15, 12), 2, fill=(36, 33, 46, 255), outline=(240, 220, 160, 255))
    d.line((3, 6, 12, 6), fill=(230, 230, 240, 255))
    d.line((3, 9, 9, 9), fill=(230, 230, 240, 255))


def part_bar(d):
    d.rectangle((0, 5, 15, 10), fill=(40, 20, 24, 255), outline=INK)
    d.rectangle((1, 6, 10, 9), fill=(220, 60, 70, 255))


def part_button(d):
    d.rounded_rectangle((0, 4, 15, 11), 3, fill=(90, 70, 150, 255), outline=(200, 190, 255, 255))
    d.polygon([(6, 6), (6, 10), (10, 8)], fill=(255, 255, 255, 255))


def speaker(d):
    d.rectangle((2, 6, 5, 10), fill=GREY, outline=INK)
    d.polygon([(5, 6), (10, 2), (10, 14), (5, 10)], fill=GREY, outline=INK)
    d.arc((9, 4, 15, 12), -60, 60, fill=GOLD)


def note(d):
    d.ellipse((2, 10, 7, 14), fill=GOLD, outline=INK)
    d.line((7, 12, 7, 2), fill=INK)
    d.line((7, 2, 12, 4), fill=INK, width=2)


SPRITES = [
    ("todo-0", todo(0)), ("todo-1", todo(1)), ("spirit-0", spirit(0)), ("spirit-1", spirit(1)),
    ("hero-0", hero(0)), ("hero-1", hero(1)), ("hero-box", hero_box), ("missing", missing),
    ("tree", tree), ("house", house), ("lantern-off", lantern(False)), ("lantern-on", lantern(True)),
    ("grass-0", grass(0)), ("grass-1", grass(1)), ("grass-2", grass(2)),
    ("part-box", part_box), ("part-bar", part_bar), ("part-button", part_button),
    ("speaker", speaker), ("note", note),
]


def write_sprites():
    cols = 8
    rows = (len(SPRITES) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * 16, rows * 16), CLEAR)
    regions = {}
    for i, (name, draw) in enumerate(SPRITES):
        im = Image.new("RGBA", (16, 16), CLEAR)
        draw(ImageDraw.Draw(im))
        x, y = (i % cols) * 16, (i // cols) * 16
        sheet.paste(im, (x, y))
        regions[name] = {"rect": [x, y, 16, 16], "pivot": [0.5, 0.5]}
    out = GAME / "assets"
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / "sprites.png")
    (out / "sprites.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")
    icon = Image.new("RGBA", (16, 16), CLEAR)
    todo(0)(ImageDraw.Draw(icon))
    icon.resize((32, 32), Image.NEAREST).save(out / "icon.png")


RATE = 22050


def write_wav(name, samples):
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def tone(f0, f1, secs, vol=0.25, kind="sine", fade=True):
    n = int(secs * RATE)
    out, ph = [], 0.0
    for i in range(n):
        k = i / n
        ph += (f0 + (f1 - f0) * k) / RATE
        v = (1 if ph % 1 < 0.5 else -1) if kind == "square" else random.uniform(-1, 1) if kind == "noise" else math.sin(2 * math.pi * ph)
        out.append(vol * v * ((1 - k) if fade else 1))
    return out


def silence(secs):
    return [0.0] * int(secs * RATE)


NOTE = {"C4": 262, "D4": 294, "E4": 330, "F4": 349, "G4": 392, "A4": 440, "B4": 494, "C5": 523, "D5": 587, "E5": 659, "G3": 196, "C3": 131, "F3": 175}


def write_sounds():
    random.seed(5)
    write_wav("blip", tone(900, 880, 0.03, 0.08, "square"))
    write_wav("drop", tone(500, 900, 0.08, 0.2))
    write_wav("wrong", tone(140, 110, 0.18, 0.2, "square"))
    write_wav("fixed", tone(523, 523, 0.08, 0.2) + tone(659, 659, 0.08, 0.2) + tone(784, 1046, 0.25, 0.2))
    write_wav("step", tone(300, 200, 0.03, 0.06, "noise"))
    # The placeholder music: a flat 1 kHz beep every half second, 4 s.
    beeps = []
    for _ in range(8):
        beeps += tone(1000, 1000, 0.12, 0.12, "square", fade=False) + silence(0.38)
    write_wav("beeps", beeps)
    # The real music: a waltz, 3/4 at 120 beats a minute (a bar is 1.5 s), 8 bars.
    melody = ["E4", "G4", "C5", "B4", "G4", "E4", "F4", "A4", "D5", "C5", "A4", "F4",
              "G4", "B4", "D5", "C5", "B4", "G4", "E4", "G4", "C5", "C5", "G4", "E4"]
    bass = ["C3", "F3", "G3", "C3", "C3", "F3", "G3", "C3"]
    beat = 0.5
    n = int(len(melody) * beat * RATE)
    out = [0.0] * n
    for i, m in enumerate(melody):
        f = NOTE[m]
        for j in range(int(beat * RATE)):
            t = j / RATE
            env = math.exp(-3 * t)
            out[int(i * beat * RATE) + j] += 0.12 * env * (math.sin(2 * math.pi * f * t) + 0.3 * math.sin(4 * math.pi * f * t))
    for b, m in enumerate(bass):
        f = NOTE[m]
        for j in range(int(beat * RATE)):
            t = j / RATE
            out[int(b * 3 * beat * RATE) + j] += 0.1 * math.exp(-4 * t) * math.sin(2 * math.pi * f * t)
    write_wav("waltz", out)


def write_font():
    if not FONT_SRC:
        return
    chars = set()
    for p in list((GAME / "lang").glob("*.yaml")) + list((GAME / "dialogue").glob("*.yarn")) + list((GAME / "src").glob("*.ys")) + [GAME / "main.ys"]:
        chars |= set(p.read_text(encoding="utf-8"))
    chars |= set(chr(c) for c in range(32, 127))
    text = "".join(sorted(c for c in chars if c >= " "))
    tmp = GAME / "assets" / "chars.txt"
    tmp.write_text(text, encoding="utf-8")
    subprocess.run([sys.executable, "-m", "fontTools.subset", FONT_SRC, f"--text-file={tmp}",
                    f"--output-file={GAME / 'assets' / 'draft.ttf'}", "--layout-features=*"], check=True)
    tmp.unlink()


if __name__ == "__main__":
    write_sprites()
    write_sounds()
    write_font()
    print("wrote art, sounds and font under", GAME)
