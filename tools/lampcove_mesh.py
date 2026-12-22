"""Make Lampcove's meshes (lampcove/assets/*.obj, all sharing lampcove.mtl), its icon and
its sounds. Pillow and numpy; run from the repo root: python3 tools/lampcove_mesh.py

Everything is low poly and flat shaded: a Mesh collects faces by material, and the parts
below are boxes, prisms, tubes and a height map. y is up, one unit is about a door.
`--height x z ...` prints the island's height at points, to stand things on it.
"""
import math
import os
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "..", "lampcove", "assets")

COLOURS = {
    "wood": "8a5f3c", "wood-dark": "5f4029", "wood-light": "b98a5a",
    "sand": "dcc48e", "grass": "6f9a4e", "grass-high": "5b8748", "cliff": "8b8378", "cliff-dark": "6d665f",
    "plaster": "efe6d2", "plaster-blue": "a9c4cf", "plaster-pink": "e0b3a0", "stone": "9c968c",
    "roof-red": "b4523c", "roof-slate": "55647a", "roof-gold": "c9943f", "door": "4d6b73",
    "pine": "3f6e4c", "pine-high": "4f8557", "trunk": "6b4b34",
    "white": "f4efe4", "red": "c4483b", "metal": "4a4f58", "sail": "f2e8cf",
    "gull": "f7f5ee", "gull-tip": "565b66", "plain": "ffffff",
}

BEAM = 14                                        # steps the beam fades in
COLOURS.update({f"beam-{k:02}": "%02x" % round(255 * (1 - (k + 0.5) / BEAM) ** 1.6) * 3 for k in range(BEAM)})


class Mesh:
    def __init__(self):
        self.v, self.faces = [], []

    def face(self, mat, *pts):
        i = len(self.v) + 1
        self.v += [tuple(p) for p in pts]
        self.faces.append((mat, list(range(i, i + len(pts)))))

    def box(self, mat, cx, y0, cz, w, h, d):
        x0, x1, y1, z0, z1 = cx - w / 2, cx + w / 2, y0 + h, cz - d / 2, cz + d / 2
        self.face(mat, (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
        self.face(mat, (x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0))
        self.face(mat, (x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1))
        self.face(mat, (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))
        self.face(mat, (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0))
        self.face(mat, (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))

    def tube(self, mat, cx, cz, y0, r0, y1, r1, n=8, cap=True, turn=0.0):
        ring = lambda r, y: [(cx + r * math.cos(turn + 2 * math.pi * i / n), y,
                              cz - r * math.sin(turn + 2 * math.pi * i / n)) for i in range(n)]
        a, b = ring(r0, y0), ring(r1, y1)
        for i in range(n):
            j = (i + 1) % n
            if r1 < 1e-6:
                self.face(mat, a[i], a[j], (cx, y1, cz))
            elif r0 < 1e-6:
                self.face(mat, (cx, y0, cz), b[j], b[i])
            else:
                self.face(mat, a[i], a[j], b[j], b[i])
        if cap and r1 > 1e-6:
            self.face(mat, *b)
        if cap and r0 > 1e-6:
            self.face(mat, *reversed(a))

    def roof(self, mat, gable, y0, w, d, h, over=0.12):
        """A ridge along x over a w by d house, with its two gables."""
        x, z = w / 2, d / 2
        self.face(gable, (x, y0, z), (x, y0, -z), (x, y0 + h, 0))
        self.face(gable, (-x, y0, -z), (-x, y0, z), (-x, y0 + h, 0))
        X, k = x + over, over * h / z
        for s in (1, -1):
            low, top = (y0 - k, s * (z + over)), (y0 + h, 0)
            t = 0.07
            p = [(-X, low[0], low[1]), (X, low[0], low[1]), (X, top[0], 0), (-X, top[0], 0)]
            q = [(a, b + t, c) for a, b, c in p]
            if s < 0:
                p, q = p[::-1], q[::-1]
            self.face(mat, *q)
            self.face(mat, *p[::-1])
            for i in range(4):
                j = (i + 1) % 4
                self.face(mat, p[i], p[j], q[j], q[i])

    def save(self, name):
        lines = [f"# {name}: made by tools/lampcove_mesh.py", "mtllib lampcove.mtl"]
        lines += ["v %.3f %.3f %.3f" % v for v in self.v]
        last = None
        for mat, idx in sorted(self.faces, key=lambda f: f[0]):
            if mat != last:
                lines.append(f"usemtl {mat}")
                last = mat
            lines.append("f " + " ".join(map(str, idx)))
        with open(os.path.join(OUT, name + ".obj"), "w") as f:
            f.write("\n".join(lines) + "\n")


# ------------------------------------------------------------------ the island
def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def height(x, z):
    """A low village shelf that opens to a cove in front, and a headland at the back right."""
    r = math.hypot((x + 0.4) / 6.1, (z + 0.9) / 5.2)
    r += 0.05 * math.sin(3 * math.atan2(z, x) + 0.7) + 0.03 * math.sin(7 * math.atan2(z, x))
    h = -0.6 + 1.25 * smooth(1.05, 0.8, r)
    h -= 1.5 * smooth(2.5, 1.2, math.hypot((x - 1.2) / 1.1, z - 4.0))         # the cove
    h += 1.35 * smooth(2.9, 1.7, math.hypot(x - 3.3, z + 3.0))                # the headland
    h += 0.75 * smooth(2.6, 1.3, math.hypot(x + 3.7, (z + 3.0) / 0.9))        # the mill's hill
    return h


def island():
    m, n, step = Mesh(), 29, 0.5
    rng = np.random.default_rng(4)
    jitter = rng.uniform(-0.14, 0.14, (n, n, 2))

    def pt(i, j):
        x, z = (i - n // 2) * step, (j - n // 2) * step
        x, z = x + jitter[i, j, 0], z + jitter[i, j, 1]
        return (x, height(x, z), z)

    for i in range(n - 1):
        for j in range(n - 1):
            a, b, c, d = pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)
            for tri in ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d)):
                ys = [p[1] for p in tri]
                if max(ys) < -0.35:
                    continue
                rise, mid = max(ys) - min(ys), sum(ys) / 3
                mat = ("cliff-dark" if rise > 0.7 else "cliff") if rise > 0.42 and mid > 0.3 else \
                    "sand" if mid < 0.42 else "grass" if mid < 1.1 else "grass-high"
                m.face(mat, *tri)
    m.save("island")


