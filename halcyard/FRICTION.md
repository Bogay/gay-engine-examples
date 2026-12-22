# Halcyard: friction log

What building Halcyard shows about GAY Engine as a place for a kilometre of open ground. It is
built in five steps; each adds its numbers and gaps here. The engine is main with the third of
its three changes for this game (preload #1166, cascades #1169, chunked ground #1173), nothing else
changed. Same machine as the other examples: Linux x86_64 cloud container, 4 cores, no GPU
(lavapipe on the desktop, SwiftShader in Chromium), so the GPU times only compare with each
other.

## Step 1: the island, a visitor and the autopilot

| What | Measured |
|---|---|
| Size | about 450 lines of YS and 90 of tests; 616 KB of assets, 79 KB of height map |
| Start to the first frame, headless | 0.7 s: reading the map and making the coarse chunks of the whole island |
| The whole walk (V, 10,140 updates, 1.2 km) | 1.0 ms an update headless, 0.9 of it YS: input 0.2, the view 0.2, the ground 0.25 |
| Making a fine chunk (33 x 33 heights, mesh, skirt and solid body) | 6.2 ms of YS: `mesh-heightfield` 4.8, the heights' curve 1.4; 124 chunks along the walk, at most one an update |
| Slowest update | 8.9 ms in the last 600 of the headless walk, 22 ms in a window |
| In a window (Xvfb, 960 x 540) | 1.1 ms of YS an update, 40 ms of GPU a frame |
| Memory | state 164 KB, YS heap 40 MB (63 MB in a window with its history) |
| Browser (headless Chromium, `tools/web_check.mjs`, 3,600 updates) | ready in 0.9 s on WebGL2 and 0.7 s on WebGPU; 1.2 and 1.5 ms an update; both draw the desktop's frame (1,106 of 518,400 pixels differ, along the water) |

The ground costs less than expected: a chunk is made well inside a frame, so nothing had to be
spread over several updates. What the walk leaves for later steps is the GPU, once there are
trees and grass.

### What worked well

- **The chunk package with `mesh-heightfield`'s `border`, `step` and `skirt`**: fine and coarse
  ground of different resolution join with no crack and no change of light at the seam.
- **A mesh body from the same triangles as the drawn chunk** holds the visitor the whole way
  round; the walk was on the ground in every update but the first eight.
- **Cascades**: one key took the sun's shadow from 40 m to 420.
- **`image-repeat`** made one shader enough for the ground, on every backend.

### Friction

1. **`env.data` reads one flat folder** (low). The plan keeps everything a designer adds in one
   folder with subfolders (`content/islands/<id>/`), but the engine reads only `data/*.yaml` and
   `data/*.json`. The island's files are told apart by name instead (`island-halcyard.yaml`,
   `heights-halcyard.json`).
2. **A capsule floats on a slope** (low, not a bug). It rests on its side there, so drawn feet
   hang up to 0.1 m over the ground; a ray down says how far to drop them.
3. **A shader's image reads clear until it has loaded** (low, documented). The ground would be
   invisible for the first frames in a browser, so the title asks with `pick-preload` and waits.
   `tools/web_check.mjs` never let the page fetch in between updates, so it got `--settle`.
4. **YS traps**: a `=>: vector:` with lines under it is a YAML error (drop the `=>:`), and a
   top-level name can't use one defined further down in the same file, though a function can.
