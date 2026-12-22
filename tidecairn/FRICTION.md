# Tidecairn: friction log

What building Tidecairn showed about GAY Engine, used the way an outside developer would
(gay-engine 0.2.0 built from Bogay/ysengine main at ffc0bbe; nothing changed in the
engine). The point of this game is a voxel sandbox: chunked meshing and remeshing,
streaming an endless world, large saves, 3D procedural terrain and block picking by ray.
Same machine as the other examples: Linux x86_64 cloud container, 4 cores, no GPU
(lavapipe).

## Update, 2026-12-22: meshes made at run time and the chunk package

The rest of this log is the first build, on 0.2.0. Since then the engine gained `mesh-make`
(#427, 0.3) and a chunk-streaming package taken from this game's own streaming (`requires:
[chunk]`, 0.6), and the game now uses both:

- Each chunk's visible faces are one `mesh-make` effect (corners, normals and a colour a
  corner) instead of boxes or a baked `.obj` file. `src/45-bake.ys`, the probe mesh and
  the box fallback are gone, and the browser draws the same meshes as the desktop.
- `chunk-step` decides which chunks to make and drop; the game keeps its rings and Chebyshev
  distance no more.
- The draw distance starts at 4 chunks everywhere (it was 2 with boxes, 4 only on the
  desktop with baked files).

| What | Measured (same container, lavapipe) |
|---|---|
| Meshing a chunk | about 16 ms of YS (`--profile`): finding the faces is most of it, as it was for the OBJ text |
| Headless, 600 ticks on the title | 4.5 ms per update (11.9 ms before, with boxes 2 chunks out) |
| Headless autopilot (V), 900 ticks, 4 chunks out | 6.8 ms per update; making or meshing a chunk still makes a 20-30 ms tick, so an update does one or the other |
| Browser (headless Chromium, autopilot, 900 updates) | WebGL2 10.4 ms per update, WebGPU 10.7 ms, both ready in about 1 s and drawing the same picture as the desktop, 4 chunks out (before: boxes 2 chunks out, 14.5 and 12.5 ms) |

What is left from the list below: making a chunk (16 ms) and meshing one (16 ms) are both
YS work in an update, so streaming still shows as tick spikes; and a far chunk draws as much
as a near one (a `lod` list would need a simpler mesh to swap in).

## The first question: can a game make a mesh at runtime?

**No.** A game can draw the four built-in meshes and meshes from files in `assets/`, but it
can't hand the renderer vertex data (Bogay/ysengine#427). Both workarounds were built and
measured, and the game uses both:

| Route | How | Cost | Where it works |
|---|---|---|---|
| One `cube` command per box | each run of equal blocks along x is one box (pos, scale, colour) | `box-cmd` is 1.8 ms of YS a tick on its own (516 calls a tick); 11.6-11.9 ms per update headless for a 5 x 5 chunk view. The draw distance stops at 2 chunks | everywhere |
| Mesh in YS, write an `.obj` with `fs` | each chunk's visible faces as a vertex-coloured OBJ (about 65 KB), named by seed, chunk and edit version, written a few at a time | 5.6 ms of YS per chunk for the text; each write makes the engine drop and parse every asset again (3-7 ms per chunk file, #430). Draws 4 chunks out (81 chunks) | `run` on the desktop only: a bundle, `shot` and `test` can't write, and in the browser the renderer never sees the file (#430) |

So the engine can show a voxel world, but only by going through the file system, and
only on the desktop. A mesh-from-data command (or a native voxel plugin that meshes packed
chunks in Rust) would remove both workarounds.

## Numbers

| What | Measured |
|---|---|
| Game size | 1,247 lines of YS in 10 files; 4 sounds and an icon made by `tools/tidecairn_assets.py` |
| Load to first frame, headless | 0.49 s, 220 MB peak RSS |
| Making a chunk (16 x 32 x 16) | 16-17 ms of YS: height from 3-octave value noise on a 4-block lattice, caves from 3D noise on a lattice, strata, waystones and embers. One chunk a tick while streaming |
| Meshing a chunk | boxes about 4 ms; OBJ text 5.6 ms (47 ms before it skipped hidden blocks column by column) |
| Benchmark flight in an Xvfb window (`run --profile`, B on the title, 33 s) | 1,652 ticks, 11.2 ms of YS a tick, GPU 6.8 ms a frame, 1,433 frames drawn (baking on, 4 chunks out); a warm run with the chunk files already on disk drew 1,744 |
| The same flight before the workarounds below | about 147 frames: the state held chunks as nested vectors and the time-travel trim turned all of it into JSON each update (#428, #429) |
| The same flight on a local engine build with #428's one-line fix | 2,053 frames (not kept: no engine changes here) |
| Headless (`shot`, autopilot, 600 ticks) | 11.9 ms per update, boxes only |
| Web export (`bundle --web`, from an engine checkout, #355) | 14 MB. Headless Chromium: WebGL2 ready in 0.82 s, 14.5 ms per update; WebGPU ready in 0.75 s, 12.5 ms per update. Both fall back to boxes (2 chunks out) because written meshes don't reach the renderer (#430); the picture matches the desktop's boxes |
| Saving a world with 400,000 edits | in the save slot: 1.45 GB peak to load, 2.3 s; 800,000 edits stopped the game (over the 1 GB YS heap). In a `user://` file: 304 MB, 0.55 s; 1,600,000 edits 606 MB, 0.8 s (#431). Playing on in that test world is slow (headless, 300 ticks: 72 ms an update with 4,000 edits a chunk, 22 ms with 400, 8 ms with none), because `tidecairn_bigsave.py` scatters the edits at random, which breaks every run of boxes; real edits are clustered |
| Memory over an hour | not soaked yet; the autopilot (V on the title) is the soak driver, queued with the other soaks |

## What worked well

- **OBJ vertex colours and flat normals.** `v x y z r g b` with no normals gave a lit,
  flat-shaded voxel chunk from the engine's own loader, no textures needed.
- **`fs` effects.** Writing, listing and deleting files, with answers in the next input,
  were enough to build a cache of baked chunks that survives restarts (a file is reused
  only when its name carries the chunk's current edit version).
- **Picking meshes by their bounds.** The `pick` effect answers for meshes too, and only
  once the renderer has loaded the mesh, which made a reliable check for "can the renderer
  see the files I write" (the browser can't).
- **The noise prelude** (`noise2`, `noise3`, `noise-fbm`) gave the terrain directly; it is slow
  per sample (about 43 µs for a 3-octave `noise-fbm`), so the game samples a coarse lattice and
  interpolates.
- **`test-step` and `test-idle`** fed fs answers and picks by hand, so the probe, the bake
  cache and the save round trip are covered by the 38 checks in `tests/tidecairn.ys`
  (about 3 s).
- **3D basics from Brassdeep held up**: `camera3d`, `light3d`, alpha blending (the sea is
  one translucent plane), additive unlit meshes for the tide-light beams.

## Friction

Severity as in Sprout's log.

1. **No mesh from data** (high) ([#427](https://github.com/Bogay/ysengine/issues/427)).
   See the first section. It decides the draw distance and rules out the browser and
   bundles for the baked route.
2. **The time-travel trim converts every kept state to JSON each update** (high)
   ([#428](https://github.com/Bogay/ysengine/issues/428)). `engine-forget` returns what
   `swap!` returns, the whole history map, and the engine converts it. The first version
   of the game ran at about 5 FPS in a window. A one-line fix (`=>: nil`) is in the issue;
   this may be part of #371, #408 and #418.
3. **Small vectors cost about 4 KB each on ysc** (high for this kind of game)
   ([#429](https://github.com/Bogay/ysengine/issues/429)). A chunk as 256 columns of 32
   blocks was about 1 MB. The game packs a chunk into 512 longs (4 bits a block) with
   bit operations, keeps column tops and bottoms as one number each, and keeps boxes as
   one flat vector of numbers. That is the main reason the code is harder to read than the
   other examples.
4. **Writing under `assets/` reloads every asset; the browser renderer never sees the
   write** (high) ([#430](https://github.com/Bogay/ysengine/issues/430)). The game writes
   at most 3 chunks every 0.5 s, and in the browser it notices through a pick that the
   probe mesh never drew, and falls back to boxes. Also: `bundle` copies chunk files from
   the last `run` (45 files became 115) unless you delete them first.
5. **Save slots are compiled as YS source** (medium)
   ([#431](https://github.com/Bogay/ysengine/issues/431)). 400,000 edits in the slot took
   1.45 GB to load. The edits now go to `user://world-SEED.json`, read back with
   `fs-read-json` before the world is made again (the player waits on the title text for
   a moment); the slot holds the small things.
6. **`run --profile` prints nothing when the game quits with the quit effect** (low)
   ([#432](https://github.com/Bogay/ysengine/issues/432)). The benchmark had to be ended
   by closing the window from outside, and `xdotool windowclose` panics winit (#369).
7. **YAMLScript traps met again** (low, known: #383, #415, #423). Infix inside call
   arguments needs parentheses; `mod` is not infix; `#"_"` is a comment, so the regex is
   `re-pattern("_")`; `if(a && b x y)` needs `if((a && b) x y)`; `(((x)))` calls a value;
   a nested `_` inside `\(...)` is ambiguous; there is no `sorted-map`; a multi-line
   `cond(` call form is unreliable. Each cost a run of `gay-engine test` to find.
8. **Keys** (low, known: #356). No `[`, `]` or F-keys reach a game, so draw distance is N
   and M and details are G.
9. **The F1 state pane fetches the whole state 4 times a second** (low, not filed): with
   the chunks in the state it costs a few ms each time. Same as Tallowdeep's note.

## Scored against the readiness audit (v2)

| Audit item | Seen in Tidecairn |
|---|---|
| Speed on ysc | 3D procgen and meshing fit in a tick only one chunk at a time (16 ms to make one); the world streams in over a second or two after a long flight. The engine's own costs (#428, #429) mattered more than the game's |
| Saves | fine for small data; large worlds need `user://` files (#431) |
| Web export | runs on WebGL2 and WebGPU, but with half the draw distance (#430) |
| Tests | 38 checks in `tests/tidecairn.ys`: generation, packing, streaming, meshing, physics, picking, lighting, baking, saving |
| Known limits | a voxel game is possible but needs the workarounds above; a native mesh path (#427) is the one missing piece |