# ------------------------------------------------------------------ what stands on it
def house(name, wall, roof, w, d, h, top):
    m = Mesh()
    m.box("stone", 0, -0.35, 0, w + 0.08, 0.43, d + 0.08)
    m.box(wall, 0, 0.08, 0, w, h - 0.08, d)
    m.roof(roof, wall, h, w, d, top)
    m.box("stone", w * 0.28, h + top * 0.35, -d * 0.18, 0.16, top * 0.95, 0.16)
    m.box("door", -w * 0.24, 0.08, d / 2, 0.26, 0.5, 0.05)
    m.save(name)


def things():
    m = Mesh()                                   # the tray it all stands in
    for x, z, w, d in ((0, 7.75, 16, 0.5), (0, -7.75, 16, 0.5), (7.75, 0, 0.5, 15), (-7.75, 0, 0.5, 15)):
        m.box("wood", x, -1.1, z, w, 1.25, d)
    m.box("wood-dark", 0, -1.3, 0, 16.6, 0.25, 16.6)
    m.save("tray")

    house("cottage", "plaster", "roof-red", 1.3, 1.0, 0.75, 0.55)
    house("tall-house", "plaster-blue", "roof-slate", 1.05, 1.0, 1.25, 0.6)
    house("boathouse", "plaster-pink", "roof-gold", 1.5, 1.05, 0.7, 0.45)

    m = Mesh()
    m.tube("trunk", 0, 0, -0.2, 0.07, 0.3, 0.06, 6)
    for i, (y, r) in enumerate(((0.22, 0.42), (0.55, 0.33), (0.85, 0.22))):
        m.tube("pine" if i < 2 else "pine-high", 0, 0, y, r, y + 0.55, 0, 7, turn=i * 0.4)
    m.save("pine")

    rng = np.random.default_rng(9)               # a rock: a dented ball
    m, rings = Mesh(), []
    for a, r in ((-0.6, 0.5), (0.1, 0.6), (0.75, 0.36)):
        rings.append([(0.55 * r * 1.6 * math.cos(-t) * rng.uniform(.8, 1.1), 0.4 * a, 0.5 * r * 1.6 * math.sin(-t) * rng.uniform(.8, 1.1))
                      for t in np.linspace(0, 2 * math.pi, 7)[:-1]])
    for lo, hi in zip(rings, rings[1:]):
        for i in range(6):
            j = (i + 1) % 6
            m.face("cliff", lo[i], lo[j], hi[i])
            m.face("stone", lo[j], hi[j], hi[i])
    for i in range(6):
        m.face("stone", rings[2][i], rings[2][(i + 1) % 6], (0.02, 0.42, 0.01))
    m.save("rock")

    m = Mesh()                                   # the lighthouse, its lamp room open
    m.tube("stone", 0, 0, -0.4, 0.78, 0.15, 0.7, 12)
    r = lambda y: 0.58 - 0.09 * y
    for i in range(5):
        m.tube("white" if i % 2 == 0 else "red", 0, 0, 0.15 + i * 0.5, r(i * 0.5), 0.65 + i * 0.5, r(0.5 + i * 0.5), 12, cap=False)
    m.tube("metal", 0, 0, 2.65, 0.52, 2.73, 0.52, 12)
    for i in range(6):
        t = math.pi * i / 3
        m.box("metal", 0.27 * math.cos(t), 2.73, 0.27 * math.sin(t), 0.04, 0.45, 0.04)
    m.tube("red", 0, 0, 3.18, 0.4, 3.5, 0, 12)
    m.box("door", 0, 0.15, 0.56, 0.3, 0.55, 0.1)
    m.save("lighthouse")

    m = Mesh()                                   # its beam: two cones, dimmer and dimmer
    ring = lambda x, s: [(s * x, 0.13 * x * math.cos(s * t), 0.13 * x * math.sin(s * t))
                         for t in np.linspace(0, 2 * math.pi, 17)[:-1]]
    for s in (1, -1):
        for k in range(BEAM):
            near, far = ring(0.2 + k * 8.5 / BEAM, s), ring(0.2 + (k + 1) * 8.5 / BEAM, s)
            for i in range(16):
                j = (i + 1) % 16
                m.face(f"beam-{k:02}", near[i], far[i], far[j], near[j])
    m.save("beam")

    m = Mesh()                                   # the mill, and its sails about z
    m.tube("stone", 0, 0, -0.35, 0.72, 0.2, 0.66, 8)
    m.tube("plaster", 0, 0, 0.2, 0.6, 1.7, 0.42, 8)
    m.tube("roof-slate", 0, 0, 1.7, 0.52, 2.25, 0, 8)
    m.box("wood-dark", 0, 1.68, 0.42, 0.12, 0.12, 0.5)
    m.box("door", 0, 0.2, 0.54, 0.3, 0.5, 0.1)
    m.save("mill")
    m = Mesh()
    m.box("wood-dark", 0, -0.09, 0, 0.18, 0.18, 0.12)
    for k in range(4):
        c, s = round(math.cos(k * math.pi / 2)), round(math.sin(k * math.pi / 2))
        for mat, x0, x1, y0, y1, z in (("wood-dark", -0.03, 0.03, 0, 1.3, 0.03), ("sail", 0.03, 0.34, 0.25, 1.25, 0.02)):
            q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            m.face(mat, *[(x * c - y * s, x * s + y * c, z) for x, y in q])
            m.face(mat, *[(x * c - y * s, x * s + y * c, z - 0.03) for x, y in q[::-1]])
    m.save("sails")

    m = Mesh()                                   # a boat, its bow to +x
    deck = [(-0.6, 0.3), (0.35, 0.3), (0.85, 0), (0.35, -0.3), (-0.6, -0.3)]
    keel = [(-0.5, 0.18), (0.3, 0.18), (0.62, 0), (0.3, -0.18), (-0.5, -0.18)]
    for i in range(5):
        j = (i + 1) % 5
        (ax, az), (bx, bz), (cx, cz), (dx, dz) = keel[i], keel[j], deck[j], deck[i]
        m.face("red", (ax, -0.18, az), (bx, -0.18, bz), (cx, 0.22, cz), (dx, 0.22, dz))
    m.face("wood-light", *[(x, 0.16, z) for x, z in deck])
    m.box("wood-dark", 0.05, 0.16, 0, 0.06, 1.55, 0.06)
    for s in (0.012, -0.012):
        tri = [(0.0, 0.4, s), (-0.62, 0.42, s), (0.0, 1.62, s)]
        jib = [(0.12, 0.4, s), (0.74, 0.34, s), (0.12, 1.4, s)]
        m.face("sail", *(tri if s < 0 else tri[::-1]))
        m.face("sail", *(jib if s > 0 else jib[::-1]))
    m.save("boat")

    m = Mesh()                                   # a jetty along z, its deck at y 0
    for i in range(9):
        m.box("wood-light" if i % 2 else "wood", 0, -0.08, -1.4 + i * 0.35, 0.8, 0.08, 0.31)
    for x in (-0.36, 0.36):
        for z in (-1.2, 0.0, 1.35):
            m.tube("wood-dark", x, z, -0.9, 0.06, 0.12, 0.06, 6)
    m.save("jetty")

    m = Mesh()                                   # a lamp post; the light sits at y 1.12
    m.tube("metal", 0, 0, -0.15, 0.1, 0.06, 0.08, 6)
    m.tube("metal", 0, 0, 0.06, 0.035, 0.98, 0.03, 6)
    m.tube("metal", 0, 0, 0.98, 0.11, 1.02, 0.11, 6)
    m.tube("metal", 0, 0, 1.24, 0.15, 1.36, 0, 6)
    m.save("lamp-post")

    m = Mesh()                                   # a gull, gliding to +x
    m.tube("gull", 0, 0, -0.03, 0, 0.03, 0.05, 5)
    m.face("gull", (-0.18, 0, 0), (0.0, 0.05, 0.04), (0.16, 0.01, 0), (0.0, 0.05, -0.04))
    m.face("gull", (0.16, 0.01, 0), (0, -0.03, 0.04), (-0.18, 0, 0), (0, -0.03, -0.04))
    for s in (1, -1):
        m.face("gull", (0.07, 0.03, 0), (0.05, 0.12, s * 0.2), (-0.05, 0.12, s * 0.2), (-0.05, 0.03, 0))
        m.face("gull-tip", (0.05, 0.12, s * 0.2), (-0.06, 0.08, s * 0.42), (-0.05, 0.12, s * 0.2))
    m.save("gull")

    m = Mesh()                                   # crates and a barrel, one little pile
    m.box("wood-light", 0, 0, 0, 0.3, 0.3, 0.3)
    m.box("wood", 0.32, 0, 0.05, 0.26, 0.24, 0.26)
    m.box("wood", 0.06, 0.3, 0, 0.2, 0.18, 0.2)
    m.tube("wood-dark", -0.3, 0.06, 0, 0.12, 0.32, 0.12, 8)
    m.save("crates")

    with open(os.path.join(OUT, "lampcove.mtl"), "w") as f:
        for name, c in COLOURS.items():
            rgb = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            f.write("newmtl %s\nKd %.4f %.4f %.4f\n" % (name, *rgb))


