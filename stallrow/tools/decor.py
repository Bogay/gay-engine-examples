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



# --- The rest of the street: one or two things a booth, by what its game is about.

def ball(cx, cy, cz, r, n, mat, rings=5, squash=1.0):
    prof = [(cy - r * squash * math.cos(math.pi * i / rings), r * math.sin(math.pi * i / rings)) for i in range(rings + 1)]
    prof[0] = (prof[0][0], r * 0.18)
    prof[-1] = (prof[-1][0], 0)
    return turned(cx, cz, n, mat, prof)


def flat(outline, y, thick, mat, side=None):
    """An outline of (x, z) pairs lying flat, its top at y."""
    return plate([(x, -z) for x, z in outline], lambda u, v, w: [u, y - thick / 2 + w, -v], thick, mat, side)


def rect(x0, x1, v0, v1):
    return [(x0, v0), (x1, v0), (x1, v1), (x0, v1)]


def simple(name, materials, parts, scale=1.0):
    write(name, materials, parts, scale)


def rest():
    W, D, S = '#8a5a34', '#5a3c20', '#8a8478'
    # Painting and shader booths.
    easel = [box([-0.26, 0, 0.02], [-0.22, 0.95, 0.06], 'wood'), box([0.22, 0, 0.02], [0.26, 0.95, 0.06], 'wood'),
             box([-0.02, 0, -0.3], [0.02, 0.9, -0.26], 'wood'), box([-0.3, 0.32, 0.05], [0.3, 0.36, 0.12], 'wood'),
             plate(rect(-0.28, 0.28, 0, 0.42), upright(0, 0.36, 0.09, -0.12), 0.03, 'canvas', 'wood'),
             plate([(-0.2, 0.06), (0.05, 0.06), (0.2, 0.2), (0.05, 0.3), (-0.2, 0.3)], upright(0, 0.38, 0.11, -0.12), 0.012, 'paint'),
             plate([(-0.02, 0.2), (0.14, 0.14), (0.2, 0.28), (0.04, 0.36)], upright(0, 0.38, 0.118, -0.12), 0.012, 'paint2')]
    simple('easel', {'wood': W, 'canvas': '#fbf3e2', 'paint': '#e2574c', 'paint2': '#3f8fb0'}, easel)
    pal = [(-0.2, -0.1), (-0.05, -0.16), (0.14, -0.13), (0.22, 0), (0.15, 0.13), (-0.02, 0.16), (-0.18, 0.1), (-0.12, 0.02)]
    parts = [flat(pal, 0.03, 0.03, 'wood')]
    for i, (x, z) in enumerate([(-0.06, -0.09), (0.07, -0.07), (0.14, 0.02), (0.07, 0.09), (-0.05, 0.09)]):
        parts += turned(x, z, 6, 'p%d' % i, [(0.03, 0.035), (0.05, 0.03), (0.06, 0)])
    parts += [box([-0.3, 0.03, -0.012], [-0.02, 0.05, 0.012], 'dark')]
    simple('palette', {'wood': '#c79a5e', 'dark': D, 'p0': '#e2574c', 'p1': '#f2c14e', 'p2': '#7cc04e', 'p3': '#3f8fb0', 'p4': '#9a6ab0'}, parts)
    simple('orb', {'stone': S, 'orb': '#f4ecdf'}, turned(0, 0, 8, 'stone', [(0, 0.16), (0.05, 0.16), (0.08, 0.1), (0.2, 0.08), (0.24, 0.13)]) + ball(0, 0.44, 0, 0.21, 12, 'orb', 6))
    shapes = [box([-0.3, 0, -0.1], [-0.06, 0.24, 0.14], 'lilac')] + turned(0.12, -0.05, 12, 'sand', [(0, 0.11), (0.5, 0.11)]) + ball(0.02, 0.1, 0.2, 0.1, 10, 'sky') + [box([0.26, 0, -0.02], [0.33, 0.62, 0.05], 'sand')]
    simple('shapes', {'lilac': '#b6a4d8', 'sand': '#f0d58a', 'sky': '#8fc7d9'}, shapes)
    ink = turned(0, 0, 8, 'glass', [(0, 0.1), (0.1, 0.11), (0.13, 0.05), (0.16, 0.06)]) + [
        plate([(0, 0), (0.05, 0.12), (0.06, 0.34), (0.02, 0.5), (-0.03, 0.32), (-0.03, 0.12)], upright(0.02, 0.13, 0, 0.5, 0.6), 0.012, 'quill'),
        flat(rect(-0.34, -0.1, -0.12, 0.14), 0.012, 0.012, 'paper'), box([-0.3, 0.012, -0.05], [-0.14, 0.016, -0.04], 'glass'), box([-0.3, 0.012, 0.0], [-0.18, 0.016, 0.01], 'glass')]
    simple('inkwell', {'glass': '#2a2630', 'quill': '#f4ecdf', 'paper': '#fbf3e2'}, ink)
    px = ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...']
    heart = [box([(c - 3.5) * 0.07, (5 - r) * 0.07 + 0.06, -0.035], [(c - 2.5) * 0.07, (6 - r) * 0.07 + 0.06, 0.035], 'red') for r, row in enumerate(px) for c, ch in enumerate(row) if ch == '#']
    simple('pixel-heart', {'red': '#e2574c', 'wood': W}, heart + [box([-0.12, 0, -0.06], [0.12, 0.06, 0.06], 'wood')])
    # Makers and machines.
    anvil = [box([-0.16, 0, -0.1], [0.16, 0.08, 0.1], 'iron'), box([-0.07, 0.08, -0.06], [0.07, 0.2, 0.06], 'iron'), box([-0.2, 0.2, -0.09], [0.16, 0.3, 0.09], 'iron'),
             plate([(0, 0), (0.18, 0.05), (0, 0.1)], upright(0.16, 0.2, 0), 0.12, 'iron'), box([-0.32, 0.3, -0.02], [-0.02, 0.33, 0.02], 'wood'), box([-0.12, 0.3, -0.05], [-0.02, 0.38, 0.05], 'head')]
    simple('anvil', {'iron': '#3a3840', 'wood': W, 'head': '#6a6a78'}, anvil)
    mach = [box([-0.3, 0, -0.18], [0.3, 0.3, 0.18], 'body'), box([-0.22, 0.3, -0.12], [0.02, 0.5, 0.12], 'body'), box([-0.3, 0.1, 0.18], [0.3, 0.16, 0.34], 'belt'),
            box([-0.2, 0.16, 0.2], [-0.08, 0.26, 0.32], 'crate'), box([0.08, 0.16, 0.2], [0.2, 0.26, 0.32], 'crate'), box([0.1, 0.3, -0.05], [0.24, 0.36, 0.09], 'lamp')] + turned(-0.1, 0, 8, 'pipe', [(0.5, 0.06), (0.74, 0.06), (0.78, 0.09)])
    simple('machine', {'body': '#597399', 'belt': '#33303a', 'crate': '#d9a441', 'pipe': '#8a8478', 'lamp': '#ffd76a'}, mach)
    simple('keep', {'stone': S, 'roof': '#7a5aa0', 'dark': '#33303a'}, turned(0, 0, 8, 'stone', [(0, 0.22), (0.5, 0.2), (0.52, 0.25), (0.6, 0.25)]) + turned(0, 0, 8, 'roof', [(0.6, 0.27), (0.9, 0)]) + [box([-0.05, 0, 0.19], [0.05, 0.17, 0.22], 'dark'), box([-0.03, 0.3, 0.185], [0.03, 0.4, 0.21], 'dark')])
    simple('barrel', {'wood': '#a8763e', 'band': '#d9a441'}, turned(0, 0, 10, 'wood', [(0, 0.19), (0.1, 0.23), (0.14, 0.235, 'band'), (0.36, 0.235), (0.4, 0.23, 'band'), (0.5, 0.19)]))
    tent = turned(0, 0, 6, 'cloth', [(0, 0.26), (0.28, 0.26), (0.5, 0.03), (0.72, 0.02, 'pole')]) + [plate([(0, 0), (0.18, 0.06), (0, 0.12)], upright(0.02, 0.58, 0), 0.012, 'flag'), box([-0.07, 0, 0.215], [0.07, 0.2, 0.235], 'dark')]
    simple('war-tent', {'cloth': '#f4ecdf', 'pole': W, 'flag': '#e2574c', 'dark': '#5a4a40'}, tent)
    chip = [box([-0.2, 0.05, -0.2], [0.2, 0.11, 0.2], 'chip'), box([-0.1, 0.11, -0.1], [0.1, 0.13, 0.1], 'mark')]
    chip += [box([x, 0, z0], [x + 0.03, 0.07, z1], 'pin') for x in (-0.16, -0.06, 0.04, 0.13) for z0, z1 in ((0.2, 0.25), (-0.25, -0.2))]
    simple('chip', {'chip': '#2f3a44', 'mark': '#7cc04e', 'pin': '#d9a441'}, chip)
    hexes = []
    for i, (x, z, h, m) in enumerate([(0, 0, 0.08, 'grass'), (0.26, 0.15, 0.14, 'wood'), (0.26, -0.15, 0.06, 'water'), (0, 0.3, 0.2, 'rock'), (-0.26, 0.15, 0.1, 'grass')]):
        hexes += turned(x, z, 6, m, [(0, 0.165), (h, 0.165)])
    hexes += turned(0.26, 0.15, 5, 'tree', [(0.14, 0.09), (0.34, 0)]) + turned(0, 0.3, 4, 'pawn', [(0.2, 0.05), (0.3, 0.03), (0.36, 0.05), (0.4, 0)])
    simple('hex-board', {'grass': '#8fc46a', 'wood': '#5f8a3a', 'water': '#6ab0d0', 'rock': S, 'tree': '#3f7a3a', 'pawn': '#e2574c'}, hexes)
    # Dark places and adventures.
    well = turned(0, 0, 10, 'stone', [(0, 0.3), (0.36, 0.3)]) + turned(0, 0, 10, 'dark', [(0.36, 0.22), (0.37, 0.22)]) + [box([-0.3, 0.36, -0.03], [-0.25, 0.95, 0.03], 'wood'), box([0.25, 0.36, -0.03], [0.3, 0.95, 0.03], 'wood'),
        plate([(-0.4, 0), (0.4, 0), (0, 0.28)], upright(0, 0.92, 0), 0.5, 'roof'), box([-0.25, 0.78, -0.02], [0.25, 0.82, 0.02], 'wood'), box([-0.05, 0.5, -0.05], [0.05, 0.62, 0.05], 'wood')]
    simple('well', {'stone': S, 'dark': '#2a3848', 'wood': W, 'roof': '#7a5aa0'}, well)
    candle = turned(0, 0, 8, 'dish', [(0, 0.12), (0.03, 0.14)]) + turned(0, 0, 8, 'wax', [(0.03, 0.055), (0.3, 0.05), (0.31, 0.012, 'wick'), (0.34, 0.012)]) + turned(0, 0, 6, 'flame', [(0.34, 0.012), (0.38, 0.035), (0.47, 0)]) + turned(0.12, 0.08, 8, 'wax', [(0, 0.045), (0.14, 0.04)])
    simple('candle', {'dish': '#d9a441', 'wax': '#f6ead0', 'wick': '#2a2630', 'flame': '#ffb84a'}, candle)
    pencil = turned(0, 0, 6, 'pink', [(0, 0.07), (0.1, 0.07), (0.16, 0.075, 'band'), (0.78, 0.07, 'yellow'), (0.92, 0.025, 'wood'), (0.97, 0, 'lead')])
    simple('pencil', {'pink': '#e89aa8', 'band': '#b8b8c0', 'yellow': '#f2c14e', 'wood': '#e0c090', 'lead': '#2a2630'}, pencil)
    cards = [plate(rect(-0.09, 0.09, 0, 0.27), upright(0.11 * i, 0.02, -0.01 * i, -0.15, -0.28 * i), 0.012, 'card', 'edge') for i in (-1, 0, 1)]
    cards += [plate([(0, 0.08), (0.05, 0.14), (0, 0.2), (-0.05, 0.14)], upright(0.11 * i, 0.02, -0.01 * i + 0.008, -0.15, -0.28 * i), 0.012, m) for i, m in ((-1, 'red'), (0, 'thorn'), (1, 'red'))]
    simple('cards', {'card': '#fbf3e2', 'edge': '#c9b28a', 'red': '#c9432f', 'thorn': '#3f7a3a', 'wood': W}, cards + [box([-0.24, 0, -0.08], [0.24, 0.03, 0.08], 'wood')])
    bell = turned(0, 0.02, 10, 'bell', [(0.3, 0.2), (0.34, 0.17), (0.5, 0.12), (0.58, 0.06), (0.62, 0)]) + turned(0, 0.02, 6, 'dark', [(0.24, 0.035), (0.3, 0.035)]) + [
        box([-0.3, 0, -0.04], [-0.24, 0.74, 0.04], 'wood'), box([0.24, 0, -0.04], [0.3, 0.74, 0.04], 'wood'), box([-0.34, 0.66, -0.05], [0.34, 0.74, 0.05], 'wood')]
    simple('bell', {'bell': '#d9a441', 'dark': '#5a3c20', 'wood': W}, bell)
    cairn = []
    for i, (r, h, x) in enumerate([(0.24, 0.14, 0), (0.19, 0.12, 0.02), (0.15, 0.11, -0.02), (0.11, 0.09, 0.01), (0.07, 0.08, 0)]):
        y = sum(v[1] for v in [(0.24, 0.14), (0.19, 0.12), (0.15, 0.11), (0.11, 0.09), (0.07, 0.08)][:i])
        cairn += turned(x, 0, 7, 'stone' if i % 2 == 0 else 'pale', [(y, r * 0.8), (y + h * 0.5, r), (y + h, r * 0.75)], i * 0.5)
    simple('cairn', {'stone': '#8a8478', 'pale': '#b8b0a0'}, cairn, 1.2)
    stele = [plate([(-0.16, 0), (0.16, 0), (0.14, 0.62), (0.05, 0.72), (-0.08, 0.7), (-0.15, 0.6)], upright(0, 0, 0, -0.04), 0.14, 'stone'),
             plate([(-0.07, 0.4), (0.07, 0.4), (0, 0.54)], upright(0, 0, 0.072, -0.04), 0.012, 'glyph'), plate(rect(-0.06, 0.06, 0.3, 0.33), upright(0, 0, 0.072, -0.04), 0.012, 'glyph'),
             plate(rect(-0.012, 0.012, 0.14, 0.26), upright(0, 0, 0.072, -0.04), 0.012, 'glyph')] + turned(0, 0, 7, 'moss', [(0, 0.26), (0.03, 0.22)])
    simple('stele', {'stone': '#9a9488', 'glyph': '#f2c14e', 'moss': '#7a9a5a'}, stele, 1.5)
    henge = [box([-0.5, 0, -0.12], [-0.26, 1.2, 0.12], 'stone'), box([0.26, 0, -0.12], [0.5, 1.2, 0.12], 'stone'), box([-0.58, 1.2, -0.14], [0.58, 1.42, 0.14], 'stone'),
             plate([(-0.07, 0), (0.07, 0), (0, 0.14)], upright(-0.38, 0.7, 0.122), 0.012, 'glyph'), plate(rect(-0.06, 0.06, 0, 0.03), upright(0.38, 0.8, 0.122), 0.012, 'glyph'), plate(rect(-0.012, 0.012, 0, 0.14), upright(0.38, 0.6, 0.122), 0.012, 'glyph')]
    simple('henge', {'stone': '#9a9488', 'glyph': '#7ad0e0'}, henge)
    # Apps.
    lect = [box([-0.2, 0, -0.14], [0.2, 0.05, 0.14], 'wood'), box([-0.05, 0.05, -0.04], [0.05, 0.5, 0.04], 'wood'),
            plate(rect(-0.24, 0.24, 0, 0.3), upright(0, 0.48, -0.06, -1.1), 0.03, 'wood'), plate(rect(-0.18, 0.18, 0.03, 0.26), upright(0, 0.5, -0.045, -1.1), 0.012, 'page')]
    simple('lectern', {'wood': W, 'page': '#fbf3e2'}, lect)
    board = [box([-0.4, 0.2, -0.015], [0.4, 0.72, 0.015], 'board'), box([-0.42, 0.18, -0.02], [0.42, 0.2, 0.02], 'frame'), box([-0.42, 0.72, -0.02], [0.42, 0.74, 0.02], 'frame'),
             box([-0.36, 0, -0.02], [-0.33, 0.2, 0.02], 'frame'), box([0.33, 0, -0.02], [0.36, 0.2, 0.02], 'frame'), box([-0.4, 0, -0.14], [-0.3, 0.02, 0.14], 'frame'), box([0.3, 0, -0.14], [0.4, 0.02, 0.14], 'frame'),
             plate([(-0.3, 0.3), (-0.1, 0.3), (-0.1, 0.5), (-0.3, 0.5)], upright(0, 0, 0.016), 0.006, 'blue'), plate([(0.02, 0.34), (0.3, 0.34), (0.16, 0.6)], upright(0, 0, 0.016), 0.006, 'red'),
             plate(rect(-0.08, 0.02, 0.39, 0.41), upright(0, 0, 0.016), 0.006, 'ink')]
    simple('whiteboard', {'board': '#fbfbf6', 'frame': '#8a8478', 'blue': '#3f8fb0', 'red': '#e2574c', 'ink': '#2a2630'}, board)
    pipes = [box([-0.24, 0.02, -0.03], [0.24, 0.06, 0.03], 'band')]
    for i in range(7):
        pipes += turned(-0.21 + 0.07 * i, 0, 6, 'reed', [(0, 0.032), (0.5 - 0.05 * i, 0.032)])
    pipes += [box([-0.24, 0.2, -0.036], [0.24, 0.24, 0.036], 'band')]
    simple('reed-pipes', {'reed': '#d8c078', 'band': '#c9432f'}, pipes)
    lens = [plate([(0.17 * math.cos(2 * math.pi * i / 12), 0.17 * math.sin(2 * math.pi * i / 12)) for i in range(12)], upright(0, 0.46, 0, -0.2, 0.3), 0.04, 'glass', 'brass'),
            plate(rect(-0.02, 0.02, -0.42, -0.17), upright(0, 0.46, 0, -0.2, 0.3), 0.04, 'wood')] + turned(0, 0.02, 8, 'brass', [(0, 0.12), (0.04, 0.1)])
    simple('magnifier', {'glass': '#bfe6f0', 'brass': '#d9a441', 'wood': D}, lens)
    globe = turned(0, 0, 8, 'wood', [(0, 0.14), (0.04, 0.12), (0.06, 0.03), (0.16, 0.03)]) + ball(0, 0.36, 0, 0.2, 12, 'sea', 6) + [
        plate([(-0.1, -0.06), (0.04, -0.1), (0.1, 0.02), (0.02, 0.1), (-0.08, 0.06)], upright(0, 0.38, 0.19, 0.15), 0.02, 'land'), plate([(-0.06, -0.05), (0.06, -0.03), (0.03, 0.07), (-0.05, 0.05)], upright(0.03, 0.34, -0.19, -0.1), 0.02, 'land')]
    simple('globe', {'wood': W, 'sea': '#6ab0d0', 'land': '#8fc46a'}, globe)
    loom = [box([-0.3, 0, -0.16], [-0.26, 0.6, -0.12], 'wood'), box([0.26, 0, -0.16], [0.3, 0.6, -0.12], 'wood'), box([-0.3, 0, 0.12], [-0.26, 0.34, 0.16], 'wood'), box([0.26, 0, 0.12], [0.3, 0.34, 0.16], 'wood'),
            box([-0.3, 0.56, -0.17], [0.3, 0.6, -0.11], 'wood'), box([-0.3, 0.3, 0.11], [0.3, 0.34, 0.17], 'wood')]
    for i, m in enumerate(['red', 'blue', 'red', 'cream', 'blue', 'red']):
        loom.append(plate(rect(-0.25 + 0.085 * i, -0.25 + 0.085 * (i + 1) - 0.01, 0, 0.38), upright(0, 0.32, 0.13, -0.82), 0.012, m))
    simple('loom', {'wood': W, 'red': '#c9432f', 'blue': '#3f6fa0', 'cream': '#f4ecdf'}, loom)
    books = [box([-0.2, 0, -0.14], [0.2, 0.07, 0.14], 'red'), box([-0.17, 0.07, -0.13], [0.19, 0.13, 0.13], 'blue'), box([-0.19, 0.13, -0.12], [0.15, 0.2, 0.12], 'green'),
             box([-0.19, 0.01, -0.13], [0.2, 0.06, 0.141], 'page'), box([-0.16, 0.08, -0.12], [0.19, 0.12, 0.131], 'page')] + turned(0.02, 0, 8, 'glass', [(0.2, 0.05), (0.27, 0.06), (0.3, 0.03)]) + [
             plate([(0, 0), (0.03, 0.1), (0.02, 0.3), (-0.02, 0.2), (-0.02, 0.08)], upright(0.02, 0.28, 0, 0.3, 0.8), 0.01, 'quill')]
    simple('book-stack', {'red': '#b9483f', 'blue': '#3f6fa0', 'green': '#5f8a5a', 'page': '#fbf3e2', 'glass': '#2a2630', 'quill': '#f4ecdf'}, books)
    # Action and play.
    tyres = []
    for i in range(3):
        tyres += turned(0, 0, 10, 'tyre', [(0.14 * i, 0.2), (0.14 * i + 0.03, 0.24), (0.14 * i + 0.11, 0.24), (0.14 * i + 0.14, 0.2)])
    chk = [box([0.3, 0, -0.02], [0.33, 1.1, 0.02], 'pole')]
    for r in range(3):
        for c in range(4):
            chk.append(box([0.33 + 0.09 * c, 0.8 + 0.09 * r, -0.008], [0.42 + 0.09 * c, 0.89 + 0.09 * r, 0.008], 'white' if (r + c) % 2 else 'black'))
    simple('tyres', {'tyre': '#33303a', 'pole': W, 'white': '#fbfbf6', 'black': '#2a2630'}, tyres + chk)
    cone = turned(0, 0, 8, 'orange', [(0.03, 0.05), (0.2, 0.09), (0.3, 0.07, 'white'), (0.46, 0.03)]) + [box([-0.14, 0, -0.14], [0.14, 0.03, 0.14], 'orange')]
    crystal = turned(0, 0, 6, 'gem', [(0, 0.05), (0.2, 0.13), (0.6, 0.11), (0.82, 0)]) + turned(0.16, 0.05, 5, 'gem2', [(0, 0.04), (0.12, 0.08), (0.3, 0.07), (0.42, 0)], 0.4) + turned(-0.14, -0.04, 5, 'gem2', [(0, 0.03), (0.1, 0.06), (0.2, 0.05), (0.3, 0)], 0.9) + turned(0, 0, 8, 'rock', [(0, 0.26), (0.05, 0.2)])
    simple('crystal', {'gem': '#9ad8e8', 'gem2': '#b6a4d8', 'rock': '#5a5668'}, crystal)
    hat = turned(0, 0, 12, 'hat', [(0, 0.3), (0.03, 0.3), (0.04, 0.17), (0.12, 0.15, 'band'), (0.4, 0.07), (0.56, 0)]) + [plate([(0, 0.06), (0.02, 0.02), (0.06, 0), (0.02, -0.02), (0, -0.06), (-0.02, -0.02), (-0.06, 0), (-0.02, 0.02)], upright(0, 0.26, 0.125, -0.25), 0.012, 'star')]
    simple('wizard-hat', {'hat': '#4a3a80', 'band': '#f2c14e', 'star': '#ffe08a'}, hat)
    portal = [box([-0.34, 0, -0.06], [-0.26, 1.0, 0.06], 'frame'), box([0.26, 0, -0.06], [0.34, 1.0, 0.06], 'frame'), box([-0.34, 1.0, -0.06], [0.34, 1.08, 0.06], 'frame'), box([-0.4, 0, -0.1], [0.4, 0.04, 0.1], 'frame'), box([-0.26, 0.04, -0.012], [0.26, 1.0, 0.012], 'pane')]
    simple('pane-door', {'frame': '#3a3840', 'pane': '#8ad0c8'}, portal)
    lantern = turned(0, 0, 8, 'wood', [(0.1, 0.08), (0.14, 0.1)]) + turned(0, 0, 8, 'paper', [(0.14, 0.1), (0.24, 0.17), (0.4, 0.17), (0.5, 0.1)]) + turned(0, 0, 8, 'wood', [(0.5, 0.1), (0.54, 0.08), (0.56, 0.02), (0.72, 0.012)]) + [box([-0.012, 0, -0.012], [0.012, 0.1, 0.012], 'tassel')]
    simple('paper-lantern', {'wood': '#33303a', 'paper': '#ffcf7a', 'tassel': '#c9432f'}, lantern)
    drum = turned(0, 0, 10, 'shell', [(0.12, 0.2), (0.16, 0.22, 'rim'), (0.36, 0.23, 'shell'), (0.4, 0.22, 'rim'), (0.41, 0.2, 'skin')]) + [box([-0.16, 0, -0.16], [-0.12, 0.14, -0.12], 'wood'), box([0.12, 0, -0.16], [0.16, 0.14, -0.12], 'wood'), box([-0.02, 0, 0.14], [0.02, 0.14, 0.18], 'wood'),
        plate(rect(-0.012, 0.012, 0, 0.34), upright(0.1, 0.41, 0.02, 1.2, 0.5), 0.024, 'wood'), plate(rect(-0.012, 0.012, 0, 0.34), upright(-0.1, 0.41, 0.02, 1.25, -0.4), 0.024, 'wood')]
    simple('drum', {'shell': '#c9432f', 'rim': '#d9a441', 'skin': '#f4ecdf', 'wood': W}, drum)
    trophy = turned(0, 0, 8, 'base', [(0, 0.12), (0.08, 0.12)]) + turned(0, 0, 8, 'gold', [(0.08, 0.05), (0.12, 0.025), (0.24, 0.025), (0.3, 0.1), (0.46, 0.15), (0.48, 0.13)]) + [box([-0.22, 0.34, -0.015], [-0.13, 0.37, 0.015], 'gold'), box([-0.22, 0.37, -0.015], [-0.19, 0.44, 0.015], 'gold'), box([0.13, 0.34, -0.015], [0.22, 0.37, 0.015], 'gold'), box([0.19, 0.37, -0.015], [0.22, 0.44, 0.015], 'gold')]
    simple('trophy', {'base': D, 'gold': '#f2c14e'}, trophy)
    bowl = turned(0, 0, 8, 'sand', [(0, 0.1), (0.04, 0.16), (0.06, 0.18)]) + ball(0, 0.28, 0, 0.24, 12, 'glass', 6) + [plate([(-0.07, 0), (0, 0.04), (0.06, 0), (0.11, 0.04), (0.11, -0.04), (0.06, 0), (0, -0.04)], upright(0.02, 0.3, 0.245, 0, 0.1), 0.012, 'fish'),
        plate([(-0.05, 0), (0, 0.03), (0.04, 0), (0.08, 0.03), (0.08, -0.03), (0.04, 0), (0, -0.03)], upright(-0.08, 0.22, -0.235, 0, 0.3), 0.012, 'fish')]
    simple('fishbowl', {'sand': '#e0c890', 'glass': '#a8dce8', 'fish': '#f2803d'}, bowl)
    ribbon = [plate([(0, 0), (0.2, 0.1), (0.2, -0.1)], upright(0, 0.42, 0.02), 0.05, 'bow'), plate([(0, 0), (-0.2, -0.1), (-0.2, 0.1)], upright(0, 0.42, 0.02), 0.05, 'bow'), box([-0.04, 0.38, -0.02], [0.04, 0.46, 0.06], 'knot'),
              plate([(-0.02, 0), (-0.1, -0.2), (-0.03, -0.22), (0.02, -0.02)], upright(0, 0.4, 0.02), 0.03, 'bow'), plate([(0.02, 0), (0.1, -0.2), (0.03, -0.22), (-0.02, -0.02)], upright(0, 0.4, 0.02), 0.03, 'bow')] + turned(0, 0, 8, 'stand', [(0, 0.12), (0.03, 0.1), (0.05, 0.02), (0.2, 0.02)])
    simple('bow', {'bow': '#f2803d', 'knot': '#c9432f', 'stand': '#3a3840'}, ribbon)
    boat = [plate([(-0.3, 0.06), (0.3, 0.06), (0.4, 0.18), (-0.36, 0.18)], upright(0, 0, 0), 0.2, 'hull', 'trim'), box([-0.012, 0.18, -0.012], [0.012, 0.7, 0.012], 'mast'),
            plate([(0.02, 0.24), (0.3, 0.24), (0.02, 0.66)], upright(0, 0, 0), 0.012, 'sail'), plate([(-0.02, 0.26), (-0.02, 0.56), (-0.2, 0.26)], upright(0, 0, 0), 0.012, 'sail')] + turned(0, 0, 8, 'sea', [(0, 0.46), (0.06, 0.42)])
    simple('boat', {'hull': '#a8763e', 'trim': D, 'mast': W, 'sail': '#fbf3e2', 'sea': '#6ab0d0'}, boat)
    isle = turned(0, 0, 9, 'sea', [(0, 0.42), (0.04, 0.4)]) + turned(0.02, 0, 9, 'sand', [(0.04, 0.32), (0.08, 0.26)], 0.3) + turned(0.02, 0, 7, 'grass', [(0.08, 0.24), (0.16, 0.16), (0.22, 0.05)], 0.6) + turned(-0.12, 0.08, 5, 'wood', [(0.08, 0.02), (0.3, 0.015)]) + turned(-0.12, 0.08, 5, 'leaf', [(0.28, 0.1), (0.4, 0)])
    simple('islet', {'sea': '#6ab0d0', 'sand': '#f0d58a', 'grass': '#8fc46a', 'wood': W, 'leaf': '#3f7a3a'}, isle)
    house = [box([-0.26, 0, -0.2], [0.26, 0.04, 0.2], 'stone'), box([-0.22, 0.04, -0.16], [0.22, 0.3, 0.16], 'wall'), box([-0.06, 0.04, 0.16], [0.06, 0.24, 0.17], 'door'),
             plate([(-0.3, 0), (0.3, 0), (0.06, 0.2), (-0.06, 0.2)], upright(0, 0.3, 0), 0.52, 'roof'), box([-0.2, 0.12, 0.16], [-0.1, 0.22, 0.17], 'paper'), box([0.1, 0.12, 0.16], [0.2, 0.22, 0.17], 'paper')]
    simple('town-house', {'stone': S, 'wall': '#f4ecdf', 'door': D, 'roof': '#4a5a6a', 'paper': '#ffe9a8'}, house, 1.3)
    gate = [box([-0.5, 0, -0.07], [-0.36, 1.5, 0.07], 'red'), box([0.36, 0, -0.07], [0.5, 1.5, 0.07], 'red'), box([-0.6, 1.2, -0.05], [0.6, 1.3, 0.05], 'red'),
            plate([(-0.75, 0), (0.75, 0), (0.82, 0.12), (-0.82, 0.12)], upright(0, 1.5, 0), 0.2, 'dark'), box([-0.1, 1.3, -0.03], [0.1, 1.5, 0.03], 'gold')]
    simple('gate', {'red': '#c9432f', 'dark': '#33303a', 'gold': '#f2c14e'}, gate)
    pumpkin = ball(0, 0.16, 0, 0.2, 10, 'skin', 5, 0.8) + [box([-0.015, 0.3, -0.015], [0.015, 0.38, 0.015], 'stem')] + turned(0.26, 0.1, 8, 'can', [(0, 0.08), (0.2, 0.08)]) + [plate(rect(0, 0.16, 0, 0.03), upright(0.33, 0.12, 0.1, 0, -0.6), 0.03, 'can')]
    simple('pumpkin', {'skin': '#f2803d', 'stem': '#5f8a3a', 'can': '#8fb7c9'}, pumpkin)
    moon = [plate([(0.2 * math.cos(a), 0.2 * math.sin(a)) for a in [math.pi * (0.5 + i / 8) for i in range(9)]] + [(0.08 + 0.14 * math.cos(a), 0.17 * math.sin(a)) for a in [math.pi * (1.5 - i / 6) for i in range(1, 6)]], upright(0, 0.42, 0), 0.06, 'moon')] + turned(0, 0, 8, 'dark', [(0, 0.12), (0.03, 0.1), (0.05, 0.02), (0.22, 0.02)])
    for x, y in [(0.14, 0.5), (0.2, 0.36), (0.1, 0.28)]:
        moon.append(plate([(0, 0.035), (0.012, 0.012), (0.035, 0), (0.012, -0.012), (0, -0.035), (-0.012, -0.012), (-0.035, 0), (-0.012, 0.012)], upright(x, y, 0), 0.012, 'star'))
    simple('moon', {'moon': '#ffe9a8', 'dark': '#3a3058', 'star': '#ffffff'}, moon)
    simple('cone', {'orange': '#f2803d', 'white': '#fbfbf6'}, cone)


sprout(); flag(); seeds(); lighthouse(); kite(); gear('gear', 12, 0.34, 0.0); gear('gear-small', 8, 0.2, 0.4); robot(); rest()
