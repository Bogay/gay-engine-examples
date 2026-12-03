#!/usr/bin/env python3
"""Write Reedloom's instrument samples and window icon into reedloom/assets/.

    python3 tools/reedloom_sounds.py

GAY Engine plays sounds from files and can only change their volume, pitch and
pan (see reedloom/FRICTION.md), so every instrument is made here, ahead of
time, from a few lines of synthesis (no outside files):

- Tones (`saw`, `square`, `soft`, `reed`, `pad`, `organ`) are seamless
  one-second loops at 131 Hz (C3 plus 2.5 cents). A loop of exactly one second
  holds a whole number of cycles of every partial at a whole number of hertz,
  so the loop point never clicks, and the pad's detuned saws (130, 131 and
  132 Hz) still meet at the seam. The game plays them as looping voices and
  shapes them with volume ramps (its envelopes), and plays notes by pitch.
- `pluck` and `bell` are one-shots at the same 131 Hz.
- The drums are one-shots at their own pitch.

Partials stop below the Nyquist frequency up to pitch 6 (about D#5 above the
sample's C3; the engine clamps pitch at 8), so notes up there don't alias.
"""

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

GAME = Path(__file__).resolve().parent.parent / "reedloom"
RATE = 44100
BASE = 131.0  # every tone's pitch 1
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


T1 = np.arange(RATE) / RATE  # one second, the loop


def partials(freq, amps, phases=None):
    out = np.zeros(RATE)
    for n, a in amps:
        ph = 0.0 if phases is None else phases[n]
        out += a * np.sin(2 * math.pi * freq * n * T1 + ph)
    return out


def tones():
    rand = {n: RNG.uniform(0, 2 * math.pi) for n in range(1, 64)}
    saw = [(n, 1 / n) for n in range(1, 27)]
    write_wav("saw", partials(BASE, saw), rms=0.2)
    write_wav("square", partials(BASE, [(n, 1 / n) for n in range(1, 27, 2)]), rms=0.2)
    write_wav("soft", partials(BASE, [(1, 1), (2, 0.3), (3, 0.08)]), rms=0.22)
    # A reedy tone: odd partials falling off fast, a touch of the even ones.
    write_wav("reed", partials(BASE, [(n, (1 if n % 2 else 0.18) / n**1.4) for n in range(1, 27)], rand), rms=0.2)
    # Three slightly detuned saws: a slow, wide chorus.
    pad = sum(partials(f, [(n, 1 / n) for n in range(1, 21)], {n: RNG.uniform(0, 6.3) for n in range(1, 21)})
              for f in (130.0, 131.0, 132.0))
    write_wav("pad", pad, rms=0.2)
    write_wav("organ", partials(BASE, [(1, 1), (2, 0.6), (4, 0.35), (6, 0.15), (8, 0.1)]), rms=0.2)


def env(n, attack, decay):
    t = np.arange(n) / RATE
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def pluck():
    # Karplus-Strong: a burst of noise in a delay line, averaged as it goes round.
    period = RATE / BASE
    n = int(RATE * 1.6)
    d = int(period)
    frac = period - d
    buf = list(RNG.uniform(-1, 1, d + 2))
    out = np.zeros(n)
    for i in range(n):
        a = buf[i]
        b = buf[i + 1]
        v = a + frac * (b - a)
        out[i] = v
        buf.append(0.498 * (v + buf[i + 1]))
    write_wav("pluck", out * env(n, 0.002, 0.7), rms=0.18)


def bell():
    n = int(RATE * 2.2)
    t = np.arange(n) / RATE
    index = 3.5 * np.exp(-t / 0.35)
    x = np.sin(2 * math.pi * BASE * 2 * t + index * np.sin(2 * math.pi * BASE * 7 * t))
    x += 0.5 * np.sin(2 * math.pi * BASE * t)
    write_wav("bell", x * env(n, 0.002, 0.8), rms=0.17)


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
    tones()
    pluck()
    bell()
    drums()
    icon()
    print("wrote", sorted(p.name for p in (GAME / "assets").iterdir()))
