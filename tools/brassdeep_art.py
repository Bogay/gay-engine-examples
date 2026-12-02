#!/usr/bin/env python3
"""Make Brassdeep's art and sounds: python3 tools/brassdeep_art.py brassdeep

GAY Engine's 3D meshes draw vertex colours but no textures yet, so every
"texture" here is pixel art turned into geometry: each run of same-coloured
pixels in a row becomes one quad with that colour. Walls are 2 x 3 x 2 boxes
(sides only), billboards (enemies, pickups) are flat quads in the XY plane
facing +Z with their feet at y = 0, and the floor and ceiling are big plates.

Also writes the HUD sprites (weapons, icons) as a PNG atlas, the sounds and
the music loop. Everything is drawn from code; nothing is copied.
"""

import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

from PIL import Image

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "brassdeep")
RATE = 22050


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lin(c):
    """sRGB 0..255 to linear 0..1 (glTF vertex colours are linear)."""
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return [f(c[0]), f(c[1]), f(c[2]), 1.0]


class Canvas:
    """A small pixel grid; None is transparent."""

    def __init__(self, w, h, fill=None):
        self.w, self.h = w, h
        self.px = [[fill for _ in range(w)] for _ in range(h)]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.put(i, j, c)

    def disc(self, cx, cy, r, c):
        for j in range(self.h):
            for i in range(self.w):
                if (i + 0.5 - cx) ** 2 + (j + 0.5 - cy) ** 2 <= r * r:
                    self.put(i, j, c)

    def line(self, x0, y0, x1, y1, c):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            self.put(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n), c)

    def outline(self, c):
        """A one pixel outline around every opaque pixel."""
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is None:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < self.w and 0 <= yy < self.h and self.px[yy][xx] not in (None, c):
                            add.append((x, y))
                            break
        for x, y in add:
            self.px[y][x] = c

    def flip(self):
        out = Canvas(self.w, self.h)
        out.px = [list(reversed(r)) for r in self.px]
        return out

    def png(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is not None:
                    im.putpixel((x, y), rgb(self.px[y][x]) + (255,))
        return im


# ---------------------------------------------------------------- glb writer

class Mesh:
    def __init__(self):
        self.pos, self.nrm, self.col, self.idx = [], [], [], []

    def quad(self, a, b, c, d, n, color):
        """Corners in order around the quad; both sides are drawn."""
        base = len(self.pos)
        for p in (a, b, c, d):
            self.pos.append(p)
            self.nrm.append(n)
            self.col.append(lin(rgb(color)))
        self.idx += [base, base + 1, base + 2, base, base + 2, base + 3]

    def write(self, path):
        def pack(rows, fmt):
            return b"".join(struct.pack(fmt, *r) for r in rows)
        blobs = [pack(self.pos, "<3f"), pack(self.nrm, "<3f"), pack(self.col, "<4f"),
                 struct.pack(f"<{len(self.idx)}I", *self.idx)]
        views, off, data = [], 0, b""
        for b in blobs:
            views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b)})
            data += b
            off += len(b)
            while len(data) % 4:
                data += b"\0"
                off += 1
        lo = [min(p[i] for p in self.pos) for i in range(3)]
        hi = [max(p[i] for p in self.pos) for i in range(3)]
        n = len(self.pos)
        doc = {
            "asset": {"version": "2.0", "generator": "brassdeep_art.py"},
            "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2},
                                        "indices": 3}]}],
            "buffers": [{"byteLength": len(data)}],
            "bufferViews": views,
            "accessors": [
                {"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": lo, "max": hi},
                {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
                {"bufferView": 2, "componentType": 5126, "count": n, "type": "VEC4"},
                {"bufferView": 3, "componentType": 5125, "count": len(self.idx), "type": "SCALAR"},
            ],
        }
        js = json.dumps(doc, separators=(",", ":")).encode()
        while len(js) % 4:
            js += b" "
        body = struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(data), 0x004E4942) + data
        path.write_bytes(struct.pack("<III", 0x46546C67, 2, 12 + len(body)) + body)
        return len(self.idx) // 3


