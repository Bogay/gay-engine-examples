"""Build every model and texture of Wordhenge 3D (wordhenge-3d/assets).

    blender -b --factory-startup --python tools/wordhenge3d_assets.py            # all of it
    blender -b --factory-startup --python tools/wordhenge3d_assets.py -- models  # not the textures

Needs Blender 4.0 with numpy (apt install blender python3-numpy); takes under a minute.

The signs are cut into the stone by a boolean difference. Their outlines are read from
wordhenge-3d/src/05-signs.ys, the file the game draws its sheet from, and checked against
wordhenge/src/40-view.ys. The outlines used are written to wordhenge-3d/data/cut.json, so
the game's tests notice when a sign changed and its stone did not.

`models` leaves assets/stone.png, rock.png and sky.png alone, for when they are painted by
hand: stone and rock are tiling greys, multiplied into the colours the game gives, sky is
a panorama (2:1).

Blender is z up and the game y up: a front here faces -y.
"""
import bpy, bmesh, json, math, os, random, re, struct, sys, zlib
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, 'wordhenge-3d')
ASSETS = os.path.join(GAME, 'assets')
ONLY_MODELS = 'models' in sys.argv

# ---- the outlines ----

def signs(path):
    text = open(path, encoding='utf-8').read()
    glyphs = re.search(r'^GLYPHS =::\n((?:  .+\n)+)', text, re.M)[1]
    marks = re.search(r'^MARKS =::\n((?:- .+\n)+)', text, re.M)[1]
    return ({k: json.loads(v) for k, v in re.findall(r'^  (\w+): (.+)$', glyphs, re.M)},
            [json.loads(v) for v in re.findall(r'^- (.+)$', marks, re.M)])

GLYPHS, MARKS = signs(os.path.join(GAME, 'src/05-signs.ys'))
# RU, the lift, LO, the plate, and VEI, the bridge, are words of this game alone.
assert ({k: v for k, v in GLYPHS.items() if k not in ('RU', 'LO', 'VEI')}, MARKS) == signs(os.path.join(ROOT, 'wordhenge/src/40-view.ys')), 'the signs differ from wordhenge/'

# ---- making and saving ----

bpy.ops.wm.read_factory_settings(use_empty=True)
def material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*color, 1)
    return m
# The game gives each its colour or its shader by these names (`parts`).
MATS = {n: material(n, c) for n, c in dict(Stone=(1, 1, 1), Dark=(.35, .33, .4), Glow=(1, 1, 1), Mark=(1, 1, 1), Staff=(.35, .33, .4)).items()}

def thing(name, bm, mat='Stone'):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(MATS[mat])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def hull(points, name='part', mat='Stone'):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in points]
    r = bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return thing(name, bm, mat)

def box(x0, x1, y0, y1, z0, z1, mat='Stone', top=1.0):
    """A box; `top` narrows its upper end."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    p = [(x, y, z0) for x in (x0, x1) for y in (y0, y1)]
    p += [(cx + (x - cx) * top, cy + (y - cy) * top, z1) for x, y, _ in p]
    return hull(p, mat=mat)

def join(parts, name):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    parts[0].name = name
    return parts[0]

def cut(o, tool):
    m = o.modifiers.new('cut', 'BOOLEAN')
    m.operation, m.object, m.solver, m.use_self = 'DIFFERENCE', tool, 'EXACT', True
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier='cut')
    bpy.data.objects.remove(tool)

def tidy(o, angle=1.5, drop=None):
    """Merge what the boolean split up; drop the faces `drop` picks (never seen)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0006)
    if drop: bmesh.ops.delete(bm, geom=[f for f in bm.faces if drop(f)], context='FACES')
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(angle), verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'})
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()

