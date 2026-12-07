#!/usr/bin/env python3
"""Cut a shaded relief picture of the world into map image tiles for Wayglass.

    python3 tools/wayglass_relief.py                 # zoom 0-5 (1,365 tiles, about 7 MB, 16 s)
    python3 tools/wayglass_relief.py --max-zoom 3    # quicker, smaller

Wayglass's Relief layer (key 6) draws 256 px JPEG tiles fetched over HTTP
as images (the engine's `http-image`, Bogay/ysengine#470) under its vector
lines, the way a slippy map draws raster tiles. The tiles are written to
wayglass-atlas/static/relief/{z}/{x}/{y}.jpg, which the atlas serves as
static files (not in git, like the atlas's database).

The picture is Natural Earth's "Cross Blended Hypso with Shaded Relief and
Water" (public domain, https://www.naturalearthdata.com), 10,800 x 5,400
pixels in plate carree, as it is shipped in the basemap-data wheel on PyPI
(mpl_toolkits/basemap_data/shadedrelief.jpg). The wheel is downloaded with
pip into --cache once. Each tile is reprojected to Web Mercator here: a
tile's rows are spaced evenly in Mercator y, so each row reads the picture
at its own latitude.

Needs numpy and Pillow.
"""
import argparse, math, os, subprocess, sys, zipfile

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILE = 256
MEMBER = "mpl_toolkits/basemap_data/shadedrelief.jpg"


def picture(cache):
    path = os.path.join(cache, "shadedrelief.jpg")
    if not os.path.exists(path):
        os.makedirs(cache, exist_ok=True)
        wheels = [f for f in os.listdir(cache) if f.startswith("basemap_data") and f.endswith(".whl")]
        if not wheels:
            print("downloading basemap-data (30 MB) for its shaded relief picture", file=sys.stderr)
            subprocess.run([sys.executable, "-m", "pip", "download", "basemap-data==2.0.0", "--no-deps",
                            "-d", cache], check=True)
            wheels = [f for f in os.listdir(cache) if f.startswith("basemap_data") and f.endswith(".whl")]
        with zipfile.ZipFile(os.path.join(cache, wheels[0])) as z, open(path + ".part", "wb") as f:
            f.write(z.read(MEMBER))
        os.replace(path + ".part", path)
    Image.MAX_IMAGE_PIXELS = None
    return np.asarray(Image.open(path).convert("RGB"))


def tile(src, z, x, y):
    """Tile z/x/y: Web Mercator rows and columns, read from the plate carree picture."""
    h, w, _ = src.shape
    n = 2 ** z
    # Pixel centres across the tile, as Mercator 0..1.
    t = (np.arange(TILE) + 0.5) / TILE
    mx = (x + t) / n
    my = (y + t) / n
    lon = mx * 360.0 - 180.0
    lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * my))))
    cols = np.clip(((lon + 180.0) / 360.0 * w).astype(int), 0, w - 1)
    rows = np.clip(((90.0 - lat) / 180.0 * h).astype(int), 0, h - 1)
    # Bilinear would be smoother, but the deepest zoom is about the picture's
    # own resolution, so nearest is enough; shallow zooms average a block.
    step = max(1, int(w / (n * TILE)))
    if step > 1:
        acc = np.zeros((TILE, TILE, 3))
        for dy in range(step):
            for dx in range(step):
                acc += src[np.clip(rows + dy - step // 2, 0, h - 1)][:, np.clip(cols + dx - step // 2, 0, w - 1)]
        return Image.fromarray((acc / (step * step)).astype(np.uint8))
    return Image.fromarray(src[rows][:, cols])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-zoom", type=int, default=5)
    ap.add_argument("--cache", default=os.path.join(ROOT, "out", "relief-cache"))
    ap.add_argument("--out", default=os.path.join(ROOT, "wayglass-atlas", "static", "relief"))
    ap.add_argument("--quality", type=int, default=82)
    a = ap.parse_args()
    src = picture(a.cache)
    count = size = 0
    for z in range(a.max_zoom + 1):
        n = 2 ** z
        for x in range(n):
            os.makedirs(os.path.join(a.out, str(z), str(x)), exist_ok=True)
            for y in range(n):
                path = os.path.join(a.out, str(z), str(x), f"{y}.jpg")
                tile(src, z, x, y).save(path, quality=a.quality)
                count += 1
                size += os.path.getsize(path)
        print(f"zoom {z}: {n * n} tiles", file=sys.stderr)
    print(f"wrote {count} tiles ({size / 1e6:.1f} MB) into {a.out}")


if __name__ == "__main__":
    main()
