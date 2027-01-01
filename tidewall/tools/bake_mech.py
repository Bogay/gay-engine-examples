#!/usr/bin/env python3
"""Turn meshes of Strideyard's heavy box mech into assets/mech-<part>.glb, and those of mini_parts.ys, arm_parts.ys and wall_parts.ys.

bake_mech.py STATE.json ASSETS: STATE.json is a `gay shot --state` whose state holds `eff`, a list of
mesh-make effects (Strideyard's `build` of the mech's parts, or `mini-parts()` of mini_parts.ys put in its src/)."""
import json, struct, sys

NAMES = {'hull-box-rock': 'mech-hull', 'torso-box-rock': 'mech-torso', 'arm-up-rock': 'mech-arm', 'arm-cannon-rock': 'mech-cannon',
         'foot-heavy-rock': 'mech-foot', 'thigh-heavy-rock': 'mech-thigh', 'shin-heavy-rock': 'mech-shin',
         **{n: n for n in ('arm-quad', 'arm-heavy', 'arm-fire', 'arm-lance', 'arm-rail', 'arm-charge', 'arm-fast', 'mini-pod', 'mini-gun', 'mini-thigh', 'mini-shin', 'mini-foot', 'wall-run', 'wall-tower', 'wall-gun', 'wall-fort')}}


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def glb(e):
    n = len(e['positions']) // 3
    pos, nor, uv, col = e['positions'], e['normals'], e['uvs'], e['colors']
    # Vertices that agree in everything are one.
    seen, order, at = {}, [], []
    for i in range(n):
        k = (*[round(v, 4) for v in pos[i*3:i*3+3]], *[round(v, 3) for v in nor[i*3:i*3+3]],
             *[round(v, 3) for v in uv[i*2:i*2+2]], *[round(v, 3) for v in col[i*4:i*4+4]])
        if k not in seen:
            seen[k] = len(order)
            order.append(k)
        at.append(seen[k])
    idx = [at[i] for i in e['indices']]
    n = len(order)
    assert n < 65536
    p = b''.join(struct.pack('<3f', *k[:3]) for k in order)
    q = b''.join(struct.pack('<3f', *k[3:6]) for k in order)
    t = b''.join(struct.pack('<2f', *k[6:8]) for k in order)
    c = b''.join(struct.pack('<4B', *[round(255 * lin(v)) for v in k[8:11]], round(255 * k[11])) for k in order)
    i = struct.pack('<%dH' % len(idx), *idx)
    i += b'\0' * (-len(i) % 4)
    views, off = [], 0
    for b in (p, q, t, c, i):
        views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(b)})
        off += len(b)
    lo = [min(k[a] for k in order) for a in range(3)]
    hi = [max(k[a] for k in order) for a in range(3)]
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0}],
           'meshes': [{'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2, 'COLOR_0': 3}, 'indices': 4}]}],
           'buffers': [{'byteLength': off}], 'bufferViews': views,
           'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': n, 'type': 'VEC3', 'min': lo, 'max': hi},
                         {'bufferView': 1, 'componentType': 5126, 'count': n, 'type': 'VEC3'},
                         {'bufferView': 2, 'componentType': 5126, 'count': n, 'type': 'VEC2'},
                         {'bufferView': 3, 'componentType': 5121, 'normalized': True, 'count': n, 'type': 'VEC4'},
                         {'bufferView': 4, 'componentType': 5123, 'count': len(idx), 'type': 'SCALAR'}]}
    j = json.dumps(doc, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    body = p + q + t + c + i
    return struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(body)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(body), b'BIN\0') + body


state = json.load(open(sys.argv[1]))
state = state.get('state', state)
for e in state['eff']:
    if e.get('mesh-make') in NAMES:
        data = glb(e)
        open(f"{sys.argv[2]}/{NAMES[e['mesh-make']]}.glb", 'wb').write(data)
        print(NAMES[e['mesh-make']], len(e['indices']) // 3, 'triangles', len(data) // 1024, 'KB')