def runs(row):
    """(start, length, colour) for each run of one opaque colour."""
    out, x = [], 0
    while x < len(row):
        c = row[x]
        n = 1
        while x + n < len(row) and row[x + n] == c:
            n += 1
        if c is not None:
            out.append((x, n, c))
        x += n
    return out


def billboard(cv, scale, lift=0.0):
    """Pixel art as quads in the XY plane, facing +Z, centred on x, feet at y = lift."""
    m = Mesh()
    w = cv.w * scale
    for y, row in enumerate(cv.px):
        top = lift + (cv.h - y) * scale
        bot = top - scale
        for x, n, c in runs(row):
            x0 = x * scale - w / 2
            x1 = x0 + n * scale
            m.quad((x0, bot, 0), (x1, bot, 0), (x1, top, 0), (x0, top, 0), (0, 0, 1), c)
    return m


def wall_box(face):
    """A 2 x 3 x 2 box (centred on x/z, from y 0 to 3): its four sides wear `face` (16 x 24)."""
    m = Mesh()
    s = 2 / face.w
    t = 3 / face.h
    sides = [  # origin corner, along-face direction, outward normal
        ((-1, 1), (1, 0), (0, 0, 1)),
        ((1, -1), (-1, 0), (0, 0, -1)),
        ((1, 1), (0, -1), (1, 0, 0)),
        ((-1, -1), (0, 1), (-1, 0, 0)),
    ]
    # The top, which only the scene editor's 3D tool (looking down from above) sees.
    top = face.px[0][0] or "#303030"
    m.quad((-1, 3, -1), (1, 3, -1), (1, 3, 1), (-1, 3, 1), (0, 1, 0), top)
    for (ox, oz), (dx, dz), n in sides:
        for y, row in enumerate(face.px):
            top = 3 - y * t
            bot = top - t
            for x, k, c in runs(row):
                a = (ox + dx * x * s, oz + dz * x * s)
                b = (ox + dx * (x + k) * s, oz + dz * (x + k) * s)
                m.quad((a[0], bot, a[1]), (b[0], bot, b[1]), (b[0], top, b[1]), (a[0], top, a[1]), n, c)
    return m


# ---------------------------------------------------------------- wall faces

def face_brass(seed):
    r = random.Random(seed)
    cv = Canvas(16, 24, "#9a6a24")
    for y in (0, 11, 12, 23):
        cv.rect(0, y, 16, 1, "#4a3010")
    cv.rect(0, 0, 1, 24, "#5a3a14")
    cv.rect(15, 0, 1, 24, "#5a3a14")
    for y0 in (1, 13):
        cv.rect(1, y0, 14, 1, "#c89238")
        cv.rect(1, y0 + 9, 14, 1, "#6e4a18")
        for x in (2, 13):
            for y in (y0 + 1, y0 + 8):
                cv.put(x, y, "#f0c860")
    for _ in range(6):
        cv.put(r.randrange(2, 14), r.randrange(2, 22), "#7e5420")
    cv.rect(6, 15, 4, 3, "#3a6a5a")  # a verdigris stain
    cv.put(7, 18, "#3a6a5a")
    return cv


def face_rust(seed):
    r = random.Random(seed)
    cv = Canvas(16, 24, "#6a3424")
    for row in range(8):
        y = row * 3
        cv.rect(0, y, 16, 1, "#2e1610")
        off = 0 if row % 2 else 4
        for x in range(off, 16, 8):
            cv.rect(x, y, 1, 3, "#2e1610")
        for x in range(16):
            if r.random() < 0.15:
                cv.put(x, y + 1 + r.randrange(2), r.choice(["#8a4a2c", "#5a2a1c", "#a0582c"]))
    return cv


def face_stone(seed):
    r = random.Random(seed)
    cv = Canvas(16, 24, "#4a5258")
    for y in (0, 8, 16):
        cv.rect(0, y, 16, 1, "#262c30")
        x = r.randrange(3, 13)
        cv.rect(x, y, 1, 8, "#262c30")
    for _ in range(14):
        cv.put(r.randrange(16), r.randrange(24), r.choice(["#5a646a", "#3c4448", "#2e6a50"]))
    cv.rect(0, 22, 16, 2, "#2e4a3a")  # damp at the foot
    return cv


