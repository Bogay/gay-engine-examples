# Shader gallery: engine and defshader gaps

What the `shader-*` examples ran into in GAY Engine, with the workaround each uses. Found
while building them (2026-12-20); kept here so engine fixes can be picked from it.

## Pixel dither, Gooch

1. `clamp(v 0 1)` on a vec3 fails WGSL validation (scalar bounds aren't splatted);
   the draw falls back to the built-in shader. Workaround: `saturate(v)` or
   `clamp(v vec3(0 0 0) vec3(1 1 1))`. Fix idea: defshader splats scalar args of
   clamp/min/max/mix/step/smoothstep to the first arg's vector type. Small.
2. Text `size` with the built-in bitmap font is a scale multiplier (size 16 draws
   letters 128 px tall), but docs/drawing.md says "the font size in pixels ...
   default 16". Either the docs or the engine is wrong. Small.
3. Inverted-hull outlines on the built-in `cube` (and cylinder caps) split at hard
   edges because the hull is pushed along per-face normals (same as toon's
   "smoothed outline normals" follow-up). Known; no fix in this work.

## Kuwahara, Moebius, Hatch

4. `if(...)` nested inside another call's arguments in a defshader fails
   ("unsupported call in a shader - if"), e.g. `vec2(1 if((i < 3) 1 -1))`.
   Workaround: bind it first (`y =: if(...)`). Small.
5. No way to leave fog off one draw: a normals pass (`group` with `into`, unlit mesh
   shader writing world-normal) still gets the camera's fog, so far normals fade
   into the fog colour and show up as edges. Workaround: push the camera's fog out
   to 900-1000. Fix idea: `fog: false` on a mesh/group, or skip fog for unlit
   shader output. Small-medium.
6. A group drawn `into` an image also draws the camera's `sky` there, so a data
   pass (normals) holds sky colours where no mesh is. Workaround: read depth
   (= camera far on the sky) to mask it. Fix idea: `sky: false` on the group, or no
   sky in `into` images. Small.
7. docs/drawing.md's Post-processing section doesn't say that `sample(uv)` in a
   post reads linear light (only the Bloom part implies it). Stylized filters
   that judge tones need `pow(c 1/2.2)` first. Docs only.

## Watercolor, Hatch mesh

8. Asset images have no mipmaps (`mip_level_count: 1`), so a fine pattern read
   from far away (TAM hatching on the floor at a grazing angle) aliases into
   noise. Praun 2001 relies on per-mip stroke images. Fix idea: build mips for
   asset images (opt-in per image, or always), maybe `image-lod`/`image-bias`.
   Medium.
9. A `reduce` loop always runs its whole range: a shader whose step count is a
   slider (watercolor `steps`) must loop to the slider's max and skip with `if`,
   paying for the max. Fix idea: allow a param bound (`range(n)` with a cap,
   compiled to `for (i < min(n, CAP))` with a break). Small-medium.
10. Many short paths per pixel (watercolor: 6 tracers x 16 steps x 4 reads) cost
   ~2.4 s a frame on the container's software WebGPU (Kuwahara ~1.1 s), and
   tools/web_check.mjs's readback gives up after 5 s (takePixels waits 500 x 10 ms),
   so heavy posts need `--wait`. Fine on real GPUs; no fix needed beyond maybe a
   longer readback wait. Note only.
11. No per-draw "noise" built-in: every stylized shader writes its own hash and
   value noise (watercolor here). Fix idea: `hash`/`noise`
   defshader built-ins or a shader-fn package. Small.

## Force field

12. Mesh shaders can't read `depth(uv)` (posts only), so a Godot-style
   intersection glow (a shield lighting up where it cuts into objects, from the
   depth texture) can't be ported. Workaround: glow by `world-pos.y` near the
   floor only. Fix idea: `depth(uv)` (the opaque pass's depth) in mesh shaders
   drawn with the see-through meshes. Medium. (Also on the toon survey's later list.)
13. `gay lint` accepts YS-only functions inside a defshader (`det-sin`), which
   then fail as WGSL ("no definition in scope for identifier det_sin") and the
   draw falls back to the built-in shader. Fix idea: lint defshader bodies
   against the shader built-ins. Small.
