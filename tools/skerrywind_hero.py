"""Build Skerrywind's hero: the model, its bones, clips and expressions.

    blender -b --factory-startup --python tools/skerrywind_hero.py -- skerrywind/assets/hero.glb

Needs Blender 4.0 with numpy (apt install blender python3-numpy); takes a few seconds.
The character follows a three-view sheet Bogay made with an image generator. The numbers
are pixels of that sheet: x right in the front view, y back (the hero faces -y), z up from
the soles. They become units (1.3 tall, feet at 0) at the end.

The file has five materials, one per toon look (Face, Skin, Hair, Cloth and Paint: eyes,
mouth, strands and folds painted on as thin meshes); colours are per vertex. Clips: Idle, Walk, Run,
Jump, Fall, Land, Cheer. Morph targets: Blink, Happy, Surprise.
"""
import bpy, bmesh, sys, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--') + 1:]
UNIT = 1 / 470
bpy.ops.wm.read_factory_settings(use_empty=True)

def lin(c):
    c = np.array(c) / 255.0
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

COLORS = dict(
    Face=(254, 219, 186), Skin=(254, 219, 186), EarIn=(233, 168, 134),
    Hair=(156, 106, 73), HairBack=(144, 96, 67), HairShine=(192, 142, 108),
    Scarf=(231, 104, 95), Tunic=(98, 168, 166), TunicIn=(56, 104, 108),
    Shorts=(113, 88, 72), Boots=(116, 87, 72), Sole=(88, 63, 52),
    Bag=(203, 166, 119), BagFlap=(212, 176, 130), Strap=(182, 141, 100), Buckle=(146, 101, 68),
    EyeWhite=(252, 248, 244), Iris=(50, 30, 24), IrisLow=(74, 46, 35),
    EyeLight=(255, 255, 255), Line=(84, 48, 34), Brow=(112, 70, 48), MouthIn=(150, 58, 52), Tongue=(232, 124, 112))
# The toon look (material) each colour is drawn with.
LOOK = dict(Face='Face', Skin='Skin', EarIn='Skin', Hair='Hair', HairBack='Hair')
LOOK.update({n: 'Paint' for n in ('HairShine', 'EyeWhite', 'Iris', 'IrisLow', 'EyeLight', 'Line', 'Brow', 'MouthIn', 'Tongue')})
MATS = {}
for n in ('Face', 'Skin', 'Hair', 'Cloth', 'Paint'):
    m = MATS[n] = bpy.data.materials.new(n)
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1, 1, 1, 1)

def obj(name, verts, faces, mat, sharp=60, recalc=True, clean=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    if clean:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.01)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.01)
    if recalc: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(sharp)
    me.materials.append(MATS[LOOK.get(mat, 'Cloth')])
    c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    c.data.foreach_set('color', [*lin(COLORS[mat]), 1.] * len(me.vertices))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def spline(keys, n):
    """Catmull-Rom through rows of keys, n samples a span."""
    k = np.array(keys, float); out = []
    p = np.vstack([2 * k[0] - k[1], k, 2 * k[-1] - k[-2]])
    for i in range(len(k) - 1):
        a, b, c, d = p[i:i + 4]
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [k[-1]])

def grid(rows, closed=True, cap0=True, cap1=True):
    """Faces over rows of the same length; caps close the ends with a point."""
    rows = np.array(rows); r, n = rows.shape[:2]
    v = list(rows.reshape(-1, 3)); f = []
    for i in range(r - 1):
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            f.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    for on, i in ((cap0, 0), (cap1, r - 1)):
        if on:
            v.append(rows[i].mean(0)); c = len(v) - 1
            f += [(c, i * n + j, i * n + (j + 1) % n) for j in range(n)]
    return v, f

def sup(a, p):
    c, s = math.cos(a), math.sin(a)
    return math.copysign(abs(c) ** (2 / p), c), math.copysign(abs(s) ** (2 / p), s)

def rings(keys, seg=28, n=3):
    """Rings across z. key: z, x centre, half width, y front, y back, exponent."""
    rows = []
    for z, cx, w, f, b, p in spline(keys, n):
        w = max(w, .3); cy, d = (f + b) / 2, max((b - f) / 2, .3)
        rows.append([(cx + w * sup(a, p)[0], cy + d * sup(a, p)[1], z) for a in np.arange(seg) * 2 * math.pi / seg])
    return rows

def tube(keys, seg=12, n=4, up=(0, 1, 0), p=2.):
    """Rings along a path. key: x y z, radius across, radius along `up`."""
    k = spline(keys, n); rows = []
    for i, r in enumerate(k):
        t = k[min(i + 1, len(k) - 1)][:3] - k[max(i - 1, 0)][:3]; t /= np.linalg.norm(t)
        u = np.array(up, float); u -= t * u.dot(t); u /= np.linalg.norm(u); s = np.cross(t, u)
        rows.append([r[:3] + s * r[3] * sup(a, p)[0] + u * r[4] * sup(a, p)[1] for a in np.arange(seg) * 2 * math.pi / seg])
    return rows

def mirror(o):
    me = o.data.copy(); me.transform(Matrix.Scale(-1, 4, (1, 0, 0))); me.flip_normals()
    m = bpy.data.objects.new(o.name.replace('_L', '_R'), me)
    bpy.context.scene.collection.objects.link(m)
    return m

def bvh(o):
    bm = bmesh.new(); bm.from_mesh(o.data); t = BVHTree.FromBMesh(bm); bm.free(); return t