# ------------------------------------------------------------------ icon and sounds
def icon():
    im = Image.new("RGB", (64, 64), "#1b2440")
    d = ImageDraw.Draw(im)
    d.polygon([(34, 18), (64, 6), (64, 30)], fill="#7d7350")
    d.rectangle([0, 50, 63, 63], fill="#2c5c74")
    d.polygon([(8, 54), (18, 44), (50, 44), (58, 54)], fill="#5b8748")
    for i in range(5):
        d.polygon([(25 - i * .6, 22 + i * 5), (39 + i * .6, 22 + i * 5), (40 + i * .6, 27 + i * 5), (24 - i * .6, 27 + i * 5)],
                  fill="#f4efe4" if i % 2 == 0 else "#c4483b")
    d.rectangle([27, 14, 37, 21], fill="#ffd98a")
    d.polygon([(24, 14), (40, 14), (32, 6)], fill="#c4483b")
    im.save(os.path.join(OUT, "icon.png"))


def sound(name, secs, fn, rate=22050):
    t = np.arange(int(secs * rate)) / rate
    x = np.clip(fn(t), -1, 1)
    x[-200:] *= np.linspace(1, 0, 200)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes((x * 32000).astype("<i2").tobytes())


def sounds():
    tone = lambda t, f, k: np.sin(2 * np.pi * f * t) * np.exp(-t * k)
    sound("lit", 0.7, lambda t: 0.3 * tone(t, 660, 7) + 0.18 * tone(t, 990, 9) + 0.08 * tone(t, 1980, 14))
    sound("out", 0.3, lambda t: 0.3 * tone(t, 330, 14))
    sound("horn", 2.2, lambda t: 0.22 * np.minimum(1, t * 8) * np.minimum(1, (2.2 - t) * 2)
          * (np.sin(2 * np.pi * 110 * t) + 0.5 * np.sin(2 * np.pi * 220.7 * t) + 0.3 * np.sin(2 * np.pi * 331 * t)))
    n, rate = 8 * 22050, 22050                   # waves: soft noise that swells, and loops
    f = np.fft.rfftfreq(n, 1 / rate)
    spec = np.exp(2j * np.pi * np.random.default_rng(1).random(len(f))) / (1 + (f / 260) ** 1.6)
    x = np.fft.irfft(spec, n)
    x = 0.3 * x / np.abs(x).max() * (0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / n * 2))
    with wave.open(os.path.join(OUT, "sea.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes((x * 32000).astype("<i2").tobytes())


if __name__ == "__main__":
    if "--height" in sys.argv:
        n = list(map(float, sys.argv[sys.argv.index("--height") + 1:]))
        for x, z in zip(n[::2], n[1::2]):
            print(f"[{x}, {height(x, z):.2f}, {z}]")
    else:
        os.makedirs(OUT, exist_ok=True)
        island(), things(), icon(), sounds()
