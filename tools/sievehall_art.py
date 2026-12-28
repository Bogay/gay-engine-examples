#!/usr/bin/env python3
"""Sievehall's stone: writes sievehall/assets/block.obj (a cube with its edges and corners cut
off, one unit across) and sievehall/assets/stone.png (the stone's grain, drawn on every face).

    python3 tools/sievehall_art.py
"""
import itertools
import math
import os
import random
from PIL import Image, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "..", "sievehall", "assets")
CUT = 0.07


def block():
    a, b = 0.5, 0.5 - CUT
    verts = sorted({p for s in itertools.product((-1, 1), repeat=3) for k in range(3)
                    for p in [tuple(s[i] * (a if i == k else b) for i in range(3))]})
    normals = [n for n in itertools.product((-1, 0, 1), repeat=3) if any(n)]
    lines, vt, vn = [], [], []
    for v in verts:
        lines.append("v %.4f %.4f %.4f" % v)
    faces = []
    for n in normals:
        ln = math.sqrt(sum(c * c for c in n))
        top = max(sum(v[i] * n[i] for i in range(3)) for v in verts)
        on = [i for i, v in enumerate(verts) if abs(sum(v[j] * n[j] for j in range(3)) - top) < 1e-6]
        if len(on) < 3:
            continue
        # Two axes across the face, to order its corners round it and to lay the grain on it.
        up = (0, 1, 0) if abs(n[1]) < 0.9 * ln or n[0] or n[2] else (1, 0, 0)
        if n[0] == 0 and n[2] == 0:
            up = (0, 0, 1)
        ux = (up[1] * n[2] - up[2] * n[1], up[2] * n[0] - up[0] * n[2], up[0] * n[1] - up[1] * n[0])
        lu = math.sqrt(sum(c * c for c in ux))
        ux = tuple(c / lu for c in ux)
        uy = (n[1] * ux[2] - n[2] * ux[1], n[2] * ux[0] - n[0] * ux[2], n[0] * ux[1] - n[1] * ux[0])
        uy = tuple(c / ln for c in uy)
        cen = [sum(verts[i][j] for i in on) / len(on) for j in range(3)]
        def ang(i):
            d = [verts[i][j] - cen[j] for j in range(3)]
            return math.atan2(sum(d[j] * uy[j] for j in range(3)), sum(d[j] * ux[j] for j in range(3)))
        on.sort(key=ang)
        vn.append("vn %.4f %.4f %.4f" % tuple(c / ln for c in n))
        ids = []
        for i in on:
            u = sum(verts[i][j] * ux[j] for j in range(3)) + 0.5
            w = 0.5 - sum(verts[i][j] * uy[j] for j in range(3))
            vt.append("vt %.4f %.4f" % (u, 1 - w))
            ids.append("%d/%d/%d" % (i + 1, len(vt), len(vn)))
        faces.append("f " + " ".join(ids))
    path = os.path.join(OUT, "block.obj")
    open(path, "w").write("\n".join(["# Sievehall: a block of stone (tools/sievehall_art.py)"] + lines + vt + vn + faces) + "\n")
    print(path, os.path.getsize(path), "bytes", len(faces), "faces")


def stone():
    random.seed(5)
    size = 128
    def layer(n):
        small = Image.new("L", (n, n))
        small.putdata([random.randint(0, 255) for _ in range(n * n)])
        return small.resize((size, size), Image.BICUBIC)
    a, b, c = layer(5), layer(13), layer(40)
    img = Image.new("L", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            v = 0.5 * a.getpixel((x, y)) + 0.3 * b.getpixel((x, y)) + 0.2 * c.getpixel((x, y))
            v = 178 + (v - 128) * 0.42 + random.randint(-7, 7)
            edge = min(x, y, size - 1 - x, size - 1 - y)
            v -= max(0, 10 - edge) * 3.2                     # worn dark toward the edges
            px[x, y] = max(0, min(255, int(v)))
    for _ in range(26):                                      # pits and chips
        x, y, r = random.randrange(size), random.randrange(size), random.choice((1, 1, 2, 3))
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r and 0 <= x + dx < size and 0 <= y + dy < size:
                    px[x + dx, y + dy] = max(0, px[x + dx, y + dy] - 38)
    img = img.filter(ImageFilter.GaussianBlur(0.5))
    path = os.path.join(OUT, "stone.png")
    Image.merge("RGB", (img, img, img)).quantize(48).save(path)
    print(path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    block()
    stone()