# ---------------------------------------------------------------- head
#       z    cx  w    front back  p
HEAD = [(361, 0, 1, -18, -14, 2), (363, 0, 34, -46, 22, 2), (369, 0, 56, -64, 46, 2.1), (380, 0, 75, -79, 66, 2.2),
        (394, 0, 87, -87, 80, 2.3), (412, 0, 92, -90, 92, 2.35), (436, 0, 93, -90, 100, 2.3), (470, 0, 92, -89, 104, 2.2),
        (510, 0, 88, -86, 102, 2.1), (550, 0, 72, -70, 86, 2), (580, 0, 46, -42, 58, 2), (594, 0, 1, 6, 10, 2)]
rows = np.array(rings(HEAD, 32, 2))
g = lambda x, z, x0, z0, sx, sz: np.exp(-((x - x0) / sx) ** 2 - ((z - z0) / sz) ** 2)
fr = rows[..., 1] < 0
rows[..., 1] -= fr * 9 * g(rows[..., 0], rows[..., 2], 0, 416, 13, 11)
head = obj('Head', *grid(rows), 'Face', 180)
bm = bmesh.new(); bm.from_mesh(head.data)   # what the hair hides
bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: c.z > 545 or (c.y > 62 and c.z > 420))(f.calc_center_median())], context='FACES')
bm.to_mesh(head.data); bm.free()
ca = head.data.color_attributes['Color']
skin, blush = lin(COLORS['Face']), lin((251, 192, 164))
for i, v in enumerate(head.data.vertices):
    x, y, z = v.co
    k = 0 if y > 0 else min(1, 1.0 * float(g(abs(x), z, 65, 401, 19, 13)))
    ca.data[i].color = (*(skin + (blush - skin) * k), 1)
HB = bvh(head)
PAINTED = {}   # name: [(x, z, lift)] of each vertex painted on the face

def on_face(x, z, lift):
    h = HB.ray_cast(Vector((x, -300, z)), Vector((0, 1, 0)))
    return (x, h[0].y - lift, z)

def paint(name, q, f, mat, place):
    if place is on_face: PAINTED[name] = q
    return obj(name, [place(*p) for p in q], f, mat, 180, False, False)

def patch(name, mat, x0, z0, rx, rz, lift, n=20, nr=2, p=2., place=on_face):
    q = [(x0, z0, lift)]; f = []
    for r in range(1, nr + 1):
        for j in range(n):
            c, s = sup(j * 2 * math.pi / n, p)
            q.append((x0 + rx * r / nr * c, z0 + rz * r / nr * s, lift))
    for j in range(n):
        k = (j + 1) % n
        f.append((0, 1 + j, 1 + k))
        for r in range(nr - 1):
            f.append((1 + r * n + j, 1 + (r + 1) * n + j, 1 + (r + 1) * n + k, 1 + r * n + k))
    return paint(name, q, f, mat, place)

def stroke(name, mat, pts, lift, n=4, place=on_face):
    """A painted line. pts: x z half-thickness."""
    k = spline(pts, n); f = []; q = []
    for i, r in enumerate(k):
        t = k[min(i + 1, len(k) - 1)][:2] - k[max(i - 1, 0)][:2]; t /= np.linalg.norm(t)
        side = np.array([-t[1], t[0]])
        for s in (-1, 1):
            a = r[:2] + side * r[2] * s; q.append((a[0], a[1], lift))
        if i:
            b = 2 * i
            f.append((b - 2, b, b + 1, b - 1))
    return paint(name, q, f, mat, place)

for s, S in ((-1, 'R'), (1, 'L')):
    patch('EyeWhite_' + S, 'EyeWhite', s * 56.5, 436, 21.5, 24, 1.3, nr=3)
    patch('Iris_' + S, 'Iris', s * 53.5, 436, 17, 21, 2, nr=3)
    patch('IrisLow_' + S, 'IrisLow', s * 53.5, 424.5, 10, 6.5, 2.6, nr=2)
    patch('EyeLight_' + S, 'EyeLight', s * 54 + 1, 444, 4.6, 5.4, 3.3, 12, 1)
    arc = []
    for a, th in ((-8, .5), (14, 2.2), (45, 3), (90, 3), (130, 2.6), (160, .5)):
        r = math.radians(a)
        arc.append((s * (56.5 + 23 * math.cos(r)), 437 + 24.5 * math.sin(r), th))
    stroke('Lash_' + S, 'Line', arc, 2.9)
    stroke('Brow_' + S, 'Brow', [(s * 34, 482, .5), (s * 44, 486.5, 1.8), (s * 56, 487, 1.9), (s * 71, 481, .5)], 1.2)
for s, S in ((-1, 'R'), (1, 'L')): stroke('Mouth_' + S, 'Line', [(s * 18, 392.5, .4), (s * 11, 390, 1.3), (s * 3.5, 389, .9)], 1.2)
# The open mouth waits behind the skin; the expressions bring it out.
patch('MouthOpen', 'MouthIn', 0, 384, 8, 6, -3, 16)
patch('Tongue', 'Tongue', 0, 380, 5, 3, -3, 10, 1)
patch('NoseDot', 'Line', 0, 413.5, 1.4, 1.4, .8, 10, 1)

ear = [(x, y, z) for x, y, z in np.array(rings([(398, 0, 1, -1, 1, 2), (401, 0, 9, -8, 8, 2), (412, 0, 18, -14, 14, 2), (428, 0, 22, -16, 16, 2),
      (442, 0, 19, -14, 14, 2), (451, 0, 10, -9, 9, 2), (454, 0, 1, -1, 1, 2)], 12, 1)).reshape(-1, 3)]
