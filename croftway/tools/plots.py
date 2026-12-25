#!/usr/bin/env python3
"""Writes the models of Croftway's plots (assets/plots/<id>/models/*.yaml) in the Model
tool's format: solids of flat faces, each face a loop of points seen counter-clockwise
from outside. A material's `texture` names one of the street's own patterns
(PATTERNS in src/20-ground.ys). Running this again writes the files over.

    python3 croftway/tools/plots.py
"""
import math
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PLOTS = os.path.join(HERE, '..', 'assets', 'plots')
SHARED = os.path.join(HERE, '..', '..', 'stallrow', 'models')
TAU = 2 * math.pi


# --- Shapes, as in stallrow/tools/decor.py.

def box(lo, hi, mat):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    pts = [[x0, y0, z1], [x1, y0, z1], [x1, y0, z0], [x0, y0, z0], [x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]]
    loops = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return {'points': pts, 'faces': [(l, mat) for l in loops]}


def ring(cx, cz, y, r, n, turn=0.0):
    return [[cx + r * math.cos(turn + TAU * i / n), y, cz + r * math.sin(turn + TAU * i / n)] for i in range(n)]


def round_part(cx, cz, y0, y1, r0, r1, n, mat, turn=0.0):
    """A piece of a turned shape between two heights; r1 = 0 ends it in a point."""
    low = ring(cx, cz, y0, r0, n, turn)
    faces = [(list(range(n)), mat)]
    if r1 <= 0:
        pts = low + [[cx, y1, cz]]
        faces += [([i, n, (i + 1) % n], mat) for i in range(n)]
    else:
        pts = low + ring(cx, cz, y1, r1, n, turn)
        faces.append((list(range(2 * n - 1, n - 1, -1)), mat))
        faces += [([i, n + i, n + (i + 1) % n, (i + 1) % n], mat) for i in range(n)]
    return {'points': pts, 'faces': faces}


def turned(cx, cz, n, mat, profile, turn=0.0):
    """Stacked round parts from a profile of (height, radius[, material]) steps."""
    return [round_part(cx, cz, a[0], b[0], a[1], b[1], n, b[2] if len(b) > 2 else mat, turn) for a, b in zip(profile, profile[1:])]


def plate(outline, place, thick, mat, side=None):
    """A flat outline (counter-clockwise (u, v) pairs) given thickness."""
    n = len(outline)
    pts = [place(u, v, thick / 2) for u, v in outline] + [place(u, v, -thick / 2) for u, v in outline]
    faces = [(list(range(n)), mat), (list(range(2 * n - 1, n - 1, -1)), mat)]
    faces += [([n + i, n + (i + 1) % n, (i + 1) % n, i], side or mat) for i in range(n)]
    return {'points': pts, 'faces': faces}


def upright(x=0.0, y=0.0, z=0.0, lean=0.0, turn=0.0):
    """A place for plate: u across, v up, leaning back by `lean` and turned about y."""
    def at(u, v, w):
        py, pz = v * math.cos(lean) - w * math.sin(lean), v * math.sin(lean) + w * math.cos(lean)
        c, s = math.cos(turn), math.sin(turn)
        return [x + u * c + pz * s, y + py, z + pz * c - u * s]
    return at


def side(r, y, k, n=4, off=0.0):
    """The place on side k of n of something r from its middle to its side."""
    t = TAU * k / n + off
    return upright(r * math.sin(t), y, r * math.cos(t), 0, t)


