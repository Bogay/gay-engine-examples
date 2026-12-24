#!/usr/bin/env python3
"""Turns painted pictures into the three textures of wordhenge-3d/assets.

    python3 tools/wordhenge3d_textures.py DIR    # DIR holds rock.png, stone.png and sky.png

The stone shader multiplies a tint by twice the texture, so `rock.png` and `stone.png` are
evened out to a mid grey on average: the picture gives the grain and its small shifts of hue,
the game gives the colour. `sky.png` becomes the upper half of a panorama (twice as wide as
tall), with the haze below the horizon. Colours are cut to a small palette to keep the files
small. `tools/wordhenge3d_assets.py` makes plain noise for the same three files instead.
Needs Pillow and numpy.
"""
import os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'wordhenge-3d', 'assets')

def save(name, a, colours):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').quantize(colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    im.save(os.path.join(OUT, name + '.png'))

def grain(src, name, keep):
    """Mean 128 in every channel; `keep` is how much of the picture's contrast stays."""
    a = np.asarray(Image.open(os.path.join(src, name + '.png')).convert('RGB').resize((256, 256), Image.LANCZOS), float)
    mean = a.reshape(-1, 3).mean(0)
    save(name, 128 + (a / mean * 128 - 128) * keep, 48)

def sky(src):
    a = np.asarray(Image.open(os.path.join(src, 'sky.png')).convert('RGB').resize((512, 128), Image.LANCZOS), float)
    haze = np.array([102, 77, 107], float)
    t = np.linspace(0, 1, 128)[:, None, None] ** .5
    below = a[-1:].mean(1, keepdims=True) * (1 - t) + haze * t
    save('sky', np.concatenate([a, np.repeat(below, 512, 1)]), 64)

if __name__ == '__main__':
    src = sys.argv[1]
    grain(src, 'rock', .8); grain(src, 'stone', 1); sky(src)