er = np.array(ear).reshape(-1, 12, 3); er[..., 0] += 98 + (er[..., 2] - 425) * .12; er[..., 1] += 42
earL = obj('Ear_L', *grid(er), 'Skin', 180)
EB = bvh(earL); ed = Vector((-.72, .69, 0)); eu = Vector((.69, .72, 0))   # look at the ear from the front and outside
def on_ear(a, z, lift):
    h = EB.ray_cast(Vector((104, 40, z)) + eu * a - ed * 200, ed)
    if h[0] is None: h = EB.find_nearest(Vector((104, 40, z)) + eu * a - ed * 20)
    return tuple(h[0] - ed * lift)
earI = patch('EarIn_L', 'EarIn', 1, 425, 9.5, 14, .9, 12, 2, place=on_ear)
mirror(earL); mirror(earI)

# ---------------------------------------------------------------- hair
class Shell:
    """A cap of hair: a rounded top hanging down to a zigzag hem (angle: height, from the front toward +x)."""
    def __init__(s, zc, top, rx, rf, rb, cy, hem, shrink, drop, puff, power=2.15, flares=(), pulls=(), hook=0):
        s.__dict__.update(locals()); s.keys = sorted(hem); s.hem = hem
    def radius(s, z):
        if z >= s.zc: return max(0, 1 - ((z - s.zc) / (s.top - s.zc)) ** s.power) ** (1 / s.power)
        return 1 - s.shrink * ((s.zc - z) / s.drop) ** 2.4
    def point(s, a, z, off=0):
        r = s.radius(z); c, d = math.cos(a), math.sin(a); g = math.degrees(a) % 360
        for at, wide, out in s.flares:
            da = (g - at + 180) % 360 - 180
            off += out * math.exp(-(da / wide) ** 2) * max(0, min(1.3, (512 - z) / 38)) ** 2
        for at, wide, by in s.pulls:
            da = (g - at + 180) % 360 - 180
            r *= 1 - by * math.exp(-(da / wide) ** 2) * max(0, (500 - z) / 75) ** 1.5
        ry = s.rf if c > 0 else s.rb
        return np.array([(s.rx * r + off) * d, s.cy - (ry * r + off) * c, z])
    def sweep(s, a):   # the tips hook away from the parting
        d = (math.degrees(a) + 20) % 360
        return math.radians(s.hook) * (1 if d < 180 else -1) * min(1, min(d, 360 - d, abs(d - 180)) / 25)
    def build(s, name, mat, per=5, nt=9, inner=11):
        ang = []; hem = []; bump = []
        ks = s.keys + [(s.keys[0][0] + 360, s.keys[0][1])]
        for (a0, z0), (a1, z1) in zip(ks, ks[1:]):
            m = max(2, round((a1 - a0) / per))
            for i in range(m):
                u = i / m
                left = 180 < (a0 % 360) < 360
                # each lock is a leaf: full on its outer edge, straighter on the inner one
                e = u ** (.62 if not left else .85) if z1 < z0 else 1 - (1 - u) ** (.62 if left else .85)
                ang.append(math.radians(a0 + (a1 - a0) * u)); hem.append(z0 + (z1 - z0) * e)
                bump.append((u if z1 < z0 else 1 - u) ** .6 if abs(z1 - z0) > 6 else .5)
        out = []
        # even steps along the arc from the crown to the hem
        for t in np.linspace(0, 1, nt):
            row = []
            for a, h, b in zip(ang, hem, bump):
                th = t * (math.pi / 2 + (s.zc - h) / 118)
                z = s.zc + (s.top - s.zc) * math.cos(th) if th < math.pi / 2 else s.zc - 118 * (th - math.pi / 2)
                if h > s.zc: z = s.top - (s.top - h) * (1 - math.cos(t * math.pi / 2)) / 1
                k = np.clip((t - .35) / .65, 0, 1) ** 1.3
                row.append(s.point(a + s.sweep(a) * b * b * k, z, s.puff * (b - .35) * k))
            out.append(row)
        base = np.array(out)
        rim = []
        for d, up in ((inner * .55, -1), (inner, 3), (inner + 2, 26)):
            row = []
            for a, h, b in zip(ang, hem, bump):
                row.append(s.point(a + s.sweep(a) * b * b, h + up, s.puff * (b - .35) - d))
            rim.append(row)
        o = obj(name, *grid(np.vstack([base[1:], rim]), True, True, True), mat, 50)
        return o

front = [(-20, 524), (-9, 472), (-3, 482), (11, 458), (17, 520), (33, 474), (47, 508), (59, 458), (64, 466), (80, 416), (92, 450),
         (103, 478), (113, 466), (125, 436), (134, 456), (149, 428), (157, 446), (178, 456), (196, 424), (207, 450),
         (226, 432), (238, 460), (247, 464), (257, 478), (268, 450), (280, 416), (296, 466), (301, 458), (313, 508), (326, 472)]
hair = Shell(488, 614, 127, 135, 122, 13, front, .1, 80, 9, flares=((104, 8.5, 23), (256, 8.5, 23), (178, 11, 14)), pulls=((76, 22, .2), (284, 22, .2), (0, 40, .05)), hook=4.5)
hairO = hair.build('Hair', 'Hair')
back = [(-90, 500), (-60, 540), (0, 545), (60, 540), (90, 500), (108, 418), (118, 404), (126, 412), (138, 388), (148, 398), (162, 378), (172, 388),
        (188, 378), (199, 390), (212, 386), (222, 398), (234, 404), (242, 414), (252, 418)]
nape = Shell(488, 600, 118, 112, 117, 13, back, .36, 105, 2)
nape.build('HairBack', 'HairBack', 9, 7, 7)

def horn(name, pts, mat='Hair', seg=8, up=(0, 1, 0)):
    return obj(name, *grid(tube(pts, seg, 3, up)), mat, 60)