REPORT = []
def save(o, name, colors=False, smooth=None):
    """`smooth`: round off the shading where faces meet at less than so many degrees."""
    o.data.polygons.foreach_set('use_smooth', [bool(smooth)] * len(o.data.polygons))
    if smooth: o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(smooth)
    if not colors:
        for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    path = os.path.join(ASSETS, name + '.glb')
    o.data.validate()          # a dissolve can leave a face twice, and then nothing is exported
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bm.to_mesh(o.data); bm.free()     # its normals still count the lost face
    o.data.calc_loop_triangles()
    tris = len(o.data.loop_triangles)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_texcoords=False,
                              export_animations=False, export_try_sparse_sk=False, export_materials='EXPORT')
    assert os.path.getsize(path) > 1000, name + ' came out empty'
    REPORT.append((name, tris, os.path.getsize(path)))
    bpy.data.objects.remove(o)

# ---- a sign cut into stone ----

def stroke_tool(lines, x, z, size, width, front, depth, sides=10):
    """What to take out of a face at y = front, for outlines drawn in a unit square whose
    top left is (x, z): a trench along every stroke, wider at the mouth, round at joints
    and ends. It is many overlapping solids, which the exact solver reads as their union."""
    parts, mouth, floor = [], width * .68, width * .42
    a, b = front - .02, front + depth
    # The slope goes on past the face, so the mouth is `mouth` wide at the face.
    wide = mouth + (mouth - floor) * .02 / depth
    for line in lines:
        pts = [(x + line[i] * size, z - line[i + 1] * size) for i in range(0, len(line), 2)]
        for (px, pz) in dict.fromkeys(pts):
            ring = lambda r, y: [(px + r * math.cos(t * 2 * math.pi / sides + .1), y, pz + r * math.sin(t * 2 * math.pi / sides + .1)) for t in range(sides)]
            parts.append(hull(ring(wide, a) + ring(floor, b)))
        for (px, pz), (qx, qz) in zip(pts, pts[1:]):
            d = math.hypot(qx - px, qz - pz); nx, nz = -(qz - pz) / d, (qx - px) / d
            parts.append(hull([(cx + s * r * nx, y, cz + s * r * nz) for cx, cz in ((px, pz), (qx, qz)) for s in (1, -1) for r, y in ((wide, a), (floor, b))]))
    return join(parts, 'tool')

def light_floor(o, y, zs=(-1e9, 1e9)):
    """The floor of a cut gets the material Glow; its walls stay stone, for the light."""
    o.data.materials.append(MATS['Glow'])
    n = len(o.data.materials) - 1
    for f in o.data.polygons:
        if abs(f.center.y - y) < .002 and abs(f.normal.y) > .99 and zs[0] < f.center.z < zs[1]: f.material_index = n

TILE = .46          # a tablet's side
def tablet(name, lines):
    h, t, b = TILE / 2, .1, .03
    front = -t / 2
    o = hull([(sx * (h - k), y, sz * (h - k)) for sx in (1, -1) for sz in (1, -1) for k, y in ((b, front), (0, front + b), (0, t / 2))])
    size = TILE * .8
    cut(o, stroke_tool(lines, -size / 2, size / 2, size, size * .125, front, .04))
    light_floor(o, front + .04)
    tidy(o, drop=lambda f: f.normal.y > .99 and f.calc_center_median().y > t / 2 - .001)
    save(o, name)

PITCH, FOOT, DEEP = .53, .42, .3        # recesses: how far apart, where the lowest ends, half the stele's depth
# A standing stone is put together by the game (src/60-stone.ys) from three kinds of piece, so that it can
# have any number of slots: a heel, a trunk for each slot, and a cap with the mark of the stele. They
# meet in one outline (`girth`), so no joint shows. src/60-stone.ys knows FOOT, PITCH and DEEP.
def girth(z, w, d, j=lambda: 0, front=-DEEP):
    c = .09
    return [(-w + c, front, z), (w - c, front, z), (w + j(), front + c, z), (w + j(), d - c, z), (w - c + j(), d, z), (-w + c + j(), d, z), (-w + j(), d - c, z), (-w + j(), front + c, z)]
