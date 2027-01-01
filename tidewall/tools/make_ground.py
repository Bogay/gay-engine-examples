#!/usr/bin/env python3
"""Make assets/land.png, the grain of the land: red is dry ground (cracks and pebbles, lit from one side), green is rock
in layers. 512 x 512, and its edges meet. make_ground.py OUT.png"""
import sys
import numpy as np
from PIL import Image

N = 512
rng = np.random.default_rng(7)
f = np.fft.fftfreq(N) * N
fx, fy = np.meshgrid(f, f)


def noise(lo, hi, stretch=1.0, slope=1.0):
    """Noise made of waves between lo and hi to the picture, 0..1."""
    r = np.hypot(fx * stretch, fy) + 1e-6
    w = np.fft.fft2(rng.normal(size=(N, N))) * ((r >= lo) & (r <= hi)) / r ** slope
    a = np.real(np.fft.ifft2(w))
    return np.clip((a - a.mean()) / a.std() / 5 + 0.5, 0, 1)


def cells(n):
    """How far each pixel is from the nearest and the next of n*n scattered points, and which is the nearest."""
    p = (np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing='ij'), -1) + rng.random((n, n, 2)) * 0.9) * N / n
    y, x = np.mgrid[0:N, 0:N]
    best, second, who = np.full((N, N), 1e9), np.full((N, N), 1e9), np.zeros((N, N), int)
    warp = (noise(3, 40) - 0.5) * 26
    for k, (a, b) in enumerate(p.reshape(-1, 2)):
        d = np.hypot((y + warp - a + N / 2) % N - N / 2, (x - warp - b + N / 2) % N - N / 2)
        near = d < best
        second = np.where(near, best, np.minimum(second, d))
        who = np.where(near, k, who)
        best = np.minimum(best, d)
    return best, second, who


def lit(h, k):
    """Light from the upper left on the heights h."""
    return (np.roll(h, (-1, -1), (0, 1)) - np.roll(h, (1, 1), (0, 1))) * k


a, b, who = cells(13)
plates = np.clip((b - a) / 7, 0, 1) ** 0.6            # 0 in a crack
where = np.clip((noise(1, 5) - 0.36) * 5, 0, 1)        # cracks only in places
h = 1 - (1 - plates) * where
h += noise(6, 120) * 0.5
stones = np.zeros((N, N))
y, x = np.mgrid[0:N, 0:N]
for _ in range(330):
    r = 1.5 + 5.5 * rng.random() ** 3
    cy, cx, sq = rng.random() * N, rng.random() * N, 0.7 + 0.6 * rng.random()
    d = np.hypot(((y - cy + N / 2) % N - N / 2) * sq, (x - cx + N / 2) % N - N / 2) / r
    stones = np.maximum(stones, np.sqrt(np.clip(1 - d ** 2, 0, 1)) * r * 0.45)
tint = np.random.default_rng(3).random(who.max() + 1)[who]
ground = 0.5 + lit(h, 0.28) + lit(stones, 0.16) + (stones > 0) * 0.07 + (noise(20, 250, slope=0.4) - 0.5) * 0.35 + (tint - 0.5) * 0.1 * where
ground -= (1 - plates) * where * 0.3

bands = noise(5, 70, stretch=6, slope=0.9)              # long across, short down
ledge = np.clip((np.abs(noise(4, 40, stretch=10) - 0.5)) * 14, 0, 1)
ca, cb, _ = cells(8)
split = np.clip((cb - ca) / 5, 0, 1)
rock = 0.5 + (bands - 0.5) * 0.75 + (noise(10, 200, slope=0.6) - 0.5) * 0.6 - (1 - ledge) * 0.15 - (1 - split) * 0.38

out = np.stack([ground, rock, np.full((N, N), 0.5)], -1)
Image.fromarray((np.clip(out, 0, 1) * 255).round().astype('uint8')).save(sys.argv[1], optimize=True)