horn('Tuft_1', [(52, 74, 584, 20, 15), (51, 72, 603, 15, 12), (42, 64, 618, 9, 8), (22, 50, 630, .6, .6)])
horn('Tuft_2', [(54, 78, 582, 19, 15), (64, 86, 599, 13, 12), (78, 96, 604, 8, 8), (95, 108, 597, .6, .6)])
horn('Flick_Top', [(-62, -40, 564, 34, 26), (-84, -56, 574, 23, 20), (-102, -68, 577, 11, 11), (-116, -80, 588, .6, .6)])
HR = bvh(hairO)
def on_hair(a, z, lift):
    d = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); c = Vector((0, 13, z))
    h = HR.ray_cast(c + d * 300, -d)
    return tuple(h[0] + d * lift)
for i, (a, z, ra, rz) in enumerate([(-13, 538, 4.2, 12), (-5, 539, 2.4, 7), (2, 540, 1.3, 3.5), (-54, 545, 8, 10), (-40, 541, 2.6, 5), (55, 545, 7, 10), (42, 541, 2.2, 5), (31, 539, 1.6, 3.5),
        (84, 540, 4.2, 11), (93, 541, 2.2, 6), (128, 541, 2.4, 6), (142, 546, 7, 11), (-140, 546, 7, 11), (-126, 541, 2.4, 6), (-95, 540, 4, 11), (-86, 541, 2.2, 6), (160, 541, 1.6, 4)]):
    patch('Shine_%d' % i, 'HairShine', a, z, ra, rz, 1.2, 10, 1, place=on_hair)

# strands: painted lines going up from the notches
for i, l in enumerate([[(-20, 524, 1.5), (-20, 540, 1.3), (-17, 556, .3)], [(17, 520, 1.5), (18, 536, 1.2), (17, 550, .3)], [(-8, 572, .3), (-10, 585, 1.2), (-4, 597, .3)],
        [(47, 510, 1.5), (48, 522, 1.2), (45, 536, .3)], [(313, 510, 1.5), (312, 522, 1.2), (315, 536, .3)], [(64, 468, 1.4), (66, 482, 1.2), (63, 498, .3)], [(296, 468, 1.4), (294, 482, 1.2), (297, 498, .3)],
        [(134, 456, 1.4), (133, 470, 1.1), (129, 484, .3)], [(157, 446, 1.3), (157, 462, 1.1), (160, 478, .3)], [(207, 450, 1.3), (206, 466, 1.1), (202, 480, .3)], [(238, 460, 1.4), (238, 474, 1.1), (242, 486, .3)]]):
    def deg(a, z, lift): return on_hair(a / 2.2, z, lift)
    stroke('Strand_%d' % i, 'Line', [(((a + 180) % 360 - 180) * 2.2, z, t * .75) for a, z, t in l], 1.0, place=deg)

# ---------------------------------------------------------------- body
obj('Neck', *grid(rings([(320, 0, 34, -28, 36, 2), (350, 0, 32, -26, 34, 2), (380, 0, 34, -28, 36, 2)], 16, 1)), 'Skin')
TUNIC = [(352, 0, 34, -28, 38, 2), (345, 0, 54, -40, 52, 2.1), (330, 0, 72, -52, 63, 2.2), (308, 0, 79, -60, 69, 2.3), (270, 0, 82, -68, 73, 2.3),
         (225, 0, 88, -78, 79, 2.3), (180, 0, 97, -87, 86, 2.3), (150, 0, 103, -92, 91, 2.3)]
r = rings(TUNIC, 28, 1)
tunic = obj('Tunic', *grid(r + rings([(147, 0, 101, -90, 89, 2.3), (147, 0, 95, -84, 83, 2.3)], 28, 1), True, True, False), 'Tunic')
obj('TunicIn', *grid(rings([(147, 0, 95, -84, 83, 2.3), (165, 0, 88, -78, 77, 2.3)], 28, 1), True, False, True), 'TunicIn', recalc=True)
TB = bvh(tunic)
A = np.array([-.607, 0, -.795])
def arm(t, y): p = np.array([58, 0, 308.]) + np.array([.607, 0, -.795]) * t; return (p[0], y, p[2])
sl = [(*arm(0, 8), 26, 28), (*arm(26, 9), 31, 31), (*arm(60, 11), 33, 34), (*arm(92, 13), 35, 38), (*arm(119, 14), 37, 42)]
o = obj('Sleeve_L', *grid(tube(sl, 16, 2) + tube([(*arm(121.5, 14), 35, 40), (*arm(121, 14), 31, 36)], 16, 1), True, True, False), 'Tunic'); mirror(o)
o = obj('SleeveIn_L', *grid(tube([(*arm(121, 14), 31, 36), (*arm(100, 14), 27, 31)], 16, 1), True, False, True), 'TunicIn'); mirror(o)
o = obj('Arm_L', *grid(tube([(*arm(80, 13), 14, 14), (*arm(136, 13), 14, 14)], 10, 1)), 'Skin'); mirror(o)
hand = grid(tube([(*arm(112, 13), 11, 13), (134, 13, 208, 13, 16), (138, 13, 196, 16, 19), (139, 12, 183, 14.5, 17), (138, 11, 173, 9, 11), (137, 11, 169, .6, .6)], 12, 2))
o = obj('Hand_L', *hand, 'Skin', 180); mirror(o)
o = obj('Thumb_L', *grid(tube([(130, 2, 206, 7, 8), (123, -2, 195, 7.5, 8), (118, -5, 183, 6.3, 7), (116, -6, 176, .6, .6)], 8, 2)), 'Skin', 180); mirror(o)