def rect(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def disc(r, n=20, u=0.0, v=0.0):
    return [(u + r * math.cos(TAU * i / n), v + r * math.sin(TAU * i / n)) for i in range(n)]


def arch(w, h, n=8):
    """A door's outline, w wide and h tall, round at the top."""
    r = w / 2
    return [(-r, 0), (r, 0)] + [(r * math.cos(math.pi * i / n), h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def gear(teeth, r, depth, place, thick, mat):
    """A gear as a disc and its teeth: one outline with every tooth in it takes the engine
    a third of a second to cut into triangles."""
    out = [plate(disc(r - depth, 2 * teeth), place, thick, mat)]
    for i in range(teeth):
        a, w = TAU * i / teeth, TAU / teeth
        at = lambda rr, t: (rr * math.cos(a + t * w), rr * math.sin(a + t * w))
        out.append(plate([at(r - depth * 1.3, -0.28), at(r, -0.17), at(r, 0.17), at(r - depth * 1.3, 0.28)], place, thick * 0.92, mat))
    return out


def gable(x0, x1, z0, z1, y, h, mat, end, over=0.4, thick=0.22):
    """A roof over a house: two slopes along x and the walls' two gables."""
    zm, half = (z0 + z1) / 2, (z1 - z0) / 2
    sl = h / half
    wall = plate([(-half, 0), (half, 0), (0, h)], lambda u, v, w: [(x0 + x1) / 2 + w, y + v, zm - u], x1 - x0, end)
    lo = half + over
    prof = [(-lo, -over * sl), (0, h), (lo, -over * sl), (lo, -over * sl + thick), (0, h + thick * 1.2), (-lo, -over * sl + thick)]
    roof = plate(prof, lambda u, v, w: [(x0 + x1) / 2 + w, y + v, zm - u], x1 - x0 + 2 * over, mat)
    return [wall, roof]


def folder_of(plot):
    return os.path.join(PLOTS, '..', 'street') if plot == 'street' else os.path.join(PLOTS, plot, 'models')


def write(plot, name, materials, solids):
    folder = folder_of(plot)
    os.makedirs(folder, exist_ok=True)
    out = ['name: %s' % name, 'materials:']
    for m, c in sorted(materials.items()):
        color, pattern = c if isinstance(c, tuple) else (c, None)
        out.append("  %s: {color: '%s'%s}" % (m, color, ', texture: %s' % pattern if pattern else ''))
    out.append('solids:')
    r = lambda v: ('%.3f' % v).rstrip('0').rstrip('.') if abs(v) > 5e-4 else '0'
    for s in solids:
        out.append('- faces:')
        out += ['  - {loop: [%s], material: %s}' % (', '.join(map(str, l)), m) for l, m in s['faces']]
        out.append('  points:')
        out += ['  - [%s]' % ', '.join(r(v) for v in p) for p in s['points']]
    text = '\n'.join(out) + '\n'
    open(os.path.join(folder, name + '.yaml'), 'w').write(text)
    print('%-12s %-14s %3d solids %4d faces %5.1f KB' % (plot, name, len(solids), sum(len(s['faces']) for s in solids), len(text) / 1024))


def borrow(plot, *names):
    """Models of Stallrow's booths, as they are."""
    folder = folder_of(plot)
    os.makedirs(folder, exist_ok=True)
    for n in names:
        shutil.copy(os.path.join(SHARED, n + '.yaml'), folder)


# --- Things more than one plot has.

def tree(plot):
    parts = turned(0, 0, 7, 'bark', [(0, 0.32), (0.4, 0.2), (2.2, 0.15)])
    for x, z, y, r in ((0, 0, 1.9, 1.5), (0.8, 0.4, 2.6, 1.05), (-0.7, 0.3, 2.9, 1.1), (0.1, -0.5, 3.5, 1.1)):
        parts += turned(x, z, 9, 'leaf', [(y, r * 0.45), (y + r * 0.4, r), (y + r * 0.95, r * 0.85), (y + r * 1.45, r * 0.25)], x + z)
    write(plot, 'tree', {'bark': ('#7a5a3e', 'boards'), 'leaf': ('#98b878', 'leaf')}, parts)


def lamp(plot, post='#3a3440'):
    parts = turned(0, 0, 8, 'iron', [(0, 0.2), (0.16, 0.16), (0.24, 0.06), (2.3, 0.045), (2.36, 0.14)])
    parts += turned(0, 0, 6, 'light', [(2.36, 0.12), (2.7, 0.17)]) + turned(0, 0, 6, 'iron', [(2.7, 0.22), (2.86, 0.06), (2.95, 0)])
    write(plot, 'street-lamp', {'iron': post, 'light': ('#ffd98a', 'glow')}, parts)


# --- The Clockhouse: a clock tower, a workshop and gears.

def clockhouse():
    p = 'clockhouse'
    m = {'stone': ('#b9ae9c', 'stone'), 'timber': ('#6b4a34', 'boards'), 'plaster': ('#f0dfc0', 'plaster'), 'roof': ('#c0584a', 'tiles'),
         'face': '#fbf3e2', 'ink': '#33283a', 'brass': '#d9a441', 'window': ('#ffd98a', 'glow'), 'door': ('#4f7f86', 'boards')}
    t = [box([-2.5, 0, -2.5], [2.5, 0.5, 2.5], 'stone'), box([-2.2, 0.5, -2.2], [2.2, 4.0, 2.2], 'stone'),
         box([-2.4, 4.0, -2.4], [2.4, 4.3, 2.4], 'timber'), box([-1.95, 4.3, -1.95], [1.95, 9.2, 1.95], 'plaster'),
         box([-2.35, 9.2, -2.35], [2.35, 9.5, 2.35], 'timber')]
    for x in (-1.95, 1.95):
        for z in (-1.95, 1.95):
            t.append(box([x - 0.14, 4.3, z - 0.14], [x + 0.14, 9.2, z + 0.14], 'timber'))
    for k in range(4):
        s = side(1.95, 7.35, k)
        t += [plate(disc(1.42, 24), side(1.98, 7.35, k), 0.12, 'brass'), plate(disc(1.26, 24), side(2.02, 7.35, k), 0.12, 'face')]
        for i in range(12):
            a = TAU * i / 12
            c, n, l = math.cos(a), math.sin(a), 0.2 if i % 3 == 0 else 0.11
            q = [(r * c - w * n, r * n + w * c) for r, w in ((1.16 - l, -0.035), (1.16, -0.035), (1.16, 0.035), (1.16 - l, 0.035))]
            t.append(plate(q, side(2.09, 7.35, k), 0.03, 'ink'))
        for a, l, w in ((math.radians(150), 0.62, 0.07), (math.radians(62), 0.98, 0.045)):
            c, n = math.cos(a), math.sin(a)
            q = [(r * c - u * n, r * n + u * c) for r, u in ((-0.15, -w), (l, -w * 0.4), (l, w * 0.4), (-0.15, w))]
            t.append(plate(q, side(2.11, 7.35, k), 0.03, 'ink'))
        t += [plate(rect(-1.95, 1.95, 0, 0.18), side(1.97, 5.55, k), 0.12, 'timber'),
              plate(rect(-0.4, 0.4, 0, 0.75), side(1.97, 4.6, k), 0.08, 'window')]
        if k:
            t.append(plate(arch(0.8, 1.5), side(2.2, 1.6, k), 0.1, 'window'))
    t += [plate(arch(1.7, 2.6), side(2.21, 0.5, 0), 0.14, 'door'), plate(arch(2.1, 2.85), side(2.19, 0.5, 0), 0.1, 'timber'),
          box([-0.9, 0, 2.5], [0.9, 0.25, 3.0], 'stone')]
    q = math.pi / 4
    t += turned(0, 0, 4, 'roof', [(9.5, 3.7), (10.3, 2.5), (13.6, 0.35)], q) + turned(0, 0, 6, 'brass', [(13.6, 0.4), (13.75, 0.2), (14.1, 0.3), (14.4, 0.06), (15.4, 0.02)])
    write(p, 'clock-tower', m, t)

    h = [box([-3.6, 0, -2.4], [3.6, 0.7, 2.4], 'stone'), box([-3.4, 0.7, -2.2], [3.4, 3.2, 2.2], 'plaster')] + gable(-3.4, 3.4, -2.2, 2.2, 3.2, 2.2, 'roof', 'plaster', 0.5)
    for x in (-3.4, -1.15, 1.15, 3.4):
        for z in (-2.22, 2.22):
            h.append(box([x - 0.11, 0.7, z - 0.07], [x + 0.11, 3.2, z + 0.07], 'timber'))
    for z in (-2.22, 2.22):
        h += [box([-3.5, 3.05, z - 0.09], [3.5, 3.25, z + 0.09], 'timber'), box([-3.5, 1.85, z - 0.05], [3.5, 1.97, z + 0.05], 'timber')]
    for x in (-2.3, 2.3):
        h += [plate(rect(-0.62, 0.62, 0, 0.95), upright(x, 2.02, 2.24), 0.08, 'window'), box([x - 0.02, 2.02, 2.26], [x + 0.02, 2.97, 2.31], 'timber'),
              box([x - 0.75, 1.72, 2.2], [x + 0.75, 1.86, 2.55], 'timber')]
    h += [plate(rect(-0.75, 0.75, 0, 2.35), upright(0, 0.05, 2.42), 0.1, 'door'), box([1.9, 3.6, -1.2], [2.7, 6.5, -0.4], 'chimney'), box([1.8, 6.5, -1.3], [2.8, 6.7, -0.3], 'stone')]
    h += gear(10, 0.62, 0.14, upright(3.42, 3.9, 0, 0, math.pi / 2), 0.14, 'brass')
    write(p, 'workshop', dict(m, chimney=('#b5705a', 'brick')), h)

    a = []
    for x in (-2.1, 2.1):
        a += [box([x - 0.5, 0, -0.5], [x + 0.5, 0.4, 0.5], 'stone'), box([x - 0.38, 0.4, -0.38], [x + 0.38, 3.3, 0.38], 'stone'), box([x - 0.5, 3.3, -0.5], [x + 0.5, 3.55, 0.5], 'stone')]
    a += [box([-2.9, 3.55, -0.24], [2.9, 3.9, 0.24], 'timber')]
    for x, y, r, n, w in ((-0.55, 4.85, 1.05, 14, 0.2), (0.95, 4.55, 0.68, 10, 0.24), (1.95, 4.4, 0.48, 8, 0.2)):
        a += gear(n, r, 0.17, upright(x, y, 0), w, 'brass') + [plate(disc(r * 0.28, 10), upright(x, y, 0), w + 0.14, 'ink')]
    write(p, 'gear-gate', m, a)

    b = [box([-1.4, 0.85, -0.45], [1.4, 0.98, 0.45], 'timber')] + [box([x - 0.08, 0, z - 0.08], [x + 0.08, 0.85, z + 0.08], 'timber') for x in (-1.2, 1.2) for z in (-0.32, 0.32)]
    b += gear(9, 0.3, 0.07, lambda u, v, w: [-0.7 + u, 1.03 + w, -v], 0.09, 'brass') + [box([0.3, 0.98, -0.2], [0.8, 1.3, 0.2], 'door')] + gear(7, 0.18, 0.05, upright(1.05, 1.17, 0, 0, 0.5), 0.07, 'brass')
    write(p, 'workbench', m, b)
    w = gear(16, 1.3, 0.2, upright(0, 1.26, 0, -0.22), 0.22, 'brass') + [plate(disc(0.36, 12), upright(0, 1.26, 0, -0.22), 0.34, 'ink')]
    write(p, 'great-gear', m, w)
    tree(p); lamp(p)
    borrow(p, 'robot', 'crates', 'barrel')


# --- The Cove: a lighthouse, a boathouse and a jetty on the sand.

def cove():
    p = 'cove'
    m = {'white': ('#f6efe2', 'plaster'), 'red': ('#d2503f', 'plaster'), 'rock': ('#8b8478', 'stone'), 'iron': '#38405a', 'light': ('#ffe08a', 'glow'),
         'plank': ('#a98660', 'boards'), 'roof': ('#3f7f8c', 'tiles'), 'door': ('#2f5f86', 'boards'), 'window': ('#ffd98a', 'glow'), 'sail': '#fbf3e2', 'rope': '#d8c078'}
    t = turned(0, 0, 9, 'rock', [(0, 4.2), (0.7, 3.7), (1.3, 2.9)], 0.3) + turned(1.9, 1.7, 7, 'rock', [(0, 1.7), (0.9, 1.3), (1.4, 0.5)], 0.8)
    t += turned(0, 0, 16, 'white', [(1.3, 2.05), (3.4, 1.85, 'white'), (5.4, 1.66, 'red'), (7.4, 1.48, 'white'), (9.2, 1.32, 'red')])
    t += turned(0, 0, 16, 'iron', [(9.2, 1.95), (9.42, 1.95)]) + turned(0, 0, 8, 'light', [(9.42, 0.95), (11.0, 0.95)]) + turned(0, 0, 16, 'red', [(11.0, 1.35), (11.7, 0.9), (12.3, 0.12), (13.2, 0.03)])
    for i in range(12):
        a = TAU * i / 12
        x, z = 1.82 * math.cos(a), 1.82 * math.sin(a)
        t.append(box([x - 0.03, 9.42, z - 0.03], [x + 0.03, 10.1, z + 0.03], 'iron'))
    t += [plate(arch(1.0, 2.0), upright(0, 1.3, 1.98, 0.09), 0.16, 'door'), plate(arch(0.6, 1.0), upright(0, 4.6, 1.74, 0.09), 0.14, 'window'), plate(arch(0.6, 1.0), upright(0, 7.7, 1.45, 0.09), 0.14, 'window')]
    for i in range(4):
        t.append(box([-0.8, 0, 2.5 + 0.45 * i], [0.8, 1.3 - 0.3 * i, 2.95 + 0.45 * i], 'rock'))
    write(p, 'lighthouse', m, t)

    h = [box([x - 0.12, 0, z - 0.12], [x + 0.12, 0.7, z + 0.12], 'plank') for x in (-2.4, 0, 2.4) for z in (-1.7, 1.7, 2.9)]
    h += [box([-2.8, 0.7, -2.0], [2.8, 0.86, 3.2], 'plank'), box([-2.4, 0.86, -1.7], [2.4, 3.0, 1.7], 'wall')] + gable(-2.4, 2.4, -1.7, 1.7, 3.0, 1.7, 'roof', 'wall', 0.45)
    h += [plate(rect(-0.55, 0.55, 0, 1.75), upright(-1.1, 0.87, 1.73), 0.1, 'door'), plate(rect(-0.6, 0.6, 0, 0.85), upright(1.05, 1.5, 1.73), 0.1, 'window'), box([1.03, 1.5, 1.75], [1.07, 2.35, 1.82], 'plank'),
          box([-0.6, 0, 3.2], [0.6, 0.45, 3.7], 'plank')]
    h += [plate(disc(0.36, 12), upright(2.45, 3.6, 0, 0, math.pi / 2), 0.1, 'red'), plate(disc(0.2, 12), upright(2.5, 3.6, 0, 0, math.pi / 2), 0.1, 'white')]
    write(p, 'boathouse', dict(m, wall=('#7fa8a4', 'boards')), h)

    j = [box([-0.9, 0.42, -4], [0.9, 0.54, 4], 'plank')] + [box([x - 0.1, 0, z - 0.1], [x + 0.1, 1.05 if z % 2 else 0.42, z + 0.1], 'plank') for x in (-0.95, 0.95) for z in (-3, 0, 3)]
    write(p, 'jetty', m, j)

    deck = [(-1.7, 0.75), (-1.35, 0.1), (1.2, 0.1), (1.95, 0.85)]
    b = [plate(deck, upright(0, 0, 0), 1.1, 'red', 'white'), box([-0.06, 0.8, -0.06], [0.06, 4.0, 0.06], 'plank'),
         plate([(0.12, 1.2), (1.6, 1.2), (0.12, 3.8)], upright(), 0.04, 'sail'), plate([(-0.12, 1.3), (-0.12, 3.4), (-1.1, 1.3)], upright(), 0.04, 'sail')]
    write(p, 'sail-boat', m, b)

    shore = [(6.6 * (1 + 0.16 * math.sin(3 * a + 1) + 0.07 * math.sin(5 * a)) * math.cos(a), 4.6 * (1 + 0.14 * math.sin(2 * a) + 0.06 * math.sin(7 * a + 2)) * math.sin(a)) for a in (TAU * i / 18 for i in range(18))]
    flat = lambda y: lambda u, v, w: [u, y + w, -v]
    write(p, 'pond', {'water': ('#5fa9b8', 'water'), 'wet': '#cdb88c'}, [plate([(u * 1.08, v * 1.1) for u, v in shore], flat(0.02), 0.04, 'wet'), plate(shore, flat(0.045), 0.05, 'water')])
    r = turned(0, 0, 7, 'rock', [(0, 1.0), (0.5, 0.85), (0.95, 0.35)], 0.4) + turned(0.9, 0.5, 6, 'rock', [(0, 0.6), (0.35, 0.45), (0.5, 0.15)], 1.0)
    write(p, 'rocks', m, r)
    n = [box([x - 0.05, 0, -0.05], [x + 0.05, 1.8, 0.05], 'plank') for x in (-1.3, 1.3)] + [box([-1.45, 1.7, -0.04], [1.45, 1.78, 0.04], 'plank')]
    for i in range(7):
        n.append(box([-1.15 + 0.36 * i, 0.55 + 0.12 * abs(3 - i) , 0.045], [-1.12 + 0.36 * i, 1.72, 0.06], 'rope'))
    for i in range(4):
        n.append(box([-1.15, 0.8 + 0.25 * i, 0.06], [1.05, 0.83 + 0.25 * i, 0.075], 'rope'))
    n += turned(0.7, 0.06, 7, 'red', [(0.62, 0.05), (0.7, 0.12), (0.82, 0.12), (0.9, 0.04)])
    write(p, 'net-rack', m, n)
    pine = turned(0, 0, 6, 'bark', [(0, 0.24), (1.4, 0.16)]) + turned(0, 0, 8, 'leaf', [(1.2, 1.6), (2.6, 0.45)]) + turned(0, 0, 8, 'leaf', [(2.3, 1.25), (3.6, 0.35)], 0.4) + turned(0, 0, 8, 'leaf', [(3.3, 0.9), (4.9, 0)], 0.8)
    write(p, 'pine', {'bark': ('#7a5a3e', 'boards'), 'leaf': ('#4f8a6a', 'leaf')}, pine)
    lamp(p, '#38405a')
    borrow(p, 'kite', 'barrel')


# --- Moonkeep, the sample: a castle at night.

def moonkeep():
    p = 'moonkeep'
    m = {'stone': ('#9a9ab0', 'stone'), 'trim': ('#6f6f88', 'stone'), 'roof': ('#4b5fa8', 'tiles'), 'gate': ('#5a4438', 'boards'), 'window': ('#ffc86a', 'glow'),
         'gold': '#e8b84a', 'cloth': '#b8406a', 'fire': ('#ff9a4a', 'glow'), 'iron': '#33303f', 'moon': ('#bfe4ff', 'glow')}

    def merlons(r, y, n, w, mat='stone'):
        return [plate(rect(-w, w, 0, 0.6), side(r, y, k, n), 0.4, mat) for k in range(n)]
    t = turned(0, 0, 14, 'stone', [(0, 2.6), (0.9, 2.2), (7.2, 2.1)]) + turned(0, 0, 14, 'trim', [(7.2, 2.2), (7.7, 2.65), (8.1, 2.65)]) + merlons(2.45, 8.1, 10, 0.42)
    t += turned(0, 0, 14, 'stone', [(8.1, 1.5), (9.8, 1.5)]) + turned(0, 0, 14, 'roof', [(9.7, 2.0), (10.3, 1.55), (13.8, 0.05)]) + turned(0, 0, 6, 'gold', [(13.6, 0.12), (13.9, 0.22), (14.2, 0.03), (15.2, 0.015)])
    t += [plate([(0, 0), (1.3, 0.28), (0, 0.6)], upright(0.03, 14.5, 0), 0.03, 'cloth')]
    for k, y in ((0, 2.2), (1, 4.6), (2, 3.4), (3, 5.4), (0, 5.2)):
        t.append(plate(arch(0.5, 1.2, 6), side(2.13, y, k), 0.16, 'window'))
    write(p, 'round-tower', m, t)

    w = [box([-3, 0, -0.7], [3, 0.5, 0.7], 'trim'), box([-3, 0.5, -0.5], [3, 4.2, 0.5], 'stone'), box([-3, 4.2, -0.62], [3, 4.45, 0.62], 'trim')]
    w += [box([-2.85 + 1.2 * i, 4.45, 0.3], [-2.15 + 1.2 * i, 5.1, 0.62], 'stone') for i in range(5)]
    write(p, 'wall', m, w)

    r, inner, top, n = 1.5, 3.0, 6.0, 8
    hole = [(r * math.cos(math.pi * i / n), inner - 0.2 + 1.15 * r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    front = [(-3.2, 0), (-r, 0)] + hole[::-1] + [(r, 0), (3.2, 0), (3.2, top), (-3.2, top)]
    g = [plate(front, upright(), 2.2, 'stone'), box([-3.4, 6.0, -1.3], [3.4, 6.3, 1.3], 'trim')]
    g += [box([-3.3 + 1.18 * i, 6.3, 0.95], [-2.6 + 1.18 * i, 6.95, 1.3], 'stone') for i in range(6)]
    g += [box([-1.35 + 0.45 * i, 2.7, -0.05], [-1.25 + 0.45 * i, 4.4, 0.05], 'iron') for i in range(7)] + [box([-1.4, 3.1, -0.08], [1.4, 3.2, 0.08], 'iron')]
    for x in (-2.35, 2.35):
        g += [plate([(-0.42, 0.5), (0, 0), (0.42, 0.5), (0.42, 2.6), (-0.42, 2.6)], upright(x, 2.6, 1.13), 0.05, 'cloth'), plate(disc(0.2, 10), upright(x, 4.3, 1.18), 0.05, 'gold')]
    write(p, 'gatehouse', m, g)

    k = [box([-3.4, 0, -3], [3.4, 0.7, 3], 'trim'), box([-3.1, 0.7, -2.7], [3.1, 8.2, 2.7], 'stone'), box([-3.4, 8.2, -3], [3.4, 8.6, 3], 'trim')] + gable(-3.1, 3.1, -2.7, 2.7, 8.6, 3.6, 'roof', 'stone', 0.35)
    for x in (-3.1, 3.1):
        k += turned(x, 2.7, 10, 'stone', [(0.7, 0.75), (9.6, 0.75)]) + turned(x, 2.7, 10, 'roof', [(9.6, 1.05), (12.6, 0.04)])
    k += [plate(arch(1.6, 2.7), upright(0, 0.7, 2.72), 0.2, 'gate'), box([-1.3, 0, 3], [1.3, 0.35, 3.8], 'trim')]
    k += [plate(arch(0.7, 1.7, 6), upright(x, y, 2.72), 0.16, 'window') for x in (-1.5, 0, 1.5) for y in (4.2, 6.1)]
    k += [plate(disc(0.62, 16), upright(0, 10.2, 2.72), 0.18, 'window')]
    write(p, 'keep', m, k)

    b = turned(0, 0, 8, 'iron', [(0, 0.34), (0.1, 0.1), (1.15, 0.08), (1.3, 0.36), (1.5, 0.42)]) + turned(0, 0, 6, 'fire', [(1.5, 0.3), (1.8, 0.26), (2.35, 0)])
    write(p, 'brazier', m, b)
    s = [box([-1.6, 0, -0.35], [-0.8, 3.2, 0.35], 'stone'), box([0.8, 0, -0.35], [1.6, 3.1, 0.35], 'stone'), box([-1.9, 3.2, -0.42], [1.9, 3.85, 0.42], 'stone'),
         plate([(-0.2, 0), (0.2, 0), (0, 0.42)], upright(-1.2, 1.9, 0.36), 0.05, 'moon'), plate(rect(-0.2, 0.2, 0, 0.08), upright(1.2, 2.2, 0.36), 0.05, 'moon'), plate(rect(-0.04, 0.04, 0, 0.4), upright(1.2, 1.6, 0.36), 0.05, 'moon')]
    write(p, 'henge', m, s)
    c = turned(0, 0, 6, 'gem', [(0, 0.2), (0.7, 0.45), (2.0, 0.38), (2.8, 0)]) + turned(0.55, 0.2, 5, 'gem', [(0, 0.15), (0.4, 0.27), (1.0, 0.22), (1.4, 0)], 0.4) + turned(-0.5, -0.1, 5, 'gem', [(0, 0.12), (0.3, 0.2), (0.7, 0.16), (1.0, 0)], 0.9) + turned(0, 0, 8, 'trim', [(0, 0.9), (0.2, 0.7)])
    write(p, 'moon-crystal', {'gem': ('#8fd0ff', 'glow'), 'trim': m['trim']}, c)
    dead = turned(0, 0, 6, 'bark', [(0, 0.3), (0.5, 0.18), (2.6, 0.12)]) + turned(0, 0, 9, 'leaf', [(1.8, 0.7), (2.5, 1.5), (3.5, 1.1), (4.3, 0.2)]) + turned(0.6, 0.3, 8, 'leaf', [(2.8, 0.4), (3.4, 0.9), (4.4, 0.2)])
    write(p, 'tree', {'bark': ('#57475a', 'boards'), 'leaf': ('#5a7f8a', 'leaf')}, dead)
    borrow(p, 'wizard-hat', 'stele')


# --- The empty plot: stakes, rope and a board.

def empty():
    p = 'empty'
    m = {'wood': ('#a98660', 'boards'), 'rope': '#e6d6a8', 'flag': '#e2574c', 'board': '#fbf3e2', 'ink': '#33283a', 'soil': '#9a7a58', 'leaf': ('#98bb7c', 'leaf')}
    r = [box([x - 0.06, 0, -0.06], [x + 0.06, 0.9, 0.06], 'wood') for x in (-2, 2)] + [plate([(u, 0.72 - 0.2 * (1 - (u / 2) ** 2)) for u in (-2, -1, 0, 1, 2)] + [(u, 0.76 - 0.2 * (1 - (u / 2) ** 2)) for u in (2, 1, 0, -1, -2)], upright(), 0.04, 'rope')]
    r += [plate([(-0.12, 0.54), (0.14, 0.54), (0.01, 0.3)], upright(-1 + 1 * i, 0.03 if i % 2 == 0 else 0), 0.02, 'flag') for i in range(3)]
    write(p, 'rope', m, r)
    b = [box([x - 0.08, 0, -0.08], [x + 0.08, 2.3, 0.08], 'wood') for x in (-1.3, 1.3)] + [box([-1.6, 0.9, 0.08], [1.6, 2.2, 0.16], 'board'), box([-1.7, 2.2, -0.12], [1.7, 2.32, 0.24], 'wood')]
    house = [(-0.55, 1.05), (0.55, 1.05), (0.55, 1.5), (0.75, 1.5), (0, 2.05), (-0.75, 1.5), (-0.55, 1.5)]
    b += [plate(house, upright(0, 0, 0.17), 0.04, 'flag'), plate(rect(-0.13, 0.13, 1.05, 1.42), upright(0, 0, 0.2), 0.04, 'board')]
    write(p, 'drawing-board', m, b)
    s = turned(0, 0, 9, 'soil', [(0, 0.9), (0.3, 0.6), (0.5, 0.15)], 0.2) + [box([0.95, 0, -0.04], [1.02, 1.1, 0.04], 'wood'), plate([(-0.12, 0), (0, -0.1), (0.12, 0), (0.12, 0.3), (-0.12, 0.3)], upright(0.985, 0.1, 0.06), 0.03, 'ink')]
    write(p, 'spade', m, s)
    f = []
    for i, (x, z) in enumerate(((0, 0), (0.35, 0.2), (-0.3, 0.25), (0.1, -0.35))):
        f += turned(x, z, 5, 'leaf', [(0, 0.1), (0.22, 0.18), (0.4, 0)], i) + turned(x, z, 6, 'flag' if i % 2 else 'board', [(0.4, 0.03), (0.46, 0.11), (0.52, 0.03)], i)
    write(p, 'flowers', m, f)


# --- What the street itself has: signs, picture stands, hedges and trees.

def street():
    p = 'street'
    m = {'wood': ('#7a5a42', 'boards'), 'cap': ('#c0584a', 'tiles'), 'leaf': ('#93b07a', 'leaf'), 'stone': ('#b3aa9a', 'stone'), 'frame': '#4a3a34', 'back': '#fbf3e2'}
    s = [box([x - 0.12, 0, -0.12], [x + 0.12, 3.1, 0.12], 'wood') for x in (-2.0, 2.0)] + [box([-2.3, 1.75, -0.05], [2.3, 2.95, 0.05], 'frame')]
    s += [plate([(-0.5, 0), (0.5, 0), (0, 0.36)], lambda u, v, w: [w, 3.05 + v, -u], 4.9, 'cap')]
    s += [box([x - 0.3, 0, -0.3], [x + 0.3, 0.3, 0.3], 'stone') for x in (-2.0, 2.0)]
    write(p, 'sign', m, s)
    e = [box([x - 0.07, 0, -0.07], [x + 0.07, 2.75, 0.07], 'wood') for x in (-1.45, 1.45)] + [box([-1.4, 0.98, -0.04], [1.4, 2.62, 0.04], 'frame'), box([-1.6, 2.75, -0.2], [1.6, 2.85, 0.25], 'wood'), box([-0.95, 0.5, -0.03], [0.95, 0.86, 0.03], 'frame'), box([-1.4, 0.64, -0.03], [1.4, 0.72, 0.0], 'wood')]
    write(p, 'stand', m, e)
    h = [plate([(-0.45, 0), (0.45, 0), (0.5, 0.75), (0.25, 1.02), (-0.25, 1.0), (-0.5, 0.7)], lambda u, v, w: [w, v, -u], 4.0, 'leaf')]
    write(p, 'hedge', m, h)
    tree(p); lamp(p)

    # Who walks there when it is seen from above, facing +z. An arm hangs from its shoulder
    # and a leg from its hip, at 0, so that the game can swing them.
    m = {'coat': '#d2503f', 'scarf': '#f0c860', 'skin': '#f0c8a0', 'hair': '#4a3a34', 'hat': '#fbf3e2', 'ink': '#33283a', 'pack': '#3f7f8c', 'roll': '#e6d6a8', 'legs': '#4b5273', 'boot': '#4a3a34'}
    w = turned(0, 0, 10, 'coat', [(0.44, 0.33), (0.72, 0.29), (1.0, 0.22), (1.1, 0.14)]) + turned(0, 0, 10, 'scarf', [(1.04, 0.2), (1.15, 0.2), (1.2, 0.14)])
    w += turned(0, 0, 10, 'skin', [(1.15, 0.12), (1.22, 0.23), (1.42, 0.26), (1.56, 0.22)]) + turned(0, -0.05, 10, 'hair', [(1.2, 0.18), (1.32, 0.27), (1.54, 0.26)])
    w += turned(0, 0, 14, 'hat', [(1.5, 0.44), (1.54, 0.42)]) + turned(0, 0, 10, 'hat', [(1.54, 0.27), (1.74, 0.21), (1.8, 0.1)]) + turned(0, 0, 10, 'coat', [(1.54, 0.285), (1.6, 0.27)])
    w += [box([x - 0.025, 1.34, 0.23], [x + 0.025, 1.42, 0.265], 'ink') for x in (-0.09, 0.09)] + [box([-0.2, 0.62, -0.46], [0.2, 1.06, -0.2], 'pack'), box([-0.26, 1.06, -0.42], [0.26, 1.2, -0.24], 'roll')]
    write(p, 'walker', m, w)
    write(p, 'walker-arm', m, turned(0, 0, 7, 'coat', [(-0.38, 0.085), (0, 0.075), (0.04, 0.03)]) + turned(0, 0, 7, 'skin', [(-0.48, 0.05), (-0.42, 0.075), (-0.37, 0.05)]))
    write(p, 'walker-leg', m, turned(0, 0, 7, 'legs', [(-0.44, 0.09), (0.04, 0.12)]) + [box([-0.095, -0.5, -0.1], [0.095, -0.34, 0.19], 'boot')])


if __name__ == '__main__':
    street(); clockhouse(); cove(); moonkeep(); empty()
