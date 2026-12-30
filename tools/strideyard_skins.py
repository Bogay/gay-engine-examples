#!/usr/bin/env python3
"""Paint for the makers in strideyard/: five small textures that tile once a metre and are multiplied with a
part's own colours. Run from the repo root: python3 tools/strideyard_skins.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N = 256
rng = np.random.default_rng(7)


def noise(cells, blur=0):
    """Smooth noise that tiles, 0 to 1."""
    small = rng.random((cells, cells))
    big = np.tile(small, (3, 3))
    im = Image.fromarray((big * 255).astype("uint8")).resize((3 * N, 3 * N), Image.BICUBIC)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im.crop((N, N, 2 * N, 2 * N))).astype(float) / 255


def cloud():
    return (noise(4) * 4 + noise(9) * 2 + noise(21) + noise(60) * 0.6) / 7.6


def scratches(count, long, angle, spread, width=1):
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = rng.random(2) * N
        a = angle + (rng.random() - 0.5) * spread
        l = long * (0.3 + rng.random())
        dx, dy = np.cos(a) * l, np.sin(a) * l
        v = int(90 + rng.random() * 165)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                d.line([x + ox, y + oy, x + dx + ox, y + dy + oy], fill=v, width=width)
    return np.asarray(im).astype(float) / 255


def save(name, rgb):
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("uint8"))
    im.quantize(48).save(f"strideyard/assets/skin-{name}.png", optimize=True)


def grey(v, tint=(1, 1, 1)):
    return np.stack([v * t for t in tint], -1)


c = cloud()
# rock: thick paint, grime in patches, scratches down to the metal, specks.
v = 0.93 - 0.5 * np.clip(c - 0.45, 0, 1) - 0.17 * scratches(26, 30, 0.6, 2.4) - 0.07 * (noise(110) > 0.82)
chip = np.clip((noise(24) * 0.6 + noise(70) * 0.4 - 0.84) * 14, 0, 1)
save("rock", grey(v) * (1 - chip[..., None]) + grey(0.55 + 0.1 * noise(80), (0.72, 0.78, 0.9)) * chip[..., None])
# wren: enamel, hardly a mark, a faint weave.
yy, xx = np.mgrid[0:N, 0:N]
weave = 0.5 + 0.5 * np.sin(xx * np.pi / 8) * np.sin(yy * np.pi / 8)
save("wren", grey(0.95 - 0.05 * c - 0.035 * weave - 0.10 * scratches(6, 40, 1.2, 0.6), (0.98, 1, 1)))
# rivet: rust that eats the paint, runs downward.
r = np.clip((cloud() - 0.42) * 6, 0, 1)
run = np.asarray(Image.fromarray((np.tile(noise(40), (1, 1)) * 255).astype("uint8")).resize((N, 8)).resize((N, N))).astype(float) / 255
base = grey(0.85 - 0.25 * run - 0.2 * scratches(40, 24, 0.2, 3))
rust = np.stack([0.62 + 0.25 * noise(50), 0.34 + 0.16 * noise(50), 0.2 + 0.08 * noise(50)], -1)
save("rivet", base * (1 - r[..., None]) + rust * r[..., None])
# drift: a dark mirror with fine lines cut in it.
line = ((xx % 64) < 2) | ((yy % 85) < 2) | (((xx + yy) % 128) < 2)
save("drift", grey(0.72 + 0.28 * c - 0.3 * line, (0.95, 0.93, 1)))
# moult: chitin. Pits in rows along the shell, fine ridges, a soft change of tone, no scratch.
pit = np.clip(np.sin(xx * np.pi / 16) * np.sin(yy * np.pi / 16 + 0.9 * np.sin(xx * np.pi / 64)) * 3 - 1.9, 0, 1)
ridge = 0.5 + 0.5 * np.sin(yy * np.pi / 4 + 2 * np.sin(xx * np.pi / 64))
save("moult", grey(0.98 - 0.22 * c - 0.42 * pit - 0.1 * ridge, (0.98, 1, 0.94)))
