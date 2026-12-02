# Brassdeep: friction log

What building Brassdeep showed about GAY Engine's 3D, used the way an outside developer would
(the engine from `cargo install --git https://github.com/Bogay/ysengine --rev 917553d
gay-engine --locked`, nothing changed in the engine). The point of this game is the 3D
renderer and the 3D editor tool: level geometry, sprite enemies, hitscan, pointer lock,
lighting and sound, over three levels. Same machine as the other examples: Linux x86_64
cloud container, 4 cores, no GPU (lavapipe on the desktop, SwiftShader in Chromium).

## Numbers

| What | Measured |
|---|---|
| Game size | 958 lines of YS (75 more in tests); 3.9 MB of assets: 2.9 MB of meshes (pixel art as geometry, see 1), 1.0 MB of sound (the music loop is most of it) |
| Load to first frame, headless | 0.54 s, 227 MB peak RSS |
| The autopilot's whole run (all three levels, about 7,500 updates) | 2.3 to 2.6 ms per update headless, view included; 2.1 ms of it YS; 237 MB peak RSS |
| Where those 2.1 ms go | building the wall meshes 0.89 ms (about 200 a frame, 4.4 µs each, most of it the light tint), foes' paths 0.4 ms (`tilemap-path-points`, about once a second per foe), input actions 0.3 ms, the rest thin |
| GPU, headless `shot` (lavapipe) | 21 ms a frame at 480 x 270 |
| In a window (Xvfb, lavapipe) | 53 to 73 FPS, 60 updates a second; F1 showed tick 2.0 to 3.0 ms, YS 1.9 to 2.8 ms, GPU 10.5 to 13.7 ms, 212 to 229 draw commands |
| Browser, headless Chromium (offscreen) | ready 0.9 s on WebGL2, 0.7 s on WebGPU; 2.7 ms per update on both; after 1,500 updates of the autopilot both draw the same frame as the desktop |
| Browser, a live page (WebGL2 on SwiftShader, 960 x 540) | 43 frames a second but 25 updates a second: the game runs at 40% speed (software GL; not measured on a real GPU) |
| Desktop bundle | 19.7 MB zip (the engine binary plus the game) |
| Web export (`bundle --web`, from an engine checkout, as for the other games) | 18 MB, 3.2 MB of it the physics wasm the game doesn't use |
| Tests | 25 checks in `tests/brassdeep.ys`: loading, the rays, shooting, items, gates, foes, the exit |
| Memory over an hour | PENDING (soak run tonight) |

So the engine runs a small retro shooter at full speed on a software renderer, and YS is
not the bottleneck: the GPU is, at about 10 ms a frame on lavapipe. The cost that grows with
the level is per mesh command (4.4 µs each in YS), which a batch command would remove (5).

## What worked well

- **The 3D commands and `68-3d.ys`** did what the README says. A first-person camera is a
  `camera3d` with a `target` one unit ahead; walls are boxes; the depth buffer, `unlit`,
  per-mesh `color` and `blend: add` on meshes all worked first time.
- **glTF with vertex colours** loads fast and draws exactly; 34 meshes written by a 60-line
  writer in `tools/brassdeep_art.py` loaded without a complaint.
- **Pointer lock** (`input-cursor("lock")`, `mouse-delta`, `mouse-locked?`) gave mouse look
  in a few lines, the same on the desktop and in the browser.
- **The tilemap helpers** were the level's backbone: a scene's tilemap layer is the wall
  grid, `tilemap-path-points` with `smooth` gives foes (and the autopilot) paths in world
  units, and a 30-line grid walk (DDA) is the hitscan and every line of sight.
- **Determinism across platforms**: after 1,500 updates of the autopilot, WebGL2 and WebGPU
  in Chromium showed the same frame as the desktop.
- **Scene files for 3D levels**: entities with `[x y z]` and prefabs, read with
  `scene-file` and `scene-entities`, and editable through `gay-engine edit --cmd` (`open`,
  `tool 3d`, `select`, `set pos`, `undo`, `shot`).
