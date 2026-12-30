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

# ---- surfaces from the paint shop, for any part of any maker ----


def keep(name, rgb):
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("uint8"))
    im.quantize(48).save(f"strideyard/assets/surface-{name}.png", optimize=True)


def mix(a, b, k):
    return a * (1 - k[..., None]) + b * k[..., None]


# rust: more rust than paint, in two depths, with pits.
r = np.clip((cloud() - 0.33) * 7, 0, 1)
deep = np.clip((cloud() - 0.52) * 9, 0, 1)
rust = np.stack([0.66 + 0.2 * noise(50), 0.36 + 0.14 * noise(50), 0.2 + 0.08 * noise(50)], -1)
rgb = mix(mix(grey(0.8 - 0.2 * noise(30)), rust, r), rust * 0.5, deep)
keep("rust", rgb * (1 - 0.35 * (noise(90) > 0.8))[..., None])
# camo: four flat tones in blots.
a, b, d = cloud(), cloud(), cloud()
v = np.full((N, N), 0.97)
v = np.where(a > 0.52, 0.74, v)
v = np.where(b > 0.56, 0.52, v)
v = np.where(d > 0.61, 0.34, v)
keep("camo", grey(v - 0.05 * noise(60), (1, 1, 0.94)))
# carbon: a dark twill, each strand rounded.
u, w = (xx % 32) / 32, (yy % 32) / 32
over = ((xx // 32 + yy // 32) % 2) == 0
strand = np.where(over, np.sin(np.pi * w), np.sin(np.pi * u))
keep("carbon", grey(0.17 + 0.3 * strand ** 0.7 * np.where(over, 1, 0.62) + 0.04 * (((xx + yy) % 8) < 2), (0.94, 0.97, 1.06)))
# stripe: broad slanting bands, worn.
band = ((xx + yy) % 128) < 64
wear = np.clip((noise(24) * 0.6 + noise(70) * 0.4 - 0.78) * 14, 0, 1)
keep("stripe", mix(grey(np.where(band, 0.95, 0.16) - 0.1 * cloud()), grey(np.full((N, N), 0.5)), wear))
# steel: no paint, brushed one way.
brush = np.asarray(Image.fromarray((noise(120) * 255).astype("uint8")).resize((N, N)).filter(ImageFilter.BoxBlur(0))).astype(float) / 255
lines = np.repeat(rng.random((N, 1)), N, 1) * 0.6 + np.roll(np.repeat(rng.random((N, 1)), N, 1), 1, 0) * 0.4
keep("steel", grey(0.62 + 0.24 * lines + 0.06 * brush, (0.94, 0.98, 1.05)))