def face_pipes(seed):
    cv = Canvas(16, 24, "#2a2620")
    for x0, col in ((1, "#b07a30"), (6, "#8a8f96"), (11, "#b07a30")):
        cv.rect(x0, 0, 4, 24, col)
        cv.rect(x0, 0, 1, 24, "#f0d080" if col == "#b07a30" else "#c8ccd2")
        cv.rect(x0 + 3, 0, 1, 24, "#5a3a14")
        for y in (5, 17):
            cv.rect(x0 - 1, y, 6, 2, "#40382c")
    cv.rect(0, 11, 16, 2, "#40382c")
    return cv


def face_gate(stripe, seed):
    cv = Canvas(16, 24, "#3a3a40")
    cv.rect(0, 0, 16, 2, "#20202a")
    cv.rect(0, 22, 16, 2, "#20202a")
    for x in range(1, 16, 3):
        cv.rect(x, 2, 2, 20, "#5a5a66")
        cv.rect(x, 2, 1, 20, "#80808c")
    cv.rect(0, 10, 16, 4, stripe)
    cv.disc(8, 12, 3.2, stripe)
    cv.disc(8, 12, 1.5, "#20202a")
    return cv


def face_exit(seed):
    cv = Canvas(16, 24, "#2a3a30")
    cv.rect(2, 3, 12, 21, "#183020")
    cv.rect(3, 4, 10, 19, "#40e080")
    cv.rect(4, 5, 8, 17, "#1a6a3a")
    for y in range(6, 22, 3):
        cv.rect(5, y, 6, 1, "#60ffa0")
    cv.rect(0, 0, 16, 2, "#5a7a60")
    return cv


# ---------------------------------------------------------------- creatures

def ticker(frame):
    """A clockwork beetle the size of a dog: fast, bites."""
    cv = Canvas(22, 16)
    legs = [(3, 9), (7, 10), (14, 10), (18, 9)]
    for i, (x, y) in enumerate(legs):
        dx = (1 if (i + frame) % 2 else -1) if frame < 2 else 0
        cv.line(x, y, x + dx - 2 + (i > 1) * 4, 15, "#7a7f86")
    cv.disc(11, 8, 7, "#b8862c")
    cv.rect(4, 8, 15, 4, "#8a5c1c")
    cv.disc(11, 6, 4, "#e0b050")
    cv.line(11, 2, 11, 12, "#6a4410")
    cv.put(8, 9, "#ff3020")
    cv.put(14, 9, "#ff3020")
    cv.put(8, 8, "#ffb0a0")
    cv.put(14, 8, "#ffb0a0")
    cv.disc(11, 2, 1.5, "#d0d4da")  # the winding key
    cv.rect(9, 1, 5, 1, "#d0d4da")
    if frame == 2:  # hurt: white flash
        cv.px = [[("#ffffff" if c else None) for c in r] for r in cv.px]
    cv.outline("#1a1008")
    return cv


def ticker_dead():
    cv = Canvas(22, 16)
    cv.rect(3, 12, 16, 3, "#8a5c1c")
    cv.disc(9, 12, 3, "#b8862c")
    cv.line(14, 14, 20, 11, "#7a7f86")
    cv.line(4, 14, 1, 11, "#7a7f86")
    cv.disc(17, 13, 1.4, "#d0d4da")
    cv.outline("#1a1008")
    return cv


