# Lanternfold: friction log

What building Lanternfold showed about drawing curved (non-Euclidean) space with GAY Engine,
used the way an outside developer would. The game came with one engine PR, ysengine #749
(`defshader-vertex`: a vertex part for mesh shaders), and needs it. Engine: main `cbc1f66`
plus #749 (merged as `5d95b21`). Same machine as the other examples: Linux x86_64 cloud container, 4 cores, no GPU
(lavapipe on the desktop, SwiftShader in Chromium).

The game's job is to find what a non-Euclidean game needs. The scope chosen was **3D
hyperbolic space**, a first-person walk on a hyperbolic floor, with a 2D Poincare-disk map.
The 2D half (a Poincare disk) already worked before. The 3D half didn't, so it is the half
that could show gaps.

## Numbers

| What | Measured |
|---|---|
| Game size | 762 lines of YS (482 without comments and blank lines; 86 more in tests), one font; no images, all meshes made at start |
| The town | 101 tiles of the {5,4} tiling (every tile within 4 of the well), 9 lanterns; 104 meshes made with `mesh-make` at start |
| Per update, desktop headless (release, 1,800 updates of walking, turning and the overview) | 3.1 ms, view included, all YS; p95 3.8 ms; state 4.8 KB, YS heap 45 MB at peak |
| Where the YS time goes | the map (about 1.8 ms: 4x4 matrix times point for every corner, Klein to Poincare), the 3D view (about 0.6 ms: a draw map per tile with its params) |
| The map before trimming | 5 ms an update (tiles within 3.4, 4 points an edge, a hex colour parsed per tile per frame); 1.7 ms after (within 2.9, 3 points an edge, colours parsed once) |
| GPU, headless `shot` (lavapipe, 1280 x 720) | about 30-60 ms a frame on the software renderer, with 60 to 101 tile draws (all of them near the well), 52 floats of params each |
| Browser, headless Chromium (`tools/web_check.mjs`, 600 updates) | ready 1.25 s on WebGL2, 1.2 s on WebGPU; 3.6 ms per update on WebGL2, 3.5 on WebGPU. The two draw the same frame (0.006% of pixels differ). The desktop frame matches except along edges and pattern edges (7% of pixels, edge pixels only; it looks the same) |
| Web export (`bundle --web`) | 47 files |
| Tests | 21 checks in `tests/lanternfold.ys`: the tiling (101 tiles, four at every corner, edges cross back), walls agree from both sides, every tile reachable, lanterns apart, a square loop doesn't close, walking speed, walls keep the walker out, the walker's matrix stays on the hyperboloid, lighting, the round, the overview |

## What worked well

- **With a vertex part, curved space is "just a shader".** The whole renderer is about 70
  lines (`src/40-shaders.ys`). The vertex part lifts each vertex onto the hyperboloid,
  applies the tile's matrix and the camera's, and returns Klein coordinates. The engine's
  plain perspective camera at the middle of the Klein ball then shows hyperbolic space
  correctly. It ran right on the first try, on the desktop and on both browser renderers.
- **`mesh-make` is the right way to feed it.** Positions don't have to be world positions.
  Here they are (Klein u, height, Klein v) in the tile's own frame, and the shader decides
  what they mean.
- **Shaders read their params in both parts**, so one matrix per draw (as `param(vec4 4)`)
  places each tile. Array params index with `.0` to `.3`, and a `defshader-fn` (`mrow`)
  makes a 4x4 matrix product one line.
- **Derivatives and WGSL built-ins** (`dpdx`, `cross`, `acosh`, `asinh`) covered flat
  shading and hyperbolic distances in the fragment part.
- **The 2D map** (the Poincare disk) is plain `poly` and `polylines` commands, as expected.
- **Lint** caught every slip before the first run: mixed operators in a shader line,
  `-x` and `1e-12` (not valid YS), an unused local.

## Friction

1. **Mesh shaders could only colour pixels (fixed in #749).** Nothing could move a vertex,
   so the town couldn't be bent at all. #749 adds `defshader-vertex name(pos):`, which
   shares the `defshader`'s params. It also unlocks swaying grass and waves.
2. **Frustum culling assumed flat space (fixed in #749).** The engine leaves out meshes whose
   bounds are outside the camera's view. Here the bounds are in made-up coordinates, so
   tiles would vanish. #749 turns culling off for draws whose shader has a vertex part.
3. **A batch shares one set of params, so every tile is its own draw.** `meshes` would draw
   101 tiles in one call, but each tile needs its own matrix, and a batch's items share
   `params`. So the view sends up to 101 `mesh` commands a frame, each with 52 floats of params
   (the camera, lights, fog and the tile). It is fine at this size, but a bigger world would
   want either per-item params on batches, or the vertex part seeing each item's own `matrix`
   before the divide by w (a Lorentz matrix would then fit in `matrix`, and one batch with
   `rots`-like per-item matrices could draw the town). Not filed. Worth it only if a game
   needs thousands of curved-space objects.
4. **A param used by both parts must be declared in both.** The fragment part read `tile`
   and `cam` (to find a pixel's true height for the brick rows). Without `param(vec4 4)` in
   the fragment part too, they were plain floats there, and the shader was refused with
   "param cam is declared differently in the vertex part". The message is clear. Letting a
   declaration in one part count for both would be friendlier. Small, not filed.
5. **No custom vertex data.** `mesh-make` has positions, normals, colours and uvs only, so
   "what is this surface" (floor, wall, wall top, lantern glass) is packed into uv ranges
   (u from 10 is a wall, from 30 glows). It works, but a spare per-vertex value would read
   better. Not filed.
6. **`world-normal` is the normal before the move.** After the vertex part bends a mesh, the
   engine's normals are wrong for it, so the shader takes the flat normal from `dpdx`/`dpdy`
   and lights the tiles itself. This is documented in #749 and expected. The engine's own
   light and fog measure flat distances, so a curved-space game always lights in its shader.
7. **`gay-engine shot` with no input draws before `init`'s effects.** A plain
   `shot lanternfold --out x.png` drew tick 0 without the meshes `init` makes, and printed
   "no mesh tile-0" ... for all 104. `--ticks 2` or any input fixes it. Small, not filed.
8. **A broken shader is reported once per draw, every frame.** While the shader was broken,
   `shot` printed "draw: unknown or broken shader town" about 100 times a frame. Once a
   frame, or once per shader, would be enough. Small, not filed.
9. **Depth precision.** Everything lands inside the unit Klein ball, and far things crowd
   against its rim, so the camera uses `near: 0.0004` and `far: 1`. With 24-bit depth there
   was no z-fighting within the fog's reach (about 4.5 units). A game that wants to see much
   further would need the Poincare ball (better depth spread, but curved lines, so finer
   meshes) or a reversed or float depth buffer. Not a gap for this game.

## Not needed

- Picking (`id`) doesn't follow a vertex part (documented in #749); the game doesn't pick.
- Billboards and ribbons work with a vertex part, but they turn to face the camera in the
  mesh's own coordinates, which mean nothing here; the game uses only meshes.
- Portals and "impossible rooms" are the other kind of non-Euclidean game. They are flat
  space joined in odd ways and need canvases and cameras, not curved space. That is the
  portal example's job.