# shorts, legs, boots
obj('Shorts', *grid(rings([(170, 0, 78, -58, 60, 2.4), (150, 0, 90, -62, 62, 2.6), (134, 0, 93, -61, 61, 2.7), (128, 0, 88, -52, 52, 2.6)], 24, 1)), 'Shorts')
sh = [(150, 46, 41, -52, 54, 2.5), (130, 48, 45, -58, 59, 2.6), (108, 49.5, 46, -59, 60, 2.6), (106, 49.5, 44, -57, 58, 2.6), (109, 49.5, 38, -51, 52, 2.6), (122, 48, 30, -40, 42, 2.6)]
o = obj('ShortsLeg_L', *grid(rings(sh, 20, 1)), 'Shorts'); mirror(o)
o = obj('Leg_L', *grid(rings([(135, 47, 25, -16, 34, 2), (100, 47, 24.5, -15, 33, 2), (62, 47, 23.5, -14, 32, 2)], 14, 2)), 'Skin'); mirror(o)
bt = [(68, 47, 25, -15.5, 33.5, 2), (78, 47, 26.5, -17, 36, 2), (80, 47, 30, -20, 39, 2), (76, 47.5, 32, -22, 41, 2), (69, 48, 29.5, -20, 39, 2), (50, 48.5, 28.5, -20, 39, 2),
      (42, 49, 29, -23, 40, 2.1), (33, 51, 32, -41, 42, 2.2), (25, 52.5, 35, -47, 43, 2.2), (15, 53, 36.5, -51, 44, 2.3), (7, 53, 36.5, -50, 45, 2.3), (6, 53, 34, -47, 43, 2.3)]
o = obj('Boot_L', *grid(rings(bt, 18, 1)), 'Boots'); mirror(o)
o = obj('Sole_L', *grid(rings([(8, 53, 34, -47, 43, 2.3), (8, 53, 38.5, -52, 47, 2.3), (1, 53, 38, -51.5, 46.5, 2.3), (0, 53, 36, -49, 44, 2.3)], 18, 1)), 'Sole', 40); mirror(o)

# scarf: two wraps that cross at the front, and a tail
def wrap(name, z, rx, rf, rb, cy, sr, sz, tilt, sag, seg=30, ns=10, fold=2.2, ph=0.):
    rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; d, c = math.sin(a), math.cos(a)
        ry = rf if c > 0 else rb; row = []
        for j in range(ns):
            b = 2 * math.pi * j / ns
            q = fold * math.sin(3 * b + 2 * math.sin(a * 2 + ph) + ph)
            o = (sr + q) * math.cos(b); u = (sz + q) * math.sin(b)
            row.append((d * (rx + o), cy - c * (ry + o), z + u + tilt * d - sag * max(0, c) ** 2 - .22 * o))
        rows.append(row)
    rows = np.array(rows); v = rows.reshape(-1, 3); n = ns
    f = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % seg) * n + (j + 1) % n, ((i + 1) % seg) * n + j) for i in range(seg) for j in range(n)]
    return obj(name, v, f, 'Scarf', 70)
wrap('Scarf_Low', 338, 62, 50, 54, 4, 23, 23, -8, 11, fold=3)
wrap('Scarf_Top', 352, 60, 50, 54, 5, 20, 19, 14, 4, ph=1.7, fold=2.8)
SC = [bvh(bpy.data.objects[n]) for n in ('Scarf_Low', 'Scarf_Top')]
def on_scarf(a, z, lift):
    a = a / 1.4; d = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); c = Vector((0, 4, z))
    hs = [h[0] for h in (t.ray_cast(c + d * 300, -d) for t in SC) if h[0] is not None]
    return tuple(max(hs, key=lambda p: (p - c).dot(d)) + d * lift)
for i, l in enumerate([[(-62, 352, .3), (-40, 341, 1.4), (-12, 331, 1.2), (6, 329, .3)], [(-52, 332, .3), (-38, 323, 1.2), (-24, 319, .3)], [(28, 336, .3), (14, 328, 1.3), (-2, 323, .3)],
        [(70, 334, .3), (92, 326, 1.2), (112, 325, .3)], [(-104, 350, .3), (-84, 343, 1.2), (-70, 334, .3)], [(-100, 326, .3), (-118, 332, 1.2), (-136, 332, .3)], [(150, 356, .3), (170, 350, 1.3), (190, 350, .3)], [(205, 336, .3), (185, 332, 1.2), (168, 336, .3)]]):
    stroke('ScarfFold_%d' % i, 'Line', [(a * 1.4, z, t) for a, z, t in l], 1.0, 4, place=on_scarf)
rows = []
for z, x0, x1, th in spline([(338, 24, 52, 6), (322, 20, 56, 7), (300, 17, 58, 7), (270, 15, 61, 6), (240, 14, 64, 6), (227, 13, 66, 5.5)], 2):
    row = []; m = 7
    for side in (1, 0):
        for j in range(m):
            u = j / (m - 1); u = u if side else 1 - u
            x = x0 + (x1 - x0) * u
            zz = z - (3.5 * math.sin(u * 9) if z < 262 else 0) * (262 - z) / 35
            h = TB.ray_cast(Vector((x, -300, zz)), Vector((0, 1, 0)))[0]
            rip = 1.8 * math.cos(u * 4 * math.pi)
            row.append((x, h.y - 2 - (th + rip if side else 0) + max(0, z - 318) * 1.2, zz))
    rows.append(row)
obj('Scarf_Tail', *grid(rows), 'Scarf', 50)