WAIST = (.475, .35)
def tower(rows):
    """The skin round rings of points, closed below and above."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(len(a)): bm.faces.new((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]))
    bm.faces.new(vs[-1]); bm.faces.new(vs[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return thing('tower', bm)
def flat_ends(*zs): return lambda f: abs(f.normal.z) > .99 and any(abs(f.calc_center_median().z - z) < .002 for z in zs)

def heel():
    """Under the lowest slot: from half a unit in the ground up to FOOT."""
    rnd = random.Random(31)
    o = tower([girth(-.5, .53, .43, lambda: rnd.uniform(-.03, .03)), girth(.12, .505, .4, lambda: rnd.uniform(-.03, .03)), girth(FOOT, *WAIST)])
    tidy(o, drop=flat_ends(-.5, FOOT)); save(o, 'heel')

def trunk():
    """One slot of a stele: a recess that a tablet fits in, its lower edge at 0."""
    o = tower([girth(0, *WAIST), girth(PITCH, *WAIST)])
    h, z = (TILE + .035) / 2, PITCH / 2
    cut(o, box(-h, h, -DEEP - .1, -DEEP + .085, z - h, z + h))
    o.data.materials.append(MATS['Dark'])
    for f in o.data.polygons:
        if abs(f.center.y - (-DEEP + .085)) < .002 and abs(f.normal.y) > .99: f.material_index = 1
    tidy(o, drop=flat_ends(0, PITCH)); save(o, 'trunk')

def cap(n):
    """The head of stele n over its uppermost slot: a groove, and its mark cut in."""
    rnd = random.Random(40 + n)
    j = lambda: rnd.uniform(-.03, .03)
    lean = lambda r: [(x, y, z + x * (.5 if n % 2 else -.42) + j()) for x, y, z in r]
    o = tower([girth(0, *WAIST), girth(.6, .45, .33, j), lean(girth(.86, .31, .31, j, -DEEP + .05)), lean(girth(1.02, .18, .3, j, -DEEP + .12))])
    cut(o, box(-.7, .7, -DEEP - .1, -DEEP + .03, .045, .125))
    light_floor(o, -DEEP + .03, (.04, .13))
    size = .46
    cut(o, stroke_tool(MARKS[n], -size / 2, .2 + size, size, size * .15, -DEEP, .055, sides=7))
    o.data.materials.append(MATS['Mark'])
    for f in o.data.polygons:
        if abs(f.center.y - (-DEEP + .055)) < .002 and abs(f.normal.y) > .99: f.material_index = 2
    tidy(o, drop=flat_ends(0)); save(o, 'cap-%d' % n)

# ---- the order stone ----

# How wide and tall its sunken panel is, how high the panel starts, half the stone's depth,
# and how deep the panel lies. src/55-order.ys knows these numbers.
PANEL, SILL, THICK, SUNK = (1.5, 2.6), .34, .22, .07
def order():
    """The stone that carries the rite: one broad plain slab with a sunken panel, for rows that
    the game sets in it (mark-N, notch, tablet-WORD), as many as a rite has lines."""
    rnd = random.Random(91)
    w, top = PANEL[0] / 2 + .2, SILL + PANEL[1]
    rows = []
    for z in (-.5, top * .5, top + .1, top + .34):
        crown = z > top + .2
        j = lambda s=.03: rnd.uniform(-s, s)
        a, f, lean = w - .16 * crown + .05 * (z < 0), -THICK + .06 * crown, lambda x: z + (x * .12 + j(.04)) * crown
        c = .07
        ring = [(-a + c, f), (a - c, f), (a + j(), f + c), (a + j(), THICK - c), (a - c, THICK), (-a + c, THICK), (-a + j(), THICK - c), (-a + j(), f + c)]
        rows.append([(x, y, lean(x)) for x, y in ring])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(8): bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
    bm.faces.new(vs[-1]); bm.faces.new(vs[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = thing('order', bm)
    cut(o, box(-PANEL[0] / 2, PANEL[0] / 2, -THICK - .1, -THICK + SUNK, SILL, top))
    o.data.materials.append(MATS['Dark'])
    for f in o.data.polygons:
        if abs(f.center.y - (-THICK + SUNK)) < .002 and abs(f.normal.y) > .99: f.material_index = 1
    tidy(o, drop=lambda f: f.normal.z < -.9 and f.calc_center_median().z < -.4)
    save(o, 'order')

def notch():
    """One stroke of a count, one by one, its front at y = 0 with its edges taken off: the game
    lays it in dark and pale, as wide and thick as the place asks (src/52-count.ys)."""
    x, z = .5, .5
    o = hull([(sx * (x - a), y, sz * (z - b)) for sx in (1, -1) for sz in (1, -1) for a, b, y in ((.08, .22, 0), (0, 0, .3), (0, 0, 1))])
    tidy(o, drop=lambda f: f.normal.y > .99); save(o, 'notch')

# ---- rock ----

def tones(o, seed, spread=.24):
    """Every facet its own shade, darker towards the bottom."""
    rnd = random.Random(seed)
    c = o.data.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
    for f in o.data.polygons:
        v = 1 - spread + rnd.random() * spread * 1.3
        for i in f.loop_indices: c.data[i].color = (min(v, 1), min(v * .98, 1), min(v, 1), 1)

def column(k):
    """The rock under one cell: its top at 0, wider and rougher below, five units down."""
    rnd = random.Random(7 + k); m = 9
    base = [(t + rnd.uniform(-.22, .22)) * 2 * math.pi / m for t in range(m)]
    bm = bmesh.new(); rows = []
    for z, out in ((0, 0), (-.16, .035), (-.7, .02), (-1.7, .09), (-3, .06), (-5, .2)):
        r = []
        for a in base:
            c, s = math.cos(a), math.sin(a)
            q = .5 / max(abs(c), abs(s))            # on the square's edge
            q = min(q, .62) + out + rnd.uniform(-.045, .05) * (z < 0)
            r.append(bm.verts.new((c * q, s * q, z + rnd.uniform(-.2, .2) * (z < -.5))))
        rows.append(r)
    for a, b in zip(rows, rows[1:]):
        for i in range(m): bm.faces.new((a[i], b[i], b[(i + 1) % m], a[(i + 1) % m]))
    bm.faces.new(rows[0])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    o = thing('column', bm); tones(o, k); save(o, 'column-%d' % k, colors=True)

def crag(k):
    """A stack of upright slabs, ten units tall and about three wide, for the great cliff."""
    rnd = random.Random(20 + k); parts = []
    for i in range(6):
        cx, cy, r = rnd.uniform(-1, 1), rnd.uniform(-.8, .8), rnd.uniform(.6, 1.05)
        tall = 10 - abs(cx) * 2.6 - rnd.random() * 2.4 if i else 10
        p = []
        for z, s in ((0, 1.25), (tall * .55, 1), (tall - .8, .8), (tall, .42)):
            for t in range(6):
                a = t * math.pi / 3 + rnd.uniform(-.25, .25)
                p.append((cx + math.cos(a) * r * s, cy + math.sin(a) * r * s, z + rnd.uniform(-.35, .35) * (z > 0)))
        parts.append(hull(p))
    o = join(parts, 'crag'); tones(o, k, .3); save(o, 'crag-%d' % k, colors=True)

def boulder():
    rnd = random.Random(3)
    o = hull([(math.cos(a) * r, math.sin(a) * r, z + rnd.uniform(-.05, .05)) for z, r in ((-.2, .5), (.12, .52), (.42, .34), (.56, .12))
              for a in [(t + rnd.uniform(-.3, .3)) * math.pi / 3 for t in range(6)]])
    tones(o, 5); save(o, 'boulder', colors=True)

def slab():
    """One paving stone of the floor, its top at 0."""
    h, b = .49, .035
    o = hull([(sx * (h - k), sy * (h - k), z) for sx in (1, -1) for sy in (1, -1) for k, z in ((b, 0), (0, -b), (0, -.3))])
    tidy(o, drop=lambda f: f.normal.z < -.9); save(o, 'slab')

def hills():
    """A far ridge, 100 wide, seen only as a shape in the haze."""
    rnd = random.Random(12); bm = bmesh.new(); prev = None
    for i in range(31):
        x = -50 + i * 100 / 30
        z = 3 + 5 * abs(math.sin(i * .37 + .6)) + 2.4 * abs(math.sin(i * .9)) + rnd.random() * 1.2
        now = (bm.verts.new((x, 0, z)), bm.verts.new((x + rnd.uniform(-1, 1), -5, 0)), bm.verts.new((x, -5, -14)))
        if prev:
            bm.faces.new((prev[0], prev[1], now[1], now[0])); bm.faces.new((prev[1], prev[2], now[2], now[1]))
        prev = now
    bmesh.ops.triangulate(bm, faces=bm.faces)
    o = thing('hills', bm); tones(o, 9, .16); save(o, 'hills', colors=True)

# ---- the lantern, the gate, the spring, you ----

def ngon(r, z, n, cx=0, cy=0, turn=0): return [(cx + r * math.cos(t * 2 * math.pi / n + turn), cy + r * math.sin(t * 2 * math.pi / n + turn), z) for t in range(n)]
Q = math.pi / 4

# A lantern and a water gauge are built up by the game, a storey for each level they can have, so
# these serve any `top`. STOREY is how tall one is; src/52-count.ys knows it, and FOOT-TALL.
STOREY, FOOT_TALL = .4, .3

def foot():
    """What both stand on."""
    save(join([box(-.42, .42, -.42, .42, 0, .18, top=.88), box(-.33, .33, -.33, .33, .17, FOOT_TALL)], 'foot'), 'foot')

def tier():
    """One storey of the lantern: an opening on every side round a core that is lit or dark,
    under an eave that keeps it apart from the next."""
    e = STOREY - .1
    p = [box(-.2, .2, -.2, .2, 0, e, 'Glow')]
    p += [box(x - .03, x + .03, y - .03, y + .03, 0, e, 'Dark') for x in (-.215, .215) for y in (-.215, .215)]
    p += [hull(ngon(.46, e, 4, turn=Q) + ngon(.46, e + .03, 4, turn=Q) + ngon(.34, STOREY, 4, turn=Q))]
    o = join(p, 'tier'); tidy(o, drop=lambda f: abs(f.normal.z) > .99 and f.material_index); save(o, 'tier')

def roof():
    save(join([hull(ngon(.6, 0, 4, turn=Q) + ngon(.6, .05, 4, turn=Q) + ngon(.3, .22, 4, turn=Q)), hull(ngon(.3, .2, 4, turn=Q) + ngon(.08, .42, 4, turn=Q)),
               hull(ngon(.07, .4, 6) + ngon(.09, .5, 6) + [(0, 0, .68)])], 'roof'), 'roof')

def well():
    """One storey of the water gauge: a shaft open to the front, in which the water stands."""
    o = join([box(-.31, -.17, -.2, .2, 0, STOREY), box(.17, .31, -.2, .2, 0, STOREY), box(-.17, .17, .06, .2, 0, STOREY, 'Dark')], 'well')
    tidy(o, drop=lambda f: abs(f.normal.z) > .99 or f.normal.y > .99); save(o, 'well')

# The lift: the slab you stand on, its top at 0, and one storey of the shaft under it, as tall as
# one level, with a brass band at its upper end. src/50-place.ys (LEVEL) and src/54-lift.ys (SLAB)
# know the numbers.
LEVEL, SLAB = 1.3, .24
def lift():
    e, c = .48, .1
    ring = lambda r, z, c=c: [(sx * (r - (c if k else 0)), sy * (r - (0 if k else c)), z) for sx in (1, -1) for sy in (1, -1) for k in (0, 1)]
    p = [hull(ring(e - .02, 0) + ring(e, -.03) + ring(e, -.08)), hull(ring(e - .02, -.08) + ring(e - .02, -.13), mat='Glow'),
         hull(ring(e, -.13) + ring(e, -.16) + ring(.42, -SLAB))]
    o = join(p, 'lift'); tidy(o, drop=lambda f: f.normal.z < -.9 and f.calc_center_median().z > -.2)
    save(o, 'lift')

PLATE = .8          # the side of a slab that feels you on it; src/56-plate.ys knows it
def plate():
    """A slab let into the floor, its top at 0, with LO cut into it: a large tablet laid on its back,
    the sign's head away from whoever comes from below."""
    h, t, b = PLATE / 2, .16, .035
    o = hull([(sx * (h - k), y, sz * (h - k)) for sx in (1, -1) for sz in (1, -1) for k, y in ((b, 0), (0, b), (0, t))])
    size = PLATE * .86
    cut(o, stroke_tool(GLYPHS['LO'], -size / 2, size / 2, size, size * .17, 0, .045))
    light_floor(o, .045)
    tidy(o, drop=lambda f: f.normal.y > .99 and f.calc_center_median().y > t - .001)
    for v in o.data.vertices: v.co = (v.co.x, v.co.z, -v.co.y)
    save(o, 'plate')

