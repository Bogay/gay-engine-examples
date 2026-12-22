#!/usr/bin/env python3
"""Make Halcyard's island heights, ground textures, icon and sounds.

    python3 tools/halcyard_art.py halcyard

Writes halcyard/data/heights-halcyard.json (the main island's height map:
129 x 129 heights 8 m apart, in tenths of a metre, row after row along +z)
and halcyard/assets/: the ground's tiling textures (sand, grass, rock), the
icon, and the sounds (a sea loop, footsteps on sand and grass). Everything
comes from fixed seeds, so running it again gives the same files.
"""

import json
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image

W = 129      # heights a side
CELL = 8.0   # metres between them


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def value_noise(x, z, size, seed):
    """Smooth noise in -1..1 with features `size` metres wide."""
    grid = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    u, v = x / size, z / size
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = smooth(u - i), smooth(v - j)
    g = lambda a, b: grid[(j + b) % 64, (i + a) % 64]
    return (g(0, 0) * (1 - fu) + g(1, 0) * fu) * (1 - fv) + (g(0, 1) * (1 - fu) + g(1, 1) * fu) * fv


def bump(x, z, cx, cz, r):
    return smooth(1 - np.hypot(x - cx, z - cz) / r)


def island():
    z, x = np.mgrid[0:W, 0:W] * CELL
    # The shore: a rough circle pulled in and out, with a cove in the south.
    a = np.arctan2(z - 512, x - 512)
    shore = 385 + 34 * np.sin(3 * a + 0.6) + 20 * np.sin(5 * a + 2) + 22 * value_noise(x, z, 130, 3)
    shore -= 85 * np.exp(-((a - 1.45) / 0.26) ** 2)
    inland = shore - np.hypot(x - 512, z - 512)     # metres from the shore, under 0 in the sea
    h = np.where(inland > 0, 1.6 * smooth(inland / 26) + 13 * smooth((inland - 18) / 190), -9 * smooth(-inland / 70))
    land = smooth((inland - 25) / 110)
    h += land * (5 * value_noise(x, z, 105, 5) + 1.6 * value_noise(x, z, 41, 7))
    # The hill, 120 m high, with a shoulder on its south-east side (the sundial's
    # terrace) and a lower ridge to the east.
    h += 98 * bump(x, z, 400, 400, 285) * land
    h += 24 * bump(x, z, 690, 470, 190) * land
    top = bump(x, z, 400, 400, 34)
    h = h * (1 - top) + 119 * top
    terrace = smooth(bump(x, z, 505, 500, 70) * 1.5)
    h = h * (1 - terrace) + 71 * terrace
    # The islet the bridge leads to, low where it lands and with a knoll behind.
    a = np.arctan2(z - 890, x - 552)
    inland = 54 + 5 * np.sin(2 * a + 1) + 4 * np.sin(5 * a) - np.hypot(x - 552, z - 890)
    islet = np.where(inland > 0, 1.9 * smooth(inland / 14) + 2 * smooth((inland - 14) / 30), -9 * smooth(-inland / 34))
    islet += 8 * bump(x, z, 566, 906, 34)
    return np.maximum(h, islet)


def heights(path):
    h = np.round(island() * 10).astype(int)
    slope = np.hypot(*np.gradient(h / 10, CELL))
    print(f"heights: {h.min() / 10} to {h.max() / 10} m, steepest {np.degrees(np.arctan(slope.max())):.0f} degrees")
    rows = ",\n".join(", ".join(map(str, r)) for r in h.tolist())
    path.write_text(f'{{"w": {W}, "cell": {int(CELL)}, "unit": 0.1, "heights": [\n{rows}\n]}}\n')
    return h


def fine_heights(h):
    """The heights every 2 m, on the same curve src/20-ground.ys draws."""
    def along(a):
        n = a.shape[1]
        i = np.arange((n - 1) * 4 + 1)
        j, k = i // 4, (i % 4) / 4
        at = lambda d: a[:, np.clip(j + d, 0, n - 1)]
        return (at(-1) * (2 * k**2 - k**3 - k) + at(0) * (3 * k**3 - 5 * k**2 + 2) + at(1) * (k + 4 * k**2 - 3 * k**3) + at(2) * (k**3 - k**2)) / 2
    return along(along(h / 10).T).T