def stomper(frame):
    """A walking boiler on piston legs: slow, hits hard, takes a lot."""
    cv = Canvas(28, 40)
    lift = [(0, 0), (2, 0), (0, 0)][frame % 3] if frame < 3 else (0, 0)
    # legs
    cv.rect(7, 28 - lift[0], 4, 12 + lift[0], "#5a5e66")
    cv.rect(17, 28 - lift[1] - (frame == 1) * 2, 4, 12, "#5a5e66")
    cv.rect(6, 37 - lift[0], 6, 3, "#3a3c42")
    cv.rect(16, 37 - (frame == 1) * 2, 6, 3, "#3a3c42")
    # boiler body
    cv.rect(4, 8, 20, 22, "#8a3a24")
    cv.rect(4, 8, 3, 22, "#b05030")
    cv.rect(21, 8, 3, 22, "#5a2418")
    for y in (12, 20, 27):
        cv.rect(4, y, 20, 1, "#c8902c")
    cv.disc(14, 17, 4, "#2a1810")  # furnace door
    cv.disc(14, 17, 3, "#ff8020" if frame != 3 else "#ffe0a0")
    cv.disc(14, 17, 1.5, "#ffd040")
    # head and chimney
    cv.rect(9, 3, 10, 6, "#6a6e76")
    cv.rect(11, 5, 2, 2, "#ff3020")
    cv.rect(15, 5, 2, 2, "#ff3020")
    cv.rect(18, 0, 3, 4, "#3a3c42")
    # arms: hammers
    up = frame == 3
    cv.rect(0, 10 if not up else 2, 4, 12, "#6a6e76")
    cv.rect(24, 10 if not up else 2, 4, 12, "#6a6e76")
    cv.rect(0, 20 if not up else 0, 5, 5, "#3a3c42")
    cv.rect(23, 20 if not up else 0, 5, 5, "#3a3c42")
    if frame == 4:  # hurt
        cv.px = [[("#ffffff" if c else None) for c in r] for r in cv.px]
    cv.outline("#140c08")
    return cv


def stomper_dead():
    cv = Canvas(28, 40)
    cv.rect(2, 30, 24, 9, "#8a3a24")
    cv.rect(2, 30, 24, 2, "#b05030")
    cv.disc(12, 34, 3, "#2a1810")
    cv.rect(18, 27, 3, 4, "#3a3c42")
    cv.rect(0, 37, 6, 3, "#5a5e66")
    cv.rect(22, 37, 6, 3, "#5a5e66")
    cv.outline("#140c08")
    return cv


def gazer(frame):
    """A floating lens on a little rotor: keeps its distance and shoots bolts."""
    cv = Canvas(20, 22)
    blade = frame % 2
    cv.rect(10, 0, 1, 4, "#40444a")
    if blade:
        cv.rect(3, 1, 15, 1, "#a8aeb6")
    else:
        cv.rect(7, 1, 7, 1, "#a8aeb6")
    cv.disc(10, 12, 8, "#4a6a70")
    cv.disc(10, 12, 6.5, "#c8ccd2")
    eye = "#ff60d0" if frame == 2 else "#30d0ff"
    cv.disc(10, 12, 4.5, eye)
    cv.disc(10, 12, 2, "#102030")
    cv.put(8, 10, "#ffffff")
    cv.rect(6, 20, 9, 2, "#40444a")
    if frame == 3:
        cv.px = [[("#ffffff" if c else None) for c in r] for r in cv.px]
    cv.outline("#0a1418")
    return cv


def gazer_dead():
    cv = Canvas(20, 22)
    cv.disc(10, 18, 5, "#4a6a70")
    cv.disc(10, 18, 3.5, "#80888e")
    cv.rect(3, 20, 15, 1, "#a8aeb6")
    cv.put(12, 16, "#102030")
    cv.outline("#0a1418")
    return cv


