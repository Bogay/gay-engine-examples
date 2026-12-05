#!/usr/bin/env python3
"""Write Reedloom's drum samples and window icon into reedloom/assets/.

    python3 tools/reedloom_sounds.py

The drums are one-shots at their own pitch, made here from a few lines of
synthesis (no outside files). The synth tracks' instruments are not files:
the game makes them itself at start, and again when a track's wave or tone
changes, with `sound-make` (reedloom/src/35-synth.ys).
"""

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

GAME = Path(__file__).resolve().parent.parent / "reedloom"
RATE = 44100
RNG = np.random.default_rng(7)


def write_wav(name, x, rms=None, peak=0.89):
    import wave

    x = np.asarray(x, dtype=np.float64)
    if rms:
        x = x * (rms / max(1e-9, math.sqrt(float(np.mean(x * x)))))
    top = float(np.max(np.abs(x)))
    if top > peak:
        x = x * (peak / top)
    data = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)


def hp(x, k=1):
    for _ in range(k):
        x = np.diff(x, prepend=0)
    return x


def lp(x, a):
    out = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc)
        out[i] = acc
    return out


def drums():
    # Kick: a sine falling from 150 to 45 Hz, and a click.
    n = int(RATE * 0.5)
    t = np.arange(n) / RATE
    f = 45 + 105 * np.exp(-t / 0.045)
    ph = 2 * math.pi * np.cumsum(f) / RATE
    kick = np.sin(ph) * np.exp(-t / 0.22) + 0.3 * RNG.uniform(-1, 1, n) * np.exp(-t / 0.003)
    write_wav("kick", kick, peak=0.95)

    # Snare: a body at 185 Hz and bright noise.
    n = int(RATE * 0.3)
    t = np.arange(n) / RATE
    body = np.sin(2 * math.pi * 185 * t) * np.exp(-t / 0.05)
    noise = hp(RNG.uniform(-1, 1, n)) * np.exp(-t / 0.09)
    write_wav("snare", 0.7 * body + 0.6 * noise, peak=0.85)

    # Clap: three quick bursts and a tail of band-limited noise.
    n = int(RATE * 0.35)
    t = np.arange(n) / RATE
    shape = np.zeros(n)
    for k, at in enumerate((0, 0.011, 0.023)):
        tt = t - at
        shape += np.where(tt >= 0, np.exp(-np.maximum(tt, 0) / (0.006 if k < 2 else 0.11)), 0)
    clap = lp(hp(RNG.uniform(-1, 1, n)), 0.35) * shape
    write_wav("clap", clap, peak=0.85)

    # Hats: noise high-passed twice; closed is short, open rings.
    for name, decay, secs in (("hat", 0.022, 0.12), ("openhat", 0.2, 0.6)):
        n = int(RATE * secs)
        t = np.arange(n) / RATE
        x = hp(RNG.uniform(-1, 1, n), 2)
        # Metallic: a few square partials ring under the noise.
        metal = sum(np.sign(np.sin(2 * math.pi * f * t)) for f in (3140, 4310, 5170, 6880))
        write_wav(name, (0.8 * x / 4 + 0.08 * metal) * np.exp(-t / decay), peak=0.6)

    # Rim: a short knock.
    n = int(RATE * 0.08)
    t = np.arange(n) / RATE
    rim = (np.sin(2 * math.pi * 820 * t) + 0.6 * np.sin(2 * math.pi * 1650 * t)) * np.exp(-t / 0.012)
    write_wav("rim", rim, peak=0.7)

    # Tom: a falling sine.
    n = int(RATE * 0.5)
    t = np.arange(n) / RATE
    f = 110 + 90 * np.exp(-t / 0.08)
    tom = np.sin(2 * math.pi * np.cumsum(f) / RATE) * np.exp(-t / 0.18)
    write_wav("tom", tom, peak=0.85)

    # Cowbell: two square tones, band-limited by a gentle low-pass.
    n = int(RATE * 0.35)
    t = np.arange(n) / RATE
    bell = np.sign(np.sin(2 * math.pi * 545 * t)) + np.sign(np.sin(2 * math.pi * 815 * t))
    write_wav("cowbell", lp(bell, 0.3) * np.exp(-t / 0.08), peak=0.6)


def icon():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2, 2, 61, 61], radius=10, fill=(28, 24, 36, 255))
    on = {(0, 0), (1, 1), (2, 2), (3, 0), (0, 3), (2, 1), (3, 3)}
    for r in range(4):
        for c in range(4):
            colour = (240, 178, 92, 255) if (c, r) in on else (70, 62, 84, 255)
            x, y = 9 + c * 12, 9 + r * 12
            d.rounded_rectangle([x, y, x + 9, y + 9], radius=2, fill=colour)
    img.save(GAME / "assets" / "icon.png")


if __name__ == "__main__":
    (GAME / "assets").mkdir(parents=True, exist_ok=True)
    drums()
    icon()
    print("wrote", sorted(p.name for p in (GAME / "assets").iterdir()))
