#!/usr/bin/env python3
"""Make Celmere's animation file: a few clips of an animation library, as one .glb.

    python3 tools/celmere_moves.py AnimationLibrary_Godot_Standard.gltf celmere/assets/moves.glb

The avatar has no clips of its own; the game plays these on her with the vrm
package's vrm-retarget (by humanoid bone). This keeps the skeleton, the clips
named in CLIPS and nothing else: no mannequin mesh, so the file is small.

Clips: Quaternius' Universal Animation Library (standard, free version), CC0:
https://quaternius.com, as kept at
https://github.com/J-Ponzo/gltf-universal-animation-library
"""

import json
import os
import struct
import sys

CLIPS = ["A_TPose", "Idle_Loop", "Idle_Talking_Loop", "Dance_Loop", "Walk_Loop", "Spell_Simple_Shoot"]


def main(src, dst):
    j = json.load(open(src))
    blob = open(os.path.join(os.path.dirname(src), j["buffers"][0]["uri"]), "rb").read()
    out = bytearray()
    views, accessors, acc_new = [], [], {}

    def accessor(i):
        if i not in acc_new:
            a = dict(j["accessors"][i])
            v = j["bufferViews"][a["bufferView"]]
            at = v.get("byteOffset", 0)
            while len(out) % 4:
                out.append(0)
            views.append({"buffer": 0, "byteOffset": len(out), "byteLength": v["byteLength"]})
            out.extend(blob[at:at + v["byteLength"]])
            a["bufferView"] = len(views) - 1
            accessors.append(a)
            acc_new[i] = len(accessors) - 1
        return acc_new[i]

    anims = []
    for a in j["animations"]:
        if a["name"] not in CLIPS:
            continue
        samplers = [dict(s, input=accessor(s["input"]), output=accessor(s["output"])) for s in a["samplers"]]
        anims.append({"name": a["name"], "samplers": samplers, "channels": a["channels"]})
    missing = set(CLIPS) - {a["name"] for a in anims}
    if missing:
        sys.exit(f"no clips {sorted(missing)} in {src}")
    nodes = [{k: v for k, v in n.items() if k not in ("mesh", "skin")} for n in j["nodes"]]
    out_j = {
        "asset": {"version": "2.0", "generator": "celmere_moves.py from " + j["asset"].get("generator", "")},
        "scene": 0, "scenes": j["scenes"], "nodes": nodes, "animations": anims,
        "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(out)}],
    }
    js = json.dumps(out_j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    body = bytes(out) + b"\0" * (-len(out) % 4)
    with open(dst, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(body)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(body), 0x004E4942) + body)
    print(f"{dst}: {28 + len(js) + len(body)} bytes, {len(anims)} clips")


if __name__ == "__main__":
    main(*sys.argv[1:3])