def pickup(kind):
    cv = Canvas(12, 12)
    if kind == "tonic":
        cv.rect(4, 1, 4, 2, "#c8ccd2")
        cv.rect(5, 3, 2, 2, "#80a8b0")
        cv.disc(6, 8, 4, "#d02040")
        cv.disc(5, 7, 1.2, "#ff90a0")
    elif kind == "rivets":
        cv.rect(1, 5, 10, 6, "#6a4a20")
        cv.rect(1, 5, 10, 1, "#a07a30")
        for x in (3, 6, 9):
            cv.rect(x - 1, 2, 2, 3, "#d0d4da")
    elif kind == "shells":
        for x in (2, 6, 10):
            cv.rect(x - 1, 2, 2, 7, "#c03020")
            cv.rect(x - 1, 9, 2, 2, "#e0b040")
    elif kind == "scatter":
        cv = Canvas(20, 10)
        cv.rect(1, 3, 15, 3, "#6a6e76")
        cv.rect(1, 3, 15, 1, "#a8aeb6")
        cv.rect(13, 2, 6, 5, "#b8862c")
        cv.rect(4, 6, 4, 3, "#5a3a14")
    elif kind in ("cog-red", "cog-blue"):
        col = "#ff4030" if kind == "cog-red" else "#40a0ff"
        cv.disc(6, 6, 5, col)
        for a in range(8):
            x = 6 + math.cos(a * math.pi / 4) * 5.5
            y = 6 + math.sin(a * math.pi / 4) * 5.5
            cv.put(int(x), int(y), col)
        cv.disc(6, 6, 2, "#202024")
    cv.outline("#101014")
    return cv


def lamp():
    """A caged bulb on a bracket, hung from the ceiling."""
    m = Mesh()
    cv = Canvas(8, 10)
    cv.rect(3, 0, 2, 3, "#3a3c42")
    cv.rect(1, 3, 6, 1, "#5a5e66")
    cv.disc(4, 6.5, 3, "#ffe8a0")
    cv.disc(4, 6.5, 1.6, "#ffffff")
    for x in (1, 4, 6):
        cv.rect(x, 4, 1, 6, "#5a5e66")
    b = billboard(cv, 0.08)
    # Two crossed cards, so it reads from every side without turning.
    m.pos, m.nrm, m.col, m.idx = b.pos, b.nrm, b.col, b.idx
    base = len(m.pos)
    for p, c in zip(list(b.pos), list(b.col)):
        m.pos.append((p[2], p[1], p[0]))
        m.nrm.append((1, 0, 0))
        m.col.append(c)
    m.idx += [i + base for i in b.idx]
    return m


def bolt():
    cv = Canvas(6, 6)
    cv.disc(3, 3, 3, "#ff60d0")
    cv.disc(3, 3, 1.5, "#ffffff")
    return billboard(cv, 0.06, -0.18)


def spark():
    cv = Canvas(5, 5)
    cv.rect(2, 0, 1, 5, "#ffe080")
    cv.rect(0, 2, 5, 1, "#ffe080")
    cv.put(2, 2, "#ffffff")
    return billboard(cv, 0.05, -0.125)


def plate(size, cell, top, kind):
    """A floor (kind "floor", facing up at y 0) or ceiling (facing down at y 3)."""
    m = Mesh()
    r = random.Random(3 if kind == "floor" else 4)
    y = 0.0 if kind == "floor" else 3.0
    n = (0, 1, 0) if kind == "floor" else (0, -1, 0)
    seam = 0.12
    for i in range(size):
        for j in range(size):
            x0, z0 = i * cell, j * cell
            if kind == "floor":
                base = r.choice(["#3a3630", "#3e3a32", "#36322c"])
                if r.random() < 0.08:
                    base = "#4a3424"
                grid = "#24221e"
            else:
                base = r.choice(["#3a3e42", "#363a3e"])
                grid = "#202224"
            m.quad((x0, y, z0), (x0 + cell, y, z0), (x0 + cell, y, z0 + seam), (x0, y, z0 + seam), n, grid)
            m.quad((x0, y, z0 + seam), (x0 + seam, y, z0 + seam), (x0 + seam, y, z0 + cell), (x0, y, z0 + cell), n, grid)
            m.quad((x0 + seam, y, z0 + seam), (x0 + cell, y, z0 + seam), (x0 + cell, y, z0 + cell),
                   (x0 + seam, y, z0 + cell), n, base)
            if kind == "floor" and r.random() < 0.3:  # a rivet or a drain
                cx, cz = x0 + cell * r.uniform(0.3, 0.7), z0 + cell * r.uniform(0.3, 0.7)
                d = 0.08
                m.quad((cx - d, y + 0.002, cz - d), (cx + d, y + 0.002, cz - d), (cx + d, y + 0.002, cz + d),
                       (cx - d, y + 0.002, cz + d), n, "#5a5244")
            if kind == "ceiling" and i % 3 == 0:  # beams
                m.quad((x0, y - 0.002, z0), (x0 + 0.3, y - 0.002, z0), (x0 + 0.3, y - 0.002, z0 + cell),
                       (x0, y - 0.002, z0 + cell), n, "#3a2e22")
    return m