def shaft():
    p = [box(-.26, .26, -.26, .26, 0, LEVEL)]
    p += [box(x - .06, x + .06, y - .06, y + .06, 0, LEVEL) for x in (-.27, .27) for y in (-.27, .27)]
    p += [box(-.37, .37, -.37, .37, LEVEL - .17, LEVEL - .04, 'Glow')]
    o = join(p, 'shaft'); tidy(o, drop=lambda f: abs(f.normal.z) > .99 and not f.material_index); save(o, 'shaft')

def pivot():
    """What a bridge turns on, its top at 0: a post with a wide head, and a band under it."""
    e = Q / 2
    p = [hull(ngon(.5, 0, 8, turn=e) + ngon(.52, -.04, 8, turn=e) + ngon(.52, -.13, 8, turn=e) + ngon(.42, -.24, 8, turn=e)),
         box(-.4, .4, -.4, .4, -.34, -.22, 'Glow'), box(-.36, .36, -.36, .36, -1.36, -.3), box(-.46, .46, -.46, .46, -1.5, -1.14, top=.86)]
    save(join(p, 'pivot'), 'pivot')

def span():
    """A cell's length of a bridge, along x, its top at 0: two flags between curbs, with a line let into the outer
    side of each, by which the span is seen from afar."""
    p = []
    for x in (-.25, .25):
        p.append(hull([(x + s * (.245 - k), t * .4, z) for s in (1, -1) for t in (1, -1) for k, z in ((.03, 0), (0, -.03), (0, -.18))]))
    for t in (1, -1):
        p.append(box(-.5, .5, t * .43 - .05, t * .43 + .05, -.24, .08))
        p.append(box(-.5, .5, t * .485 - .012, t * .485 + .012, -.1, -.02, 'Glow'))
    save(join(p, 'span'), 'span')

