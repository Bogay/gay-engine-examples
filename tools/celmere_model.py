#!/usr/bin/env python3
"""Turn a VRoid VRM 0.x file into Celmere's model.

    python3 tools/celmere_model.py Sendagaya_Shibu.vrm celmere/assets/shibu.glb

A VRM 0.x file is a glTF binary, and GAY Engine reads it as one. This keeps
what the engine draws and drops the rest, so the file is small enough to keep
in the repository:

- Only the materials' base colour images stay, each shrunk to at most 512
  pixels a side (the engine packs a model's images into one 2048 atlas, 512 a
  slot for this many, so nothing it draws is lost). Normal maps, matcaps,
  emission and the thumbnail go.
- The face's morph target names move from the primitive's extras (where
  VRoid writes them) to the mesh's, where the engine reads them, without the
  "Face.M_F00_000_00_" prefix: Fcl_ALL_Joy, Fcl_EYE_Close, Fcl_MTH_A, ...
- The VRM extension stays, for the vrm package: humanoid bones, expressions,
  spring bones, look-at, MToon settings and the meta (the licence: CC0 for
  this sample). Only its pointers to dropped images go.

Model: "Sendagaya Shibu" (VRoid Project, pixiv), a beta sample avatar, CC0:
https://github.com/madjin/vrm-samples/blob/master/vroid/beta/Sendagaya_Shibu.vrm
"""

import io
import json
import struct
import sys

from PIL import Image

MAX_SIDE = 512


def main(src, dst):
    b = open(src, "rb").read()
    jlen = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + jlen])
    blob = b[20 + jlen + 8:]

    def view_bytes(i):
        v = j["bufferViews"][i]
        at = v.get("byteOffset", 0)
        return blob[at:at + v["byteLength"]]

    # Images a material colours with.
    base_tex = {m["pbrMetallicRoughness"]["baseColorTexture"]["index"]
                for m in j["materials"] if "baseColorTexture" in m.get("pbrMetallicRoughness", {})}
    keep_img = sorted({j["textures"][t]["source"] for t in base_tex})
    img_new = {old: k for k, old in enumerate(keep_img)}
    tex_new = {old: k for k, old in enumerate(sorted(base_tex))}

    out = bytearray()
    views = []

    def add(data):
        while len(out) % 4:
            out.append(0)
        views.append({"buffer": 0, "byteOffset": len(out), "byteLength": len(data)})
        out.extend(data)
        return len(views) - 1

    # Every buffer view an accessor uses, in order (geometry, skins, morphs).
    view_new = {}
    for a in j["accessors"]:
        v = a.get("bufferView")
        if v is not None and v not in view_new:
            view_new[v] = add(view_bytes(v))
            for k in ("byteStride", "target"):
                if k in j["bufferViews"][v]:
                    views[-1][k] = j["bufferViews"][v][k]
    for a in j["accessors"]:
        if "bufferView" in a:
            a["bufferView"] = view_new[a["bufferView"]]

    images = []
    for old in keep_img:
        im = j["images"][old]
        pic = Image.open(io.BytesIO(view_bytes(im["bufferView"]))).convert("RGBA")
        if max(pic.size) > MAX_SIDE:
            s = MAX_SIDE / max(pic.size)
            pic = pic.resize((max(1, round(pic.width * s)), max(1, round(pic.height * s))), Image.LANCZOS)
        png = io.BytesIO()
        pic.save(png, "PNG", optimize=True)
        images.append({"name": im.get("name", ""), "mimeType": "image/png", "bufferView": add(png.getvalue())})
    j["images"] = images
    j["textures"] = [{"sampler": 0, "source": img_new[j["textures"][t]["source"]]} for t in sorted(base_tex)]
    j["samplers"] = [{"magFilter": 9729, "minFilter": 9729, "wrapS": 10497, "wrapT": 10497}]
    for m in j["materials"]:
        pbr = m.get("pbrMetallicRoughness", {})
        if "baseColorTexture" in pbr:
            pbr["baseColorTexture"] = {"index": tex_new[pbr["baseColorTexture"]["index"]]}
        for k in ("normalTexture", "emissiveTexture", "occlusionTexture", "extensions"):
            m.pop(k, None)

    for mesh in j["meshes"]:
        names = (mesh["primitives"][0].get("extras") or {}).get("targetNames")
        if names:
            mesh.setdefault("extras", {})["targetNames"] = [n.split("_00_", 1)[-1] for n in names]

    # The VRM extension stays (the vrm package reads its humanoid bones,
    # expressions, spring bones, look-at and MToon settings), less what
    # points at images that are gone.
    vrm = j["extensions"]["VRM"]
    vrm["meta"].pop("texture", None)
    for m in vrm.get("materialProperties", []):
        m.pop("textureProperties", None)
    j["extensions"] = {"VRM": vrm}
    j["extensionsUsed"] = ["VRM"]
    j["bufferViews"] = views
    j["buffers"] = [{"byteLength": len(out)}]
    j["asset"]["generator"] = "celmere_model.py from " + j["asset"].get("generator", "VRoid")

    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    body = bytes(out) + b"\0" * (-len(out) % 4)
    with open(dst, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(body)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(body), 0x004E4942) + body)
    print(f"{dst}: {28 + len(js) + len(body)} bytes, {len(images)} images")


if __name__ == "__main__":
    main(*sys.argv[1:3])