def glow(color):
    """A soft pool of light on the floor: rings, brighter in the middle (drawn with blend add)."""
    m = Mesh()
    c = rgb(color)
    for k, rad in enumerate((2.4, 1.7, 1.0)):
        f = 0.18 + 0.14 * k
        col = "#%02x%02x%02x" % tuple(int(v * f) for v in c)
        steps = 16
        for s in range(steps):
            a0 = 2 * math.pi * s / steps
            a1 = 2 * math.pi * (s + 1) / steps
            y = 0.01 + 0.002 * k
            p0 = (0, y, 0)
            p1 = (rad * math.cos(a0), y, rad * math.sin(a0))
            p2 = (rad * math.cos(a1), y, rad * math.sin(a1))
            m.quad(p0, p1, p2, p0, (0, 1, 0), col)
    return m


def write_meshes():
    a = GAME / "assets"
    a.mkdir(parents=True, exist_ok=True)
    tris = {}

    def put(name, mesh):
        tris[name] = mesh.write(a / f"{name}.glb")

    put("wall-brass", wall_box(face_brass(1)))
    put("wall-rust", wall_box(face_rust(2)))
    put("wall-stone", wall_box(face_stone(3)))
    put("wall-pipes", wall_box(face_pipes(4)))
    put("gate-red", wall_box(face_gate("#d03020", 5)))
    put("gate-blue", wall_box(face_gate("#2070e0", 6)))
    put("exit", wall_box(face_exit(7)))
    px = 1 / 16
    for f in range(2):
        put(f"ticker-{f}", billboard(ticker(f), px))
    put("ticker-hurt", billboard(ticker(2), px))
    put("ticker-dead", billboard(ticker_dead(), px))
    for f in range(3):
        put(f"stomper-{f}", billboard(stomper(f), px))
    put("stomper-swing", billboard(stomper(3), px))
    put("stomper-hurt", billboard(stomper(4), px))
    put("stomper-dead", billboard(stomper_dead(), px))
    for f in range(2):
        put(f"gazer-{f}", billboard(gazer(f), px))
    put("gazer-fire", billboard(gazer(2), px))
    put("gazer-hurt", billboard(gazer(3), px))
    put("gazer-dead", billboard(gazer_dead(), px))
    for k in ("tonic", "rivets", "shells", "scatter", "cog-red", "cog-blue"):
        put(k, billboard(pickup(k), px))
    put("lamp", lamp())
    put("bolt", bolt())
    put("spark", spark())
    put("floor", plate(36, 2, 0, "floor"))
    put("ceiling", plate(36, 2, 3, "ceiling"))
    put("glow", glow("#ffd890"))
    return tris


# ---------------------------------------------------------------- HUD atlas

def rivet_gun(fire):
    cv = Canvas(48, 40)
    cv.rect(18, 20, 14, 20, "#5a3a14")  # grip
    cv.rect(19, 20, 3, 20, "#7a5424")
    cv.rect(14, 8, 22, 14, "#8a8f96")  # body
    cv.rect(14, 8, 22, 3, "#c8ccd2")
    cv.rect(20, 0, 8, 10, "#6a6e76")  # barrel
    cv.rect(21, 0, 2, 10, "#a8aeb6")
    cv.disc(24, 16, 3, "#b8862c")
    if fire:
        cv.disc(24, 0, 7, "#ffd040")
        cv.disc(24, 0, 4, "#ffffff")
    cv.outline("#101014")
    return cv