- **Sound**: `play-sound` with `volume` and `pan` from the player's facing made shots and
  foes easy to place by ear; `--mute` logging every `[sound]` made it checkable.
- **The test runner**: `test-init`, `test-step` and plain YS states made it easy to check
  a shot, a gate or a bite without the renderer, and to debug the autopilot by stepping
  thousands of updates in a few seconds.

## Friction

Severity as in Sprout's log.

1. **No textures and no sprites in 3D** (high for this genre)
   ([#402](https://github.com/Bogay/ysengine/issues/402)). Meshes draw vertex colours only,
   and 2D commands can't be placed in 3D with the depth test. Every wall, foe, item and
   the floor is pixel art turned into geometry (one quad per run of one colour), 650 to
   8,600 triangles a mesh and 2.9 MB in all; foes are flat meshes the game turns to face
   the camera each frame, one .glb per animation frame (15 for the foes).
2. **One sun, no point lights or fog** (high for indoor 3D)
   ([#403](https://github.com/Bogay/ysengine/issues/403)). The lamps' light is worked out in
   YS: a light level per grid cell, a tint per mesh from it, a distance fade, a muzzle
   flash, and an additive disc for each pool of light. It looks right for the style, but
   it is flat per object and the floor and ceiling can't be lit at all.
3. **The editor shows the title, not the level** (medium)
   ([#354](https://github.com/Bogay/ysengine/issues/354), [#406](https://github.com/Bogay/ysengine/issues/406)).
   Worse in 3D than in 2D: with `boiler-hall.yaml` open, the 3D tool draws the first
   level's walls under the second level's entity dots. The ceiling hid the whole level
   from the tool's camera (the title now leaves it out, and walls got tops), and the
   game's own darkness made most of the level near black there (the title now draws
   without the distance fade). The editing itself worked as documented.
4. **Shadowing the prelude breaks it silently** (medium, cost an hour)
   ([#405](https://github.com/Bogay/ysengine/issues/405)). A helper named `cell-center`
   replaced the prelude's, and `tilemap-path-points` failed deep inside the prelude with
   "wrong number of args (4) passed to cell-center". The game also shadowed `emit`,
   `flash`, `nearest`, `ray-circle`, and `take`, `say` and `out` from clojure.core. The
   editor's `lint` command reports every one of them, but `run` and `test` don't.
5. **Every mesh is a command every frame** (medium)
   ([#404](https://github.com/Bogay/ysengine/issues/404)). Static walls cost 4.4 µs each to
   describe again each frame (0.9 ms of 2.1 ms), and they make up nearly all of the 220 draw
   commands. A `meshes` batch like `sprites`, or static geometry kept on the GPU, would
   fix it.
6. **YS traps, again** (low) ([#357](https://github.com/Bogay/ysengine/issues/357)):
   - `vector(w.x (if(gate a b)) w.z)` calls the result of the `if` ("can't call a int");
   - a string with `": "` in a call (`"Enter or click: go down"`) is a YAML error, still;
   - renaming a function means finding both its forms, `f(a b)` and the block form
     `f: a b`; one left behind called clojure's `out` and failed far away ("expected a
     number, got nil");
   - `keep(identity ...)` keeps `false`, so `(cond && map)` for an optional draw command
     sent `false` to the renderer ("unknown draw command: false").
7. **The web export carries physics** (low): 3.2 MB of `physics/` in an 18 MB export for
   a game that never uses physics (#359's bundle ignore list would cover it).
8. **A live WebGL2 page ran at 40% speed** (low, unconfirmed): 25 updates a second with
   43 frames a second on SwiftShader at 960 x 540, while the desktop window keeps 60 on
   lavapipe. Likely the software GL; worth a check on a real GPU before calling it a gap.

## Scored against the readiness audit (v2)

| Audit item | Seen in Brassdeep |
|---|---|
| 3 Memory limit | not hit; 237 MB peak |
| 10 Soaks | PENDING (tonight) |
| Known limits: 3D | the renderer is fast enough for a retro shooter; textures, billboards and point lights are the gaps (1, 2) |
| Editor | the 3D tool edits 3D scene entities, but not indoor levels comfortably (3) |