# backpack
def box(name, mat, keys, seg=20, n=1, sharp=50): return obj(name, *grid(rings(keys, seg, n)), mat, sharp)
box('Bag', 'Bag', [(190, 0, 48, 84, 122, 3), (193, 0, 58, 76, 131, 3.6), (205, 0, 64, 72, 137, 4), (250, 0, 62, 70, 137, 4), (295, 0, 54, 68, 133, 3.6), (314, 0, 47, 70, 126, 3.2), (321, 0, 34, 80, 115, 3)])
box('BagPocket', 'Bag', [(204, 0, 36, 128, 144, 3.5), (207, 0, 42, 126, 149, 4), (232, 0, 42, 126, 150, 4), (236, 0, 38, 128, 146, 4)])
box('BagPocketLid', 'BagFlap', [(229, 0, 43, 126, 152, 4), (231, 0, 45, 126, 154, 4), (242, 0, 45, 126, 152, 4), (249, 0, 41, 126, 142, 4)])
o = box('BagSide_L', 'Bag', [(203, 64, 11, 86, 118, 3), (206, 65, 15, 82, 122, 3.4), (236, 64, 15, 82, 122, 3.4), (240, 63, 12, 85, 119, 3)], 20); mirror(o)
o = box('BagSideLid_L', 'BagFlap', [(234, 63, 16, 81, 123, 3.4), (236, 63, 18, 79, 125, 3.4), (245, 62, 17, 80, 124, 3.4), (252, 59, 11, 86, 118, 3)], 20); mirror(o)
path = spline([(74, 314, 43), (84, 325, 45), (106, 329, 47), (128, 321, 49), (139, 303, 50.5), (143, 284, 51), (143.5, 270, 47), (143, 262, 36)], 2)
rows = []
for i, (y, z, w) in enumerate(path):
    t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]; q = np.array([-t[1], t[0]]); q /= -np.linalg.norm(q)
    row = []
    for side in (1, 0):
        for j in range(7):
            u = -1 + j / 3; u = u if side else -u
            e = 1 - .9 * abs(u) ** 6
            row.append((u * w, y + q[0] * (6 * e if side else -1), z + q[1] * (6 * e if side else -1)))
    rows.append(row)
obj('BagFlap', *grid(rows), 'BagFlap', 50)
box('Buckle', 'Buckle', [(250, 0, 7, 140, 152, 4), (252, 0, 8.5, 140, 154, 4), (274, 0, 8.5, 141, 154, 4), (276, 0, 7, 142, 152, 4)], 16, 1)
hd = [(s * 17 * math.cos(b), 92, 322 + 21 * math.sin(b), 4.5, 4.5) for s in (1,) for b in np.linspace(0, math.pi, 7)]
obj('BagHandle', *grid(tube(hd, 8, 2)), 'Strap')
# straps follow the tunic: over the shoulder, down the front, under the arm to the bag
st = spline([(44, 72, 305), (56, 45, 338), (62, 5, 345), (64, -36, 328), (70, -56, 292), (80, -48, 254), (88, -10, 236), (86, 36, 222), (66, 78, 212)], 3)
rows = []
pts = [TB.find_nearest(Vector(p)) for p in st]
for i, (p, nrm, _, _) in enumerate(pts):
    t = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized(); s = t.cross(nrm).normalized()
    rows.append([p + s * w + nrm * h for w, h in ((-9, -2), (-8, 5), (8, 5), (9, -2))])
o = obj('Strap_L', *grid([[tuple(v) for v in r] for r in rows]), 'Strap', 50); mirror(o)

# ---------------------------------------------------------------- expressions
def eye_line(x, z, bend):
    """A shut eye: the lash bends to an arc through the middle, the rest folds up behind it."""
    u = (abs(x) - 56.5) / 23
    return u, 428 + bend * (1 - u * u)

def closed(name, x, z, lift, bend):
    u, line = eye_line(x, z, bend)
    if name.startswith('Lash'): return x, line + (math.hypot(u, (z - 437) / 24.5) - 1) * 24, lift
    return x, line, lift - .4

EYES = ('EyeWhite', 'Iris', 'IrisLow', 'EyeLight', 'Lash')
def blink(name, x, z, lift):
    return closed(name, x, z, lift, -5) if name.startswith(EYES) else (x, z, lift)

def happy(name, x, z, lift):
    if name.startswith(EYES): return closed(name, x, z, lift, 9)
    if name.startswith('Brow'): return x, z + 4, lift
    if name.startswith('Mouth_'): return x * .95, 391 + (z - 389) * .4, lift + .8
    if name == 'MouthOpen':
        u, v = x / 8, (z - 384) / 6
        return 15 * u, 390 + (13 * v if v < 0 else v), .9
    if name == 'Tongue': return x * 1.7, 381 + (z - 380) * 1.1, 1.4
    return x, z, lift

def surprise(name, x, z, lift):
    s = math.copysign(1, x)
    if name.startswith('Brow'): return x, z + 6, lift
    if name.startswith(('Iris', 'EyeLight')): return s * 54 + (x - s * 54) * .82, 437 + (z - 437) * .82, lift
    if name.startswith('Mouth_'): return x * .1, 386, -3
    if name == 'MouthOpen': return x * .85, 385 + (z - 384) * 1.3, .9
    return x, z, lift

# ---------------------------------------------------------------- bones
# name: parent, joint. Every bone points up, so in each one x turns forward and back, y is
# the yaw and z leans to the side.
BONES = dict(root=(None, (0, 0, 0)), hips=('root', (0, 5, 145)), spine=('hips', (0, 8, 215)), head=('spine', (0, 12, 362)),
             bag=('spine', (0, 72, 300)), tail1=('spine', (38, -58, 316)), tail2=('tail1', (38, -70, 272)))