def scatter_gun(fire):
    cv = Canvas(64, 44)
    cv.rect(20, 10, 24, 34, "#5a3a14")
    cv.rect(22, 10, 3, 34, "#7a5424")
    cv.rect(16, 0, 32, 14, "#6a6e76")
    cv.rect(18, 0, 12, 14, "#8a8f96")
    cv.rect(34, 0, 12, 14, "#8a8f96")
    cv.disc(24, 2, 3, "#202024")
    cv.disc(40, 2, 3, "#202024")
    cv.rect(16, 12, 32, 3, "#b8862c")
    if fire:
        for x in (24, 40):
            cv.disc(x, 0, 8, "#ffb030")
            cv.disc(x, 0, 4, "#ffffff")
    cv.outline("#101014")
    return cv


def icon_heart():
    cv = Canvas(9, 8)
    cv.disc(2.5, 2.5, 2.5, "#e03040")
    cv.disc(6.5, 2.5, 2.5, "#e03040")
    for y in range(4, 8):
        cv.rect(y - 3, y, 9 - 2 * (y - 3), 1, "#e03040")
    cv.put(2, 1, "#ffa0a8")
    return cv


def write_hud():
    sprites = {
        "rivet": rivet_gun(False), "rivet-fire": rivet_gun(True),
        "scatter": scatter_gun(False), "scatter-fire": scatter_gun(True),
        "heart": icon_heart(), "cog-red": pickup("cog-red"), "cog-blue": pickup("cog-blue"),
        "rivets": pickup("rivets"), "shells": pickup("shells"),
    }
    w = sum(c.w + 1 for c in sprites.values())
    h = max(c.h for c in sprites.values())
    sheet = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    regions, x = {}, 0
    for name, cv in sprites.items():
        sheet.paste(cv.png(), (x, 0))
        regions[name] = [x, 0, cv.w, cv.h]
        x += cv.w + 1
    sheet.save(GAME / "assets" / "hud.png")
    # The walls seen from above, for the scene editor's tilemap view.
    tiles = {"brass": "#b8862c", "rust": "#8a3a24", "stone": "#5a646a", "pipes": "#8a8f96",
             "gate-red": "#d03020", "gate-blue": "#2070e0", "exit": "#40e080"}
    mp = Image.new("RGBA", (16 * len(tiles), 16), (0, 0, 0, 0))
    mregions = {}
    for i, (name, col) in enumerate(tiles.items()):
        cv = Canvas(16, 16, col)
        cv.rect(0, 0, 16, 1, "#000000")
        cv.rect(0, 0, 1, 16, "#000000")
        mp.paste(cv.png(), (16 * i, 0))
        mregions[name] = [16 * i, 0, 16, 16]
    mp.save(GAME / "assets" / "map.png")
    (GAME / "assets" / "map.atlas.json").write_text(json.dumps({"regions": mregions}, indent=1) + "\n")
    (GAME / "assets" / "hud.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")
    # The window icon: a ticker's face.
    icon = ticker(0).png().resize((64, 48), Image.NEAREST)
    im = Image.new("RGBA", (64, 64), (16, 12, 8, 255))
    im.paste(icon, (0, 8), icon)
    im.save(GAME / "assets" / "icon.png")


# ---------------------------------------------------------------- sounds

def write_wav(name, samples):
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def tone(f0, f1, secs, vol=0.25, kind="sine", decay=1.0):
    n = int(secs * RATE)
    out, ph = [], 0.0
    for i in range(n):
        k = i / n
        ph += (f0 + (f1 - f0) * k) / RATE
        if kind == "square":
            v = 1 if ph % 1 < 0.5 else -1
        elif kind == "noise":
            v = random.uniform(-1, 1)
        elif kind == "saw":
            v = 2 * (ph % 1) - 1
        else:
            v = math.sin(2 * math.pi * ph)
        out.append(vol * v * (1 - k) ** decay)
    return out


def mix(*parts):
    n = max(len(p) for p in parts)
    return [sum(p[i] for p in parts if i < len(p)) for i in range(n)]


def lowpass(s, k):
    out, y = [], 0.0
    for v in s:
        y += k * (v - y)
        out.append(y)
    return out


