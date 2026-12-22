# Celmere: friction log

What building Celmere showed about drawing a toon-shaded ("gacha game") character with GAY
Engine, used the way an outside developer would. The game came after the engine's toon work
(ysengine #922: five PRs, #952 #953 #959 #961 #963, main `ee4df87`: image() in mesh shaders, mesh parts by material, mesh `cull` with
normal, colour and uv in the vertex part, sun inputs, and the toon package) and needs all of
it. Before that work the same look took a Python asset pass (part ids in vertex colours,
bent face normals, a second outline mesh) and the sun passed in by hand; see the survey
linked from #922. Same machine as the other examples: Linux x86_64 cloud container, 4 cores,
no GPU (lavapipe on the desktop, SwiftShader in Chromium).

## Numbers

| What | Measured |
|---|---|
| Game size | 162 lines of YS (33 more in tests), one model; 119 lines of Python to make the model |
| The model | VRoid sample avatar: 17 materials, 17 base colour images (512 px), 41 morph targets on the face; 5.5 MB as kept here (17 MB as a VRM) |
| Draws a frame | 17 parts and 17 outline parts from 2 mesh commands, the same 17 again into the inner-line image (looks 3 and 4), the stage, the HUD |
| Per update, desktop headless (release, 1,100 updates turning, faces, sun, all four looks) | 0.16 ms of YS with the inner lines (0.07-0.09 without), view included; p95 0.35 ms. Most of it is the toon package building each part's params (`toon-params`, `toon-impl-look`). State 5 KB |
| GPU, headless `shot` (lavapipe, 1920 x 1080) | about 145 ms a frame on the software renderer with the inner lines (100 without), with sun shadows (4096); about 55 ms at 960 x 540 with 2048 shadows, the size it was first made at |
| Browser, headless Chromium (`tools/web_check.mjs --wait 15000`, 600 updates) | ready 0.85 s on WebGL2, 0.7 s on WebGPU (the model fills in a few seconds later); 0.21 ms per update on WebGL2, 0.23 on WebGPU. The two draw the same frame (3 pixels differ); the desktop frame matches except along a few edges (129 pixels) |
| Tests | 21 checks in `tests/celmere.ys`: turning, the sun's limits, looks, faces, blinking, moves, springs, the look, the parts each material gets |

## What worked well

- **The look is a package, and a game is small.** With the toon package the game says
  which material gets which look (a map of names) and calls `toon-mesh`. Lit/shade step,
  shade tint, rim, hair highlight, rounded face, ramp and outline all came out right on the
  first run, on the desktop and on both browser renderers.
- **Parts by material name** fit how character models are made. VRoid names its materials
  `..._HAIR`, `..._SKIN`, `..._CLOTH`, so picking looks by name needs no asset work.
- **Shadows in the toon step.** Because the shaders read `sunlit`, the arms' and hair's
  shadows land as clean shade edges, not as a second, soft darkening on top.
- **A VRM is a glTF.** Renamed, it loads with its textures, skin and morph targets.

## What was missing or awkward

- **Morph target names on primitives.** VRoid (and other exporters) write the target names
  in each primitive's `extras.targetNames`; the engine reads only the mesh's `extras`. The
  model tool moves them. Without that, faces are `target-12` and the like.
- **More than 15 images.** The engine packs a model's base colour images into one atlas of at
  most 15; this model has 17, so the last two materials (both hair) draw in their base colour
  only. The hair's toon look hides it here, but a plain-lit model would lose two textures.
- **`alphaMode` and `doubleSided` are ignored.** The lashes, brows, eye highlights and back
  hair are `BLEND` or `MASK` in the file and draw opaque. This model gets away with it (the
  cut-out parts are painted on the face), but a model with see-through cloth or hair cards
  would not.
- **The outline missed inner edges** (found after the first version, ysengine #971). Where a
  sleeve ends over the arm, the outline's rim is at the arm's depth and hidden. Fixed in the
  toon package with `toon-edges`, a post pass over depth, normals and part tags.
- **The outline splits at hard edges.** Where the mesh has split normals (the hair's ends, the
  skirt's pleats), pushing out along the normal opens small gaps in the outline. A smoothed
  normal per vertex (the usual fix, baked by tools) would close them; the engine has no
  tangent or second-normal vertex input to carry it.
- **No posing.** VRM files have no clips, so she stands in a T-pose. The engine plays glTF
  clips but cannot set a bone's rotation from code, so a relaxed stance (arms down) needs a
  clip made in Blender.
- **The model arrives late in the browser.** The page is ready in under a second and the 5.5
  MB model fills in a few seconds later, so the first frames show an empty stage.
  `tools/web_check.mjs` got a `--wait` option for it (the default 1.5 s caught a black frame).

## The VRM update (December 2026)

Celmere then became the first user of the engine's VRM work (ysengine: #1085 glTF alpha
modes and VRM morph names, #1090 `pose` and #1095 `retarget` on mesh draws, #1098 the vrm package): moves
borrowed from an animation library, eyes and head on the camera, spring-bone hair and skirt,
expressions by name and a fifth look from the file's MToon settings. About 110 lines of YS
changed or added; 7 more checks in the tests.

- **Worked well.** The model tool no longer moves morph names for the engine (it still
  shortens them), and keeps the VRM extension; the package reads everything else from the
  file. Retargeting Quaternius' clips by humanoid bone needed no per-model tuning: the
  package's bone map and the A-pose rest clip were right the first time. Expressions by name
  (`happy`, `blink`) replace the hand-kept `Fcl_` names, and blinks stop on faces that close
  the eyes as before.
- **Spring bones cost YS time.** Stepping her 58 spring joints is about 3 ms an update of
  YS (the whole update is now 3.7 ms at p50, 5.3 at p95, from 0.16). Fine for one character
  in a booth; a scene with several would step far ones less often. The state is 281 KB, most
  of it the avatar's settings read from the file.
- **One tick behind, by design.** Joints come from a mesh pick answered the next update, so
  the game asks at the next tick's time and pose. Easy once said, but it is the kind of
  thing a first try gets wrong (the hair then trails the body by a frame).
- **The toon face's ball** was a constant for a model standing still; with moves it has to
  follow the head bone (one more joint in the same pick).
- **`.vrm` files** still have to be renamed (`.glb`) for the engine to load them.
- **Stray lines and a slow page** (fixed in the engine, ysengine #1190). In any window but
  1920 x 1080 `toon-edges` drew thin lines round the eyes and temples, and lashes' clear parts got an
  outline. Her hair is 46 parts that share one list of vertices, and the engine kept a whole copy for
  each: 793,030 vertices posed a frame where 25,341 are drawn. In headless Chromium on WebGPU the draw
  took 250 to 300 ms of CPU a frame, and takes 8 to 10 now.