for s, S in ((-1, 'R'), (1, 'L')):
    BONES['arm_' + S] = ('spine', (s * 62, 8, 303))
    BONES['fore_' + S] = ('arm_' + S, (s * 101, 12, 252))
    BONES['leg_' + S] = ('hips', (s * 47, 9, 138))
    BONES['shin_' + S] = ('leg_' + S, (s * 47, 9, 88))
    BONES['foot_' + S] = ('shin_' + S, (s * 48, 12, 26))

def ramp(v, a, b):
    t = min(1, max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t)

def weights(name, x, y, z):
    base, S = name.split('_')[0], 'L' if x > 0 else 'R'
    if base in ('Head', 'Ear', 'EarIn', 'Hair', 'HairBack', 'Tuft', 'Flick', 'Shine', 'Strand') or name in PAINTED: return dict(head=1)
    if base == 'Neck': k = ramp(z, 335, 365); return dict(head=k, spine=1 - k)
    if name == 'Scarf_Tail':
        a, b = ramp(320 - z, 0, 22), ramp(288 - z, 0, 32); return dict(spine=1 - a, tail1=a * (1 - b), tail2=a * b)
    if name.startswith('Scarf'): k = .35 * ramp(z, 335, 370); return dict(head=k, spine=1 - k)
    if base in ('Bag', 'BagPocket', 'BagPocketLid', 'BagSide', 'BagSideLid', 'BagFlap', 'BagHandle', 'Buckle'): return dict(bag=1)
    if base in ('Sleeve', 'SleeveIn', 'Arm', 'Hand', 'Thumb'):
        t = (abs(x) - 58) * .607 + (308 - z) * .795   # how far down the arm
        a, b = ramp(t, -14, 26), ramp(t, 50, 92)
        if base in ('Hand', 'Thumb'): a = b = 1
        return {'spine': 1 - a, 'arm_' + S: a * (1 - b), 'fore_' + S: a * b}
    if base in ('Tunic', 'TunicIn', 'Strap'):
        k = ramp(z, 170, 260); d = 0 if base == 'Strap' else .3 * ramp(200 - z, 0, 50) * ramp(abs(x), 0, 45)
        return {'spine': k * (1 - d), 'hips': (1 - k) * (1 - d), 'leg_' + S: d}
    if base == 'Shorts': return dict(hips=1)
    if base == 'ShortsLeg': k = ramp(148 - z, 0, 30); return {'hips': 1 - k, 'leg_' + S: k}
    if base == 'Leg': k = ramp(100 - z, 0, 22); return {'leg_' + S: 1 - k, 'shin_' + S: k}
    if base in ('Boot', 'Sole'): k = ramp(46 - z, 0, 30); return {'shin_' + S: 1 - k, 'foot_' + S: k}
    raise KeyError(name)

def select(objs, active):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = active

arm = bpy.data.objects.new('Rig', bpy.data.armatures.new('Rig'))
bpy.context.scene.collection.objects.link(arm)
select([arm], arm); bpy.ops.object.mode_set(mode='EDIT')
for n, (parent, at) in BONES.items():
    b = arm.data.edit_bones.new(n); b.head = Vector(at) * UNIT; b.tail = b.head + Vector((0, 0, .06)); b.roll = 0
    if parent: b.parent = arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')

def group(name, objs):
    """Weigh the parts, join them and hang them on the bones."""
    for o in objs:
        for v in o.data.vertices:
            for bone, w in weights(o.name, *v.co).items():
                if w > .001: (o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)).add([v.index], w, 'REPLACE')
    select(objs, objs[0]); bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = name
    return o

parts = [o for o in bpy.context.scene.objects if o.type == 'MESH']
face = sorted((o for o in parts if o.name in PAINTED), key=lambda o: o.name)
for o in face:
    o.shape_key_add(name='Basis', from_mix=False)
    for n, f in (('Blink', blink), ('Happy', happy), ('Surprise', surprise)):
        k = o.shape_key_add(name=n, from_mix=False)
        for i, (x, z, lift) in enumerate(PAINTED[o.name]):
            k.data[i].co = on_face(*f(o.name, x, z, lift))
for o in parts:
    o.data.calc_loop_triangles()
print('PARTS', sorted(((len(o.data.loop_triangles), o.name) for o in parts), reverse=True)[:14])
body = [o for o in parts if o.name not in PAINTED]
meshes = [group('Hero', body), group('Paint', face)]
for o in meshes:
    m = Matrix.Scale(UNIT, 4)
    o.data.transform(m, shape_keys=True)
    o.parent = arm
    mod = o.modifiers.new('Rig', 'ARMATURE'); mod.object = arm
    o.data.calc_loop_triangles()
print('TRIS', sum(len(o.data.loop_triangles) for o in meshes))

# ---------------------------------------------------------------- clips
FPS = 30
bpy.context.scene.render.fps = FPS
for b in arm.pose.bones: b.rotation_mode = 'XYZ'

def sides(left, right=None):
    """The same turn on both sides (mirrored), or one each."""
    x, y, z = right or left
    return left, (x, -y, -z)

def clip(name, secs, pose, step=2):
    """pose(p) for p in 0..1 gives {bone: (x y z degrees)}, "up" the hips' height in pixels."""
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data_create(); arm.animation_data.action = act
    n = round(secs * FPS)
    for f in sorted({*range(0, n, step), n}):
        p = pose(f / n)
        for b in arm.pose.bones:
            t = p.get(b.name, (0, 0, 0)); side = b.name[-2:]
            if not isinstance(t[0], (int, float)): t = t[0]
            b.rotation_euler = [math.radians(a) for a in t]
            b.keyframe_insert('rotation_euler', frame=f)
        h = arm.pose.bones['hips']; h.location = (0, p.get('up', 0) * UNIT, 0)
        h.keyframe_insert('location', frame=f)
    arm.animation_data.action = None