def gate():
    # You walk into it along x: the way through is seen from the side it comes from too.
    p = [box(-.62, -.36, -.22, .22, -.1, 2.0, top=.86), box(.36, .62, -.22, .22, -.1, 2.0, top=.86),
         box(-.78, .78, -.27, .27, 1.94, 2.2, top=1.06), box(-.62, .62, -.2, .2, 2.18, 2.34, top=.9), box(-.36, .36, -.05, .05, 0, 1.96, 'Glow')]
    save(join(p, 'gate'), 'gate')

def spring():
    o = box(-.5, .5, -.4, .4, -.6, .95, top=.9)
    cut(o, box(-.28, .28, -.6, .15, .3, .74))
    o2 = box(-.56, .56, -.46, .42, .92, 1.06)
    tidy(o); save(join([o, o2], 'spring'), 'spring')

def sheet(name, across, down, corner=False):
    """Falling water before it falls: a row of points along the lip, `down` times. The uv says how far
    along the lip and how far down each is, the normal which way is out; the vertex part of the
    shader (`fall`, src/61-water.ys) bends it over the edge. A corner is a fan of a quarter turn,
    all of it in the one point. Blender would throw such faces away, so the file is written here."""
    rows = [(u / across, v / down) for v in range(down + 1) for u in range(across + 1)]
    turn = [u * math.pi / 2 for u, _ in rows]
    pos = [(0, 0, 0) if corner else (u - .5, 0, 0) for u, _ in rows]
    out = [(-math.cos(a), 0, math.sin(a)) if corner else (0, 0, 1) for a in turn]
    w = across + 1
    tris = [i for v in range(down) for u in range(across) for a in [v * w + u] for i in (a, a + w, a + 1, a + 1, a + w, a + w + 1)]
    parts = [np.array(pos, '<f4').tobytes(), np.array(out, '<f4').tobytes(), np.array(rows, '<f4').tobytes(), np.array(tris, '<u2').tobytes()]
    parts = [p + bytes(-len(p) % 4) for p in parts]
    at = [sum(map(len, parts[:i])) for i in range(4)]
    lo, hi = [min(p[0] for p in pos), 0, 0], [max(p[0] for p in pos), 0, 0]
    js = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0)],
              meshes=[dict(primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2), indices=3)])],
              accessors=[dict(bufferView=i, componentType=t, count=n, type=k, **more) for i, (t, n, k, more) in enumerate((
                  (5126, len(rows), 'VEC3', dict(min=lo, max=hi)), (5126, len(rows), 'VEC3', {}), (5126, len(rows), 'VEC2', {}), (5123, len(tris), 'SCALAR', {})))],
              bufferViews=[dict(buffer=0, byteOffset=at[i], byteLength=len(parts[i])) for i in range(4)], buffers=[dict(byteLength=sum(map(len, parts)))])
    js = json.dumps(js, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    data = b''.join(parts)
    chunk = lambda kind, b: struct.pack('<I4s', len(b), kind) + b
    body = chunk(b'JSON', js) + chunk(b'BIN\0', data)
    path = os.path.join(ASSETS, name + '.glb')
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 12 + len(body)) + body)
    REPORT.append((name, len(tris) // 3, os.path.getsize(path)))

def oval(rx, ry, z, n=10, cy=0): return [(rx * math.cos(t * 2 * math.pi / n), cy + ry * math.sin(t * 2 * math.pi / n), z) for t in range(n)]

def robe():
    """You, facing -y: a cloak that flares to a wide hem, a short cape standing out over it, a neck
    and a pointed hood that falls back, and a staff at arm's length, which is a material of its
    own (Staff), so that the game can move it apart from you. The steps in under the
    cape and at the neck are what tells the outline from a bottle."""
    n = 16
    def turned(rings, mat='Stone'):
        return [hull(oval(rx, ry, z, n, cy=y) + oval(rx2, ry2, z2, n, cy=y2), mat=mat) for (z, rx, ry, y), (z2, rx2, ry2, y2) in zip(rings, rings[1:])]
    p = turned([(0, .4, .34, .08), (.07, .345, .29, .06), (.2, .265, .215, .035), (.38, .195, .155, .01), (.6, .155, .12, 0)])     # the cloak
    p += turned([(.5, .285, .215, .01), (.55, .275, .2, .01), (.67, .205, .145, 0), (.735, .085, .075, 0), (.8, .065, .065, 0)])      # the cape and the neck
    p += [hull(oval(.075, .08, .775, n, cy=-.02) + oval(.15, .155, .87, n, cy=-.03) + oval(.145, .15, .96, n, cy=-.01) + oval(.085, .1, 1.06, n, cy=.05)),  # the hood,
          hull(oval(.1, .11, 1.035, n, cy=.04) + [(.02, .165, 1.135), (-.02, .165, 1.135), (0, .175, 1.11)]),                                                   # its point,
          hull(oval(.088, .03, .82, 8, cy=-.165) + oval(.085, .03, .95, 8, cy=-.158), mat='Dark')]                                                          # and its shade
    x, y = .54, -.12
    p += [hull([(.12, .05, .6), (.12, -.05, .6), (.15, 0, .68), (x - .04, y - .055, .53), (x - .04, y + .055, .53), (x - .02, y, .69)]),                    # the sleeve
          hull(ngon(.02, -.02, 6, cx=x, cy=y) + ngon(.016, 1.36, 6, cx=x, cy=y), mat='Staff'),
          hull(ngon(.05, 1.4, 6, cx=x, cy=y) + [(x, y, 1.32), (x, y, 1.5)], mat='Staff')]
    save(join(p, 'robe'), 'robe', smooth=50)

# ---- textures ----

def png(name, px):
    px = np.clip(px, 0, 255).astype(np.uint8)
    h, w = px.shape[:2]; rgb = px.ndim == 3
    raw = px.reshape(h, -1)
    if rgb: raw = np.concatenate([raw[:, :3], (raw[:, 3:].astype(int) - raw[:, :-3]).astype(np.uint8)], 1)
    data = b''.join(bytes([1 if rgb else 0]) + r.tobytes() for r in raw)
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    path = os.path.join(ASSETS, name + '.png')
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2 if rgb else 0, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(data, 9)) + chunk(b'IEND', b''))
    REPORT.append((name + '.png', 0, os.path.getsize(path)))

