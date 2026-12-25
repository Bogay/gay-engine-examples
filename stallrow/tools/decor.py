#!/usr/bin/env python3
"""Writes the booths' own models into stallrow/models/ in the Model tool's format
(docs/plugins/model.md): solids of flat faces, each face a loop of points seen
counter-clockwise from outside. Open one in the editor's Model tool to change it by hand;
running this again writes it over.

    python3 stallrow/tools/decor.py
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def box(lo, hi, mat):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    pts = [[x0, y0, z1], [x1, y0, z1], [x1, y0, z0], [x0, y0, z0], [x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]]
    loops = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return {'points': pts, 'faces': [(l, mat) for l in loops]}


def ring(cx, cz, y, r, n, turn=0.0):
    return [[cx + r * math.cos(turn + 2 * math.pi * i / n), y, cz + r * math.sin(turn + 2 * math.pi * i / n)] for i in range(n)]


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
    """Stacked round parts from a profile of (height, radius) pairs."""
    return [round_part(cx, cz, a[0], b[0], a[1], b[1], n, b[2] if len(b) > 2 else mat, turn) for a, b in zip(profile, profile[1:])]


def plate(outline, place, thick, mat, side=None):
    """A flat outline (counter-clockwise (u, v) pairs) given thickness. place(u, v, w)
    says where a point is; u, v and w must be right-handed."""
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


def write(name, materials, solids, scale=1.0):
    out = ['name: %s' % name, 'materials:']
    out += ["  %s: {color: '%s'}" % (m, c) for m, c in sorted(materials.items())]
    out.append('solids:')
    r = lambda v: ('%.6f' % (v * scale)).rstrip('0').rstrip('.') if abs(v * scale) > 1e-9 else '0'
    for s in solids:
        out.append('- faces:')
        out += ['  - {loop: [%s], material: %s}' % (', '.join(map(str, l)), m) for l, m in s['faces']]
        out.append('  points:')
        out += ['  - [%s]' % ', '.join(r(v) for v in p) for p in s['points']]
    open(os.path.join(HERE, '..', 'models', name + '.yaml'), 'w').write('\n'.join(out) + '\n')
    print(name, len(solids), 'solids', sum(len(s['faces']) for s in solids), 'faces')


# --- Sprout: the seed that runs, and the flag at each level's end.

def sprout():
    seed = turned(0, 0, 10, 'husk', [(0.06, 0.1), (0.16, 0.185), (0.3, 0.2), (0.42, 0.15, 'cap'), (0.5, 0)])
    leaf = [(0, 0), (0.07, 0.02), (0.15, 0.1), (0.17, 0.2), (0.08, 0.17), (0.01, 0.09)]
    left = [(-u, v) for u, v in reversed(leaf)]
    parts = seed + [
        box([-0.012, 0.48, -0.012], [0.012, 0.58, 0.012], 'stem'),
        plate(leaf, upright(0, 0.56, 0, 0.5), 0.016, 'leaf'),
        plate(left, upright(0, 0.56, 0, -0.4), 0.016, 'leaf'),
        box([-0.1, 0.25, 0.165], [-0.05, 0.33, 0.2], 'eye'), box([0.05, 0.25, 0.165], [0.1, 0.33, 0.2], 'eye'),
        box([-0.13, 0, -0.05], [-0.03, 0.07, 0.1], 'boot'), box([0.03, 0, -0.05], [0.13, 0.07, 0.1], 'boot'),
    ]
    write('sprout', {'husk': '#e0b46a', 'cap': '#9a6a3a', 'stem': '#5f8a3a', 'leaf': '#7cc04e', 'eye': '#2a2030', 'boot': '#7a4a2a'}, parts, 1.5)


def flag():
    pennant = [(0, 0), (0.55, 0.16), (0, 0.32)]
    parts = turned(0, 0, 8, 'stone', [(0, 0.2), (0.08, 0.17)]) + turned(0, 0, 6, 'pole', [(0.08, 0.03), (1.9, 0.025), (1.96, 0)]) + [
        plate(pennant, upright(0.02, 1.5, 0), 0.02, 'cloth')]
    write('goal-flag', {'stone': '#8a8478', 'pole': '#6a4a2c', 'cloth': '#e2574c'}, parts)


def seeds():
    parts = turned(0, 0, 10, 'bowl', [(0, 0.1), (0.05, 0.17), (0.1, 0.19)])
    for i, (x, z) in enumerate([(-0.07, -0.04), (0.06, -0.06), (0, 0.07), (0.01, -0.01)]):
        y = 0.1 if i < 3 else 0.15
        parts += turned(x, z, 6, 'seed', [(y, 0.03), (y + 0.035, 0.05), (y + 0.08, 0)], i * 0.7)
    write('seed-bowl', {'bowl': '#b9623a', 'seed': '#f0cf6a'}, parts, 1.8)


# --- Skerrywind: the lighthouse on its stack, and a kite on a stand.

def lighthouse():
    tower = [(0.3, 0.34), (0.75, 0.31, 'white'), (1.2, 0.28, 'red'), (1.65, 0.25, 'white'), (2.05, 0.22, 'red')]
    parts = turned(0, 0, 9, 'rock', [(0, 0.62), (0.18, 0.52), (0.3, 0.42)], 0.3) + turned(0, 0, 12, 'white', tower)
    parts += turned(0, 0, 12, 'iron', [(2.05, 0.33), (2.11, 0.33)]) + turned(0, 0, 8, 'glass', [(2.11, 0.17), (2.4, 0.17)])
    parts += turned(0, 0, 12, 'red', [(2.4, 0.26), (2.68, 0)])
    parts.append(box([-0.07, 0.3, 0.3], [0.07, 0.58, 0.36], 'iron'))
    write('lighthouse', {'rock': '#7d7468', 'white': '#f4ecdf', 'red': '#d8513f', 'iron': '#33303a', 'glass': '#ffe08a'}, parts)


def kite():
    sail = [(0, 0), (0.24, 0.42), (0, 0.66), (-0.24, 0.42)]
    at = upright(0, 0.5, 0, 0.35)
    parts = turned(0, 0, 8, 'wood', [(0, 0.13), (0.04, 0.1)]) + [
        box([-0.012, 0.04, -0.012], [0.012, 0.56, 0.012], 'wood'),
        plate(sail, at, 0.014, 'sail', 'trim'),
        plate([(-0.012, 0.01), (0.012, 0.01), (0.012, 0.65), (-0.012, 0.65)], upright(0, 0.5, 0.012, 0.35), 0.012, 'trim'),
        plate([(-0.23, 0.408), (0.23, 0.408), (0.23, 0.432), (-0.23, 0.432)], upright(0, 0.5, 0.012, 0.35), 0.012, 'trim'),
    ]
    for i in range(3):
        bow = [(-0.05, -0.02), (0, 0), (0.05, -0.02), (0.05, 0.03), (0, 0.01), (-0.05, 0.03)]
        parts.append(plate(bow, upright(0.03 * (i % 2 * 2 - 1), 0.4 - 0.11 * i, -0.1 - 0.05 * i, 0.2, 0.5 * i), 0.01, 'tail'))
    write('kite', {'wood': '#8a5a34', 'sail': '#f2a03d', 'trim': '#c9432f', 'tail': '#3f8fb0'}, parts)


# --- Gearyard: a gear from the workbench, and the robot.

def gear_outline(teeth, r, depth):
    out = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        w = 2 * math.pi / teeth
        for da, rr in [(-0.25 * w, r - depth), (-0.16 * w, r), (0.16 * w, r), (0.25 * w, r - depth)]:
            out.append((rr * math.cos(a + da), rr * math.sin(a + da)))
    return out


def gear(name, teeth, r, turn):
    hub = [(0.3 * r * math.cos(2 * math.pi * i / 8), 0.3 * r * math.sin(2 * math.pi * i / 8)) for i in range(8)]
    lean = 0.22
    foot = r * math.cos(lean) * 0.985
    parts = [
        plate(gear_outline(teeth, r, 0.2 * r), upright(0, foot, 0, lean, turn), 0.07, 'brass', 'edge'),
        plate(hub, upright(0, foot, 0, lean, turn), 0.13, 'edge'),
        box([-0.05, 0, -r * 0.55], [0.05, 0.04, -r * 0.2], 'edge'),
    ]
    write(name, {'brass': '#d9a441', 'edge': '#8a6424'}, parts)


def robot():
    parts = [
        box([-0.11, 0, -0.06], [-0.03, 0.16, 0.06], 'dark'), box([0.03, 0, -0.06], [0.11, 0.16, 0.06], 'dark'),
        box([-0.15, 0.16, -0.1], [0.15, 0.44, 0.1], 'shell'),
        box([-0.07, 0.24, 0.1], [0.07, 0.36, 0.115], 'panel'),
        box([-0.22, 0.2, -0.04], [-0.15, 0.42, 0.04], 'dark'), box([0.15, 0.2, -0.04], [0.22, 0.42, 0.04], 'dark'),
        box([-0.04, 0.44, -0.04], [0.04, 0.48, 0.04], 'dark'),
        box([-0.13, 0.48, -0.1], [0.13, 0.68, 0.1], 'shell'),
        box([-0.09, 0.55, 0.1], [-0.03, 0.62, 0.115], 'eye'), box([0.03, 0.55, 0.1], [0.09, 0.62, 0.115], 'eye'),
        box([-0.008, 0.68, -0.008], [0.008, 0.78, 0.008], 'dark'),
    ] + turned(0, 0, 6, 'eye', [(0.78, 0.02), (0.8, 0.03), (0.83, 0)])
    write('robot', {'shell': '#8fb7c9', 'dark': '#3a4654', 'panel': '#f2c14e', 'eye': '#ffe9a8'}, parts)


sprout(); flag(); seeds(); lighthouse(); kite(); gear('gear', 12, 0.34, 0.0); gear('gear-small', 8, 0.2, 0.4); robot()