def both(p, name, left, right=None):
    p[name + '_L'], p[name + '_R'] = sides(left, right)

def tau(p): return 2 * math.pi * p
S1 = lambda p: math.sin(tau(p))
C1 = lambda p: math.cos(tau(p))

def idle(p):
    b = S1(p); o = dict(spine=(1.2 * b, 0, 0), head=(-1.5 * S1(p - .1), 0, 1.5 * S1(p)), tail1=(-3 - 3 * S1(p - .2), 0, 2 * b), tail2=(-3 - 4 * S1(p - .35), 0, 0), bag=(.8 * b, 0, 0))
    both(o, 'arm', (-2, 0, -13 + 2 * b)); both(o, 'fore', (-10 - 2 * b, 0, -4)); return o

def stride(leg, knee, arms, elbow, lean, bob, flap):
    def pose(p):
        s, c = S1(p), C1(p)
        o = dict(up=bob * (1 - math.cos(2 * tau(p))) / 2, hips=(lean * .4, 6 * s, 0), spine=(lean * .6, -13 * s, 0),
                 head=(-lean * .8, 7 * s, 0), bag=(3 * math.cos(2 * tau(p) - .8), 0, 2 * s),
                 tail1=(-flap - flap * .5 * math.sin(2 * tau(p)), 0, 6 * s), tail2=(-flap * .6 - flap * .8 * math.sin(2 * tau(p) - 1.2), 0, 8 * S1(p - .1)))
        both(o, 'leg', (-leg * s - leg * .15, 0, 0), (leg * s - leg * .15, 0, 0))
        both(o, 'shin', (knee * .15 + knee * max(0, c) ** 1.2, 0, 0), (knee * .15 + knee * max(0, -c) ** 1.2, 0, 0))
        both(o, 'foot', (14 * -s, 0, 0), (14 * s, 0, 0))
        both(o, 'arm', (arms * s, 0, -8), (-arms * s, 0, -8))
        both(o, 'fore', (-elbow - elbow * .3 * -s, 0, 0), (-elbow - elbow * .3 * s, 0, 0))
        return o
    return pose

def jump(p):
    k = ramp(p, 0, .7)
    o = dict(spine=(6 - 12 * k, 0, 0), head=(-4 - 6 * k, 0, 0), tail1=(-8 + 4 * k, 0, 0), tail2=(-6, 0, 0), bag=(-6 * k, 0, 0), up=-14 * (1 - k))
    both(o, 'arm', (-30 * k, 0, -10 + 55 * k)); both(o, 'fore', (-25 - 15 * k, 0, 10 * k))
    both(o, 'leg', (-30 - 25 * k, 0, 4), (-30 + 50 * k, 0, 4)); both(o, 'shin', (50 + 25 * k, 0, 0), (50 - 15 * k, 0, 0)); both(o, 'foot', (-20 + 40 * k, 0, 0))
    return o

def fall(p):
    s = S1(p)
    o = dict(spine=(8, 0, 0), head=(6, 0, 0), tail1=(-95 + 8 * s, 0, 8 * C1(p)), tail2=(-35 + 14 * S1(p - .2), 0, 0), bag=(8 + 2 * s, 0, 0))
    both(o, 'arm', (-10, 0, 62 + 7 * s)); both(o, 'fore', (-12, 0, 14 + 8 * s))
    both(o, 'leg', (-28 + 5 * s, 0, 6), (6 - 5 * s, 0, 6)); both(o, 'shin', (38, 0, 0), (28, 0, 0)); both(o, 'foot', (18, 0, 0))
    return o

def land(p):
    k = (1 - ramp(p, .15, 1))
    o = dict(up=-26 * k, spine=(16 * k, 0, 0), head=(-6 * k, 0, 0), tail1=(-30 * k - 3, 0, 0), tail2=(-20 * k - 3, 0, 0), bag=(-5 * k, 0, 0))
    both(o, 'arm', (-8 * k, 0, -13 + 40 * k)); both(o, 'fore', (-10 - 10 * k, 0, 0))
    both(o, 'leg', (-50 * k, 0, 5 * k)); both(o, 'shin', (88 * k, 0, 0)); both(o, 'foot', (-38 * k, 0, 0))
    return o

def cheer(p):
    s = max(0, S1(p)); c = max(0, -S1(p))
    o = dict(up=34 * s - 10 * c, spine=(-4 * s + 5 * c, 0, 0), head=(-8, 0, 4 * C1(p)), tail1=(-10 - 25 * s, 0, 0), tail2=(-10 - 15 * s, 0, 0), bag=(5 * s, 0, 0))
    both(o, 'arm', (-15, 0, 88 + 14 * s)); both(o, 'fore', (0, 0, 18 + 10 * s))
    both(o, 'leg', (-8 * s - 20 * c, 0, 8 * s)); both(o, 'shin', (30 * s + 38 * c, 0, 0)); both(o, 'foot', (20 * s - 18 * c, 0, 0))
    return o

clip('Idle', 2.4, idle, 4)
clip('Walk', .8, stride(26, 36, 24, 22, 3, 3, 5))
clip('Run', .5, stride(42, 72, 44, 55, 13, 6, 14), 1)
clip('Jump', .3, jump, 1)
clip('Fall', .5, fall, 1)
clip('Land', .3, land, 1)
clip('Cheer', .7, cheer, 1)
for b in arm.pose.bones: b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)

bpy.ops.export_scene.gltf(filepath=args[0], export_format='GLB', export_animations=True, export_animation_mode='ACTIONS',
                          export_morph=True, export_morph_normal=False, export_try_sparse_sk=False, export_texcoords=False, export_materials='EXPORT')
if len(args) > 1: bpy.ops.wm.save_as_mainfile(filepath=args[1])
