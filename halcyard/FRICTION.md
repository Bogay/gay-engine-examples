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

- **The chunk plugin with `mesh-heightfield`'s `border`, `step` and `skirt`**: fine and coarse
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

## Step 2: things, flags, the sundial and the save

| What | Measured |
|---|---|
| Size | about 330 more lines of YS and 90 of tests; two sounds, 44 KB |
| The whole walk (V, 12,100 updates), now with the puzzle | 1.1 to 1.4 ms an update headless, 1.13 of it YS (1.0 before the things) |
| Browser (`tools/web_check.mjs`, 7,760 updates, to where the door opens) | 1.4 ms an update on WebGL2 and 1.9 on WebGPU; 78 of 518,400 pixels differ from the desktop by more than 2% |
| The ending's check (`tools/halcyard_story.ys`) | 0.3 s for 8 states; the same island with a second dial that swallows the hand is caught |

### What worked well

- **`cascades` made a puzzle of the sun**: the needle's 13 m shadow is drawn sharp on a door
  while the hill keeps its own, with one `light3d` whose direction comes from a flag.
- **Logic as data** cost nothing at run time and gave the check, the autopilot's `until` and the
  tests the same moves the player has.
- **`gay script` with `run` and `temp-dir`** is enough to drive a compiler and read its JSON.

### Friction

1. **A tool can't ask a game for its data** (low). `gay script` doesn't load a game's sources, and
   `gay dump` prints the start state, not what the code worked out. A test that prints one line
   of JSON does it, at the price of that line in every test run.
2. **`avgc odds` says that a visitor can get stuck, not how** (medium, avgc). Its own check with a
   path is asked for in avgc #116.
3. **YS traps**: a `{..}` under `defn f()::` is all plain data, so `{a: f()}` holds the text
   "f()"; write a line with `::` for each key. In `\(..)` the arguments are `_1` and `_2`, not
   `%1`. Text with `": "` in it can't stand in a call on a code line.

## Step 3: the ruin

