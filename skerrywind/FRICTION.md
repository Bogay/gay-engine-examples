# Skerrywind: friction log

What building Skerrywind showed about GAY Engine's 3D physics and rendering, used the way an
outside developer would (the engine from `cargo install --git https://github.com/Bogay/ysengine
--rev a9c68e9 gay-engine --locked`, nothing changed in the engine). The point of this game is a
third-person 3D platformer: a `character` body moved with `phys-move`, jumps, moving
platforms, a follow camera, textured meshes (#402), billboards and meshes made at run time
(#427). Same machine as the other examples: Linux x86_64 cloud container, 4 cores, no GPU
(lavapipe on the desktop, SwiftShader in Chromium).

## Numbers

| What | Measured |
|---|---|
| Game size | 790 lines of YS (565 without comments and blank lines; 78 more in tests); 564 KB of assets, 464 KB of it sound (mostly the wind loop) |
| The autopilot's whole run (title to the lit beacon, 3,300 updates, no falls) | 1.6 ms per update headless, view included; 1.35 ms of it YS; state 48 KB, YS heap 35 MB at peak |
| Where those 1.35 ms go | the view: billboards and the hero's parts (about 0.6 ms), `det-sin`/`det-cos` (0.25 ms), input actions (0.2 ms); the hero, planks and autopilot together under 0.1 ms |
| Before one change | 2.34 ms of YS: the hero's 9 parts posed with `m4-mul` took 1.0 ms of it (4) |
| GPU, headless `shot` (lavapipe) | 35 ms a frame at 640 x 360 |
| In a window (Xvfb, lavapipe, zoom 2: 1280 x 720) | 23 FPS, 61 updates a second; F1 showed tick 2.3 ms, YS 2.0 ms, GPU 30 ms, 103 draw commands |
| Browser, headless Chromium (offscreen, `tools/web_check.mjs`, 2,100 updates of the autopilot) | ready 1.1 s on WebGL2, 1.0 s on WebGPU; 2.0 ms per update on WebGL2, 1.5 ms on WebGPU; both draw the desktop's frame (the water's sampling differs on 8% of pixels, the rest matches) |
| Web export (`bundle --web`, from an engine checkout at the same rev) | 17 MB, 59 files |
| Tests | 28 checks in `tests/skerrywind.ys` (no physics in the test runner, see 2) |

So the engine runs a small 3D platformer at full speed with YS to spare; on the software
renderer the GPU is the limit (30 ms a frame at 1280 x 720), as for Brassdeep.

## Since then (engine main c455c85, 2026-12-05)

The two rendering gaps below are fixed in the engine, and the game now uses the fixes:

- **The hero is one 3D `group`** (#563, for 4): its 9 parts are written once in its own
  space, and the group's `pos`, `rot` (the yaw) and `scale` (the landing squash) place
  it. The hand-written rotation is gone.
- **Mesh textures repeat** (#582, for 3): the island and the sea are each one grid with
  shared corners (841 corners instead of 3,136 for the island, 441 instead of 1,600 for
  the sea), with uvs past 1 and `repeat: true`. The waves scroll the
  water texture with `offset` instead of sliding the whole sea mesh.
- **Sea haze** (#633): the camera's `fog` fades far water and stacks into the sky's
  colour, so the edge of the sea no longer shows as a hard line.
- **A sky that follows the sun** (the `atmosphere` plugin): three flat rectangles, a fixed light and
  the fog's hand-picked colour gave way to one call that takes the sun's height. Its haze is thinner
  than that fog, so the sea now reaches over a kilometre out and the haze hides where it ends.

- **The hero is a rigged model** (2026-12-23, engine 0.6): the group of shapes gave way to
  `assets/hero.glb`, drawn with the `toon` plugin and animated with `anim-graph`. Both
  worked as documented. One surprise: Blender's glTF exporter writes shape keys as sparse
  accessors by default, and the engine refuses the whole file ("sparse accessors are not
  supported"); `export_try_sparse_sk=False` avoids them.

The autopilot's run to the gallery shot (2,100 updates), headless, took 0.7 ms per update
with the hero as a group, from 0.9 ms before, and takes 0.8 ms with the model. With the
group, the pictures are the same apart from the haze. The tables below are the numbers from
when the game was written. The lift bug (1, #548) is also closed; the game keeps its
vertical speed of 0 on the ground, which works either way.

## What worked well

- **`phys-move` in 3D.** A capsule `character` that slides along stacks and rocks, walks
  over the island's triangle mesh and reports `phys-grounded?`, `phys-touching` (ceilings)
  and `phys-ground` took about 40 lines, gravity and jump tuning included. `ride: true`
  carried the hero on sideways planks with no work at all.
- **Kinematic planks steered by velocity**: setting each plank's `vel` to "where it should
  be next tick minus where it is" every update gives eased, drift-free platforms that the
  character rides.
- **A physics `mesh` body** from the same heights as the drawn island: the hero walks the
  hills and the beach exactly where they are drawn.
- **`mesh-make`** took vertex colours, uvs and normals as documented, and the island (3,136
  vertices) and sea (1,600) cost nothing measurable after `init`.
- **Textures on meshes and billboards (#529)**: rock stacks, plank platforms, a striped
  lighthouse, kites, flags, tufts, clouds and gulls all worked first time, and `pivot`
  with `lock: y` stood tufts and flags on the ground.
- **`phys-ray` for the camera and the shadow**: one ray pulls the camera in front of the
  tower, another puts a round shadow under the hero (the engine has no shadows). Answers a
  tick late, which nobody can see.
- **Input**: `action-buffered?` plus `grace-tick`/`grace?` are exactly a platformer's jump
  buffer and coyote time; `input-actions` strength made the gamepad sticks analog for free.
- **Determinism**: the autopilot's 3,300-update run gives the same end state every time,
  so it is the end-to-end test (README.md, "Running it").
- **`lint` and `fmt`** were clean on the first try, and load errors now point at the file
  and line (a `name: "string"` call form, a `": "` inside a string, `%1` in a `\(...)`).

## Friction

Severity as in Sprout's log.

1. **Closed upstream.** **A character falls through a rising lift** (high, cost an hour)
   ([#548](https://github.com/Bogay/ysengine/issues/548)). The physics docs keep a small
   downward speed on the ground ("stay pressed to the floor"); doing that, the hero sank
   through the first lift going up and dropped into the sea. The mover never pushes a
   character out of what it starts inside, and the lift moves up into it after the move.
   Workaround: vertical speed 0 on the ground (snap keeps it on slopes).
2. **No physics in `gay-engine test`** (medium)
   ([#353](https://github.com/Bogay/ysengine/issues/353), known). The tests set what physics
   would report by hand (the hero's body, `grounded`); everything that needs real
   collisions is checked by running the autopilot under `shot` and reading `--state`.
3. **Fixed by #582.** **Mesh textures don't repeat** (medium) ([#549](https://github.com/Bogay/ysengine/issues/549)).
   For a ground texture every 2 m and water every 12 m, the island and the sea give every
   square its own four corners (four times the vertices), and the physics island needs a
   second, shared-corner copy. `mesh-heightfield` couldn't be used: its uvs stretch one
   texture over the whole grid, and it takes no colours.
4. **Fixed by #563.** **No parent transform for meshes** (medium) ([#550](https://github.com/Bogay/ysengine/issues/550)).
   `group` doesn't move meshes, so the hero's 9 parts are placed in YS. With `m4-mul`, as
   the 3d docs suggest for attaching things, that was 1.0 ms of 2.34 ms a tick; a
   hand-written yaw rotation does the same in 0.14 ms.
5. **Closed upstream.** **`run` warns about the made meshes on the first frame** (low)
   ([#551](https://github.com/Bogay/ysengine/issues/551)): "no mesh "isle"" and "no mesh
   "sea"" before `init`'s `mesh-make` lands; `shot` doesn't.
6. **Smaller things** (low, no issue):
   - no shadows in 3D, so the hero's shadow is a ray and a dark disc;
   - grazing-angle water streaks with `nearest`; `filter: linear` (with its mip chain) fixed
     it at a distance, but there is no anisotropic filtering;
   - `shot --out out/x.png` fails when `out/` doesn't exist;
   - YS traps, again ([#357](https://github.com/Bogay/ysengine/issues/357)): `(((a + b) / 2))`
     inside a call is a call of a float; `cond(... else x)` inline isn't YS (the block form is);
     a multi-line `fn` can't be written inline, so small helpers became `defn`s.

## Scored against the readiness audit (v2)

| Audit item | Seen in Skerrywind |
|---|---|
| 3 Memory limit | not hit; 35 MB YS heap at peak |
| 10 Soaks | not run (the game is short; the autopilot can loop if wanted) |
| Known limits: 3D | a third-person platformer works; the gaps are the lift bug (1), texture tiling (3) and parenting (4) |
| Testing | pure logic tests work; physics needs `shot` runs (2) |