def from_linear(v):
    """The byte a shader reads back as v: images hold sRGB, shaders read linear light."""
    v = np.clip(v, 0, 1)
    return np.round(255 * np.where(v < 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)).astype("uint8")


def maps(h):
    """What the shaders know about the ground, a pixel every 2 m. land: the
    height in 16 bits, (metres + 20) * 400, high byte in red and low in green.
    lay: the way it faces in red and green, and in blue 0 to 1 from 9 m under
    the sea to 3 m above it."""
    fine = fine_heights(h)
    deep = np.round((fine + 20) * 400).astype(int)
    zero = np.zeros_like(deep)
    Image.fromarray(np.dstack([deep // 256, deep % 256, zero]).astype("uint8")).save(OUT / "assets/land.png")
    dz, dx = np.gradient(fine, 2.0)
    up = 1 / np.sqrt(1 + dx**2 + dz**2)
    lay = np.dstack([from_linear(0.5 - dx * up / 2), from_linear(0.5 - dz * up / 2), from_linear((fine + 9) / 12)])
    Image.fromarray(lay).save(OUT / "assets/lay.png")


def tile(base, spread, blur, seed, streak=1.0, size=256):
    """A texture that tiles: filtered noise over a base colour."""
    noise = np.random.default_rng(seed).random((size, size))
    fy, fx = np.meshgrid(np.fft.fftfreq(size), np.fft.fftfreq(size), indexing="ij")
    out = np.zeros((size, size))
    for b, k in ((blur, 1.0), (blur * 5, 0.5)):
        f = np.exp(-((fx * b) ** 2 + (fy * b * streak) ** 2))
        n = np.real(np.fft.ifft2(np.fft.fft2(noise) * f))
        out += k * (n - n.mean()) / n.std()
    rgb = np.array(base) + out[..., None] * np.array(spread)
    return Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"))


def icon(h):
    land = np.clip(h / 1200, 0, 1)[..., None]
    sea, sand, grass, stone = (np.array(c) for c in ((58, 134, 168), (226, 208, 158), (104, 148, 78), (196, 190, 176)))
    rgb = np.where(h[..., None] < 0, sea, np.where(h[..., None] < 25, sand, grass * (1 - land) + stone * land))
    Image.fromarray(rgb.astype("uint8")).resize((64, 64), Image.LANCZOS).save(OUT / "assets/icon.png")


def save_wav(name, x, rate=22050):
    x = np.clip(x / max(1e-9, np.abs(x).max()) * 0.8, -1, 1)
    with wave.open(str(OUT / f"assets/{name}.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes((x * 32767).astype("<i2").tobytes())


def band(n, lo, hi, seed, rate=22050):
    """Looping noise between two pitches."""
    spec = np.fft.rfft(np.random.default_rng(seed).normal(size=n))
    f = np.fft.rfftfreq(n, 1 / rate)
    return np.fft.irfft(spec * np.exp(-((f / hi) ** 2)) * (1 - np.exp(-((f / lo) ** 2))), n)


def sounds():
    n = 22050 * 8
    t = np.arange(n) / n
    swell = 0.45 + 0.35 * np.sin(2 * np.pi * t * 1 - 1) ** 2 + 0.2 * np.sin(2 * np.pi * t * 3) ** 2
    save_wav("sea", band(n, 90, 900, 1) * swell)
    m = 2600
    env = np.exp(-np.arange(m) / 420) * np.minimum(1, np.arange(m) / 60)
    # Taking something (a small chime), the dial's stone turning.
    t = np.arange(9000) / 22050
    save_wav("take", sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((880, 9), (1320, 12), (2640, 20))))
    save_wav("turn", band(12000, 60, 420, 4) * np.sin(np.pi * np.arange(12000) / 12000) ** 0.5)
    save_wav("step-sand", band(m, 700, 3200, 2) * env)
    save_wav("step-grass", band(m, 250, 1500, 3) * env)


if __name__ == "__main__":
    OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "halcyard")
    h = heights(OUT / "data/heights-halcyard.json")
    maps(h)
    icon(h)
    sounds()