def noise(rng, n, fx, fy):
    """Smooth noise that tiles, fx by fy features across n pixels."""
    g = rng.random((fy, fx)); y, x = np.mgrid[0:n, 0:n] / n
    x, y = x * fx, y * fy; i, j = x.astype(int), y.astype(int)
    s = lambda t: t * t * (3 - 2 * t); u, v = s(x - i), s(y - j)
    at = lambda a, b: g[b % fy, a % fx]
    return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v

def textures():
    n = 256; r = np.random.default_rng(5)
    # Few greys, so that the files stay small.
    few = lambda a: np.round(a / 10) * 10
    base = .42 * noise(r, n, 4, 4) + .26 * noise(r, n, 11, 11) + .2 * noise(r, n, 31, 31) + .12 * noise(r, n, 90, 90)
    vein = np.abs(noise(r, n, 5, 5) * .7 + noise(r, n, 14, 14) * .3 - .5)
    png('stone', few(130 + 190 * (base - .5) - 60 * np.clip(1 - vein / .018, 0, 1)))
    # Rock is drawn out upwards, as the cliff is.
    base = .4 * noise(r, n, 9, 2) + .3 * noise(r, n, 26, 5) + .18 * noise(r, n, 12, 30) + .12 * noise(r, n, 80, 60)
    split = np.abs(noise(r, n, 8, 2) * .75 + noise(r, n, 20, 9) * .25 - .5)
    png('rock', few(130 + 230 * (base - .5) - 70 * np.clip(1 - split / .03, 0, 1)))
    # The sky all round: the sun has gone down to the right of where you look.
    h, w = 128, 256
    up = (.5 - (np.arange(h) + .5) / h) * 180
    hexes = lambda *c: np.array([[int(s[i:i + 2], 16) for i in (0, 2, 4)] for s in c], float)
    warm, cool = hexes('8c7484', 'd8a386', 'f2c48c', 'dd9f80', 'a47c86', '6f5d7e', '4b4669'), hexes('5f5468', '84707f', '8d7585', '806c84', '6a5c7c', '565075', '433f63')
    stops = [-40, -5, 0, 5, 11, 20, 60]
    ramp = lambda c: np.stack([np.interp(up, stops, c[:, i]) for i in range(3)], -1)[:, None]
    turn = (np.arange(w) + .5) / w * 360 - 180 - 52
    k = np.exp(-(((turn + 180) % 360 - 180) / 62) ** 2)[None, :, None]
    png('sky', ramp(warm) * k + ramp(cool) * (1 - k))

os.makedirs(ASSETS, exist_ok=True)
for w, lines in GLYPHS.items(): tablet('tablet-' + w, lines)
heel(); trunk()
for n in range(6): cap(n)                               # as many as a room has steles, at most
for n in range(4): tablet('mark-%d' % n, MARKS[n])      # on the order stone: no rite speaks to more
tablet('tablet-none', [[.14, .14, .86, .14, .86, .86, .14, .86, .14, .14]])     # a slot that is emptied
order(); notch()
for k in range(3): column(k)
for k in range(2): crag(k)
for f in (boulder, slab, hills, foot, tier, roof, well, lift, plate, shaft, pivot, span, gate, spring, robe): f()
sheet('fall', 4, 14); sheet('fall-corner', 5, 14, corner=True); sheet('rill', 3, 40)
if not ONLY_MODELS: textures()
json.dump({'glyphs': GLYPHS, 'marks': MARKS}, open(os.path.join(GAME, 'data/cut.json'), 'w'), separators=(',', ':'))
for r in REPORT: print('%-14s %5d triangles %7d bytes' % r)
print('total', sum(r[2] for r in REPORT))
