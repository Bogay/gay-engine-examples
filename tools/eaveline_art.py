#!/usr/bin/env python3
"""Eaveline's sounds, icon and font.

    python3 tools/eaveline_art.py [YujiSyuku-Regular.ttf]

With the font given (OFL, https://github.com/google/fonts/tree/main/ofl/yujisyuku)
it also cuts it down to the letters the game uses. Needs numpy, Pillow and fontTools.
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "eaveline" / "assets"
RATE = 44100
SIGNS = "家道川垣木階消戻進春夏秋冬夜昼町白軒の線"


def save(name, x):
    x = x / max(1e-6, np.abs(x).max()) * 0.8
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((x * 32767).astype("<i2").tobytes())


def knock(freqs, secs, decay, noise=0.3, seed=1):
    """A block of wood: a few partials that die fast, and the click of the hit."""
    t = np.arange(int(RATE * secs)) / RATE
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in freqs)
    click = np.random.default_rng(seed).standard_normal(len(t)) * np.exp(-t * decay * 6)
    return (x + noise * click) * np.minimum(1, t * 2000)


def pluck(freq, secs):
    """A koto string (Karplus-Strong), plucked a fifth of the way along."""
    n = int(RATE / freq)
    burst = np.random.default_rng(5).uniform(-1, 1, n)
    burst = np.convolve(np.r_[burst, burst, burst], np.ones(4) / 4, "same")[n:2 * n]
    burst -= np.roll(burst, n // 5)
    out = np.zeros(int(RATE * secs))
    line = burst.copy()
    for i in range(0, len(out), n):
        k = min(n, len(out) - i)
        out[i:i + k] = line[:k]
        line = 0.996 * (0.62 * line + 0.38 * np.roll(line, 1))
    t = np.arange(len(out)) / RATE
    return out * np.exp(-t * 1.6) * np.minimum(1, (secs - t) * 20)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    save("tok", knock([(820, 1, 38), (1710, 0.5, 60), (2630, 0.2, 90)], 0.25, 60))
    save("gate", knock([(190, 1, 14), (402, 0.6, 20), (810, 0.3, 34)], 0.6, 25, 0.2, 2))
    save("pluck", pluck(293.66, 1.8))
    Image.new("RGBA", (4, 4), "white").save(OUT / "white.png")
    if len(sys.argv) > 1:
        text = SIGNS + "".join(map(chr, range(32, 127)))
        subprocess.run([sys.executable, "-m", "fontTools.subset", sys.argv[1], f"--text={text}",
                        f"--output-file={OUT / 'yuji.ttf'}", "--layout-features=", "--no-hinting"], check=True)
    icon = Image.new("RGBA", (128, 128))
    d = ImageDraw.Draw(icon)
    d.rounded_rectangle((4, 4, 123, 123), 14, "#b8402c")
    d.text((64, 62), "軒", "#f7ecd2", ImageFont.truetype(str(OUT / "yuji.ttf"), 96), "mm")
    icon.save(OUT / "icon.png")


if __name__ == "__main__":
    main()