| What | Measured |
|---|---|
| Size | about 430 more lines of YS, three scene files and three prefabs |
| The whole visit (V, 17,800 updates, 4 min 57 s) | 1.0 to 1.4 ms an update headless, 1.22 of it YS |
| Browser (`tools/web_check.mjs`, 9,500 updates, in the ruin's hall) | 1.6 ms an update on WebGL2 and 1.9 on WebGPU; 266 of 518,400 pixels differ from the desktop by more than 2% |
| The ending's check | 27,389 states in 1 min 50 s |

### What worked well

- **Scene files as content for a game with its own drawing**: `scene-file` gives the entities with
  their prefabs merged, and the game takes the solid ones, the lamps and the things from the tags.
- **Point lights** made rooms of plain boxes read as rooms, with no shadow maps underground.
- **Fixed bodies are cheap to swap**: the solid boxes are worked out again after every move and only
  those that changed are sent.

### Friction

1. **`avgc odds` is slow where a visitor can go round in circles** (medium, avgc). Building the graph
   takes a moment; the rest is the exact odds of a random visitor, which this check doesn't need.
   avgc #116 asks for the check alone. With the dial still turning after its answer the graph
   passed the limit of 200,000 states, so the dial now rests there.
2. **An invisible box also stops the camera's ray** (low). The ones over the water are named in the
   ray's `exclude` every update; a body that rays go through would be simpler.

## Step 4: the look

Two styles were built on the same meshes, a soft toon one and this one with ink lines, and compared
side by side before one was kept. Both were one file of shaders.

| What | Measured |
|---|---|
| Size | about 500 more lines of YS, two images made from the height map, three textures gone |
| What stands on the island | 2,426 plants at three finenesses, 2,704 tufts of grass that go along with the camera |
| The whole visit (V, 17,800 updates) | 1.0 to 1.7 ms an update headless, 1.46 of it YS |
| A frame on the software renderer (960 x 540, on the hillside) | 131 ms, from 82 before |
| Browser (`tools/web_check.mjs`, 3,600 updates) | ready in 1.7 s on WebGL2 and 2.3 on WebGPU; 2.3 and 2.8 ms an update; 4,375 and 4,387 of 518,400 pixels differ from the desktop by more than 2%, along the ink lines |
| Memory in a window, going into the ruin and out 14 times | 701 MB after the first, 693 to 731 after that (software renderer, so with the GPU's share) |

It was not tried on a real GPU.

### What worked well

- **`post` on a group with `depth`** gives an ink line in ten lines of shader, with the words left out.
- **Images in a vertex shader** put the grass on the ground with no work an update: YS sends one point.
- **`meshes` with `lod`** took one line for each kind of plant.
- **Shaders that light themselves** (`sun-dir`, `sunlit`) made two whole styles a matter of one file.

### Friction

1. **Lamps don't reach an `unlit` shader** (medium). It can read the sun but not the `light3d` point
   lights, so the ruin's lamps go to every shader as a parameter, by hand, and their glow is worked
   out again there.
2. **An image can't hold data as it is** (medium). Shaders read an asset as linear light, so a height
   in 16 bits takes the sRGB curve back out of both bytes, and every map is written through it.
3. **The editor loses the view of a game that draws its world in a group with a `post`** (medium): the
   scene is drawn by the game's own camera, not the editor's, and the handles don't fit it. A room in the
   editor is drawn without the ink line for that reason.
4. **`lay` and `land` have to be `preload`ed**: until an image is there it reads as 0, which here is
   the sea's floor.
5. **`depth` has to be read at whole pixels**: half way between two, a slope far away looks bent and
   gets a line.
6. **A long `gay shot` keeps the memory of meshes it freed** (low): 20 times into the ruin and out take it
   from 568 to 800 MB, where a window stays about level.

## Step 5: more of it, and changing it while it runs

The islet over the bridge was added to see whether the game grows the way its README says.

| What | Measured |
|---|---|
| The islet | one line in `data/items.yaml`, 44 in `data/island-halcyard.yaml` (11 of them the autopilot's way), 6 in the script that draws the height map; none in `src/` |
| The whole visit (V, 19,900 updates, 5 min 32 s) | 2.0 ms an update headless with the profiler on, 1.70 of it YS |
| Browser (`tools/web_check.mjs`, 3,600 updates) | 3.0 to 3.4 ms an update on WebGL2 and 3.3 to 3.9 on WebGPU; 4,471 and 4,509 of 518,400 pixels differ from the desktop by more than 2%, along the ink lines |
| The ending's check | 54,173 states in 1 min |

### What worked well

- **A save from before the islet**: the last version's autopilot played a whole visit, and its save
  opens here with "Tablets 5 of 6" and the islet still to do. Keeping flags by name was enough.
- **New data in a running visit**, since the engine reloads `data/` (#1181): a wall added to the
  island's file stands on the beach a moment later, and it is solid.
- **`defonce`** keeps what was read from `data/` when the file that holds it is edited: only a changed
  `init` or changed data reads it again.

### Friction

1. **A game has to notice new data by itself** (low). What is drawn from the data changes at once, but
   physics bodies were made by effects long ago. The game compares a hash of the data in every update and
   makes the world again; an input that says "the data was reloaded" would do.
2. **A character pressing the edge of a box reports "up"** (medium). `phys-touching` names a ceiling
   with nothing overhead, and a game that stops the rise for it hangs the visitor in the air at the box's
   rim. Here a bumped head also has to have stopped the rise.
3. **A character between two edges sticks** (medium). Where two boxes leave a gap narrower than the
   capsule, it neither falls nor is on the ground. The game lets go of the walking keys and allows a
   jump, and the wheels in the ruin stand further from the walls. Of 135 jumps at every side of them none
   hangs now; 19 did.
4. **A post that steps by `1 / size` steps in the game's pixels, not the window's** (medium, found with
   Celmere). In a window of another size it read between pixels, and far slopes were ruled with lines.
   `fwidth(uv)` is one pixel of the window.

## After step 5: the ending's check, faster and with a path

avgc now has the check asked for in its #116: `avgc verify` reports a play that can go on but can never
reach an ending, with the way there. `tools/halcyard_story.ys` uses it in place of `avgc odds`.

| What | Before | Now |
|---|---|---|
| The whole check, over the same island | 1 min 1 s | 2.4 s |
| When a visitor can get stuck | says that they can | also prints the moves that lead there |

The check moved into the game's tests: `tests/ending.ys` walks the same moves with the engine's
`explore` plugin, so `gay test` runs it and neither avgc nor typst is needed. `tools/halcyard_story.ys`
named above is gone.