def write_sounds():
    random.seed(11)
    write_wav("rivet", mix(tone(900, 200, 0.09, 0.3, "square", 2), lowpass(tone(0, 0, 0.12, 0.6, "noise", 3), 0.3)))
    write_wav("scatter", mix(lowpass(tone(0, 0, 0.35, 0.9, "noise", 2), 0.18), tone(160, 50, 0.3, 0.5, "sine", 2)))
    write_wav("click", tone(2400, 2000, 0.02, 0.15, "square"))
    write_wav("ticker-hurt", tone(1400, 600, 0.08, 0.2, "square"))
    write_wav("ticker-die", mix(tone(1200, 200, 0.25, 0.25, "square"), lowpass(tone(0, 0, 0.2, 0.3, "noise"), 0.5)))
    write_wav("ticker-bite", tone(700, 1100, 0.06, 0.2, "saw"))
    write_wav("stomper-hurt", tone(140, 90, 0.15, 0.4, "saw"))
    write_wav("stomper-die", mix(lowpass(tone(0, 0, 0.9, 0.8, "noise", 1.5), 0.08), tone(90, 30, 0.9, 0.4)))
    write_wav("stomp", mix(tone(70, 40, 0.2, 0.6), lowpass(tone(0, 0, 0.15, 0.4, "noise"), 0.1)))
    write_wav("gazer-fire", tone(500, 1600, 0.18, 0.2, "sine"))
    write_wav("gazer-hurt", tone(1800, 1200, 0.07, 0.15, "sine"))
    write_wav("gazer-die", mix(tone(1600, 100, 0.4, 0.3, "sine"), lowpass(tone(0, 0, 0.3, 0.3, "noise"), 0.4)))
    write_wav("hurt", mix(tone(200, 90, 0.2, 0.4, "saw", 2), lowpass(tone(0, 0, 0.15, 0.4, "noise"), 0.2)))
    write_wav("die", tone(300, 40, 1.2, 0.4, "saw", 0.5))
    write_wav("pickup", tone(880, 1320, 0.08, 0.2) + tone(1320, 1760, 0.06, 0.2))
    write_wav("key", tone(660, 660, 0.08, 0.25, "square") + tone(990, 990, 0.08, 0.25, "square")
              + tone(1320, 1320, 0.15, 0.25, "square"))
    write_wav("gate", mix(lowpass(tone(0, 0, 1.0, 0.5, "noise", 0.3), 0.05), tone(60, 90, 1.0, 0.3, "saw", 0.3)))
    write_wav("locked", tone(200, 180, 0.12, 0.3, "square") + tone(150, 140, 0.18, 0.3, "square"))
    write_wav("exit", tone(392, 392, 0.12, 0.25) + tone(523, 523, 0.12, 0.25) + tone(784, 784, 0.4, 0.25))
    write_wav("hit-wall", lowpass(tone(0, 0, 0.06, 0.3, "noise"), 0.6))
    # Music: a slow, low engine-room loop, 16 seconds: a pulsing bass, a hiss,
    # and a minor figure that comes and goes.
    n = 16 * RATE
    bass = [55, 55, 49, 52]
    lead = [220, 0, 262, 247, 0, 196, 220, 0]
    music = []
    hiss = lowpass([random.uniform(-1, 1) for _ in range(n)], 0.05)
    for i in range(n):
        t = i / RATE
        b = bass[int(t // 4) % 4]
        pulse = 0.5 + 0.5 * math.sin(2 * math.pi * 2 * t) ** 8
        f = lead[int(t // 2) % 8]
        env = math.sin(math.pi * ((t % 2) / 2)) ** 3
        v = 0.12 * pulse * math.sin(2 * math.pi * b * t) + 0.05 * math.sin(2 * math.pi * b * 2.01 * t)
        if f:
            v += 0.05 * env * (math.sin(2 * math.pi * f * t) + 0.4 * math.sin(2 * math.pi * f * 1.5 * t))
        v += 0.04 * hiss[i]
        music.append(v)
    write_wav("deep", music)


if __name__ == "__main__":
    tris = write_meshes()
    write_hud()
    write_sounds()
    print("triangles:", json.dumps(tris))
    print("wrote art and sounds under", GAME)
