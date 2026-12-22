# Hollowpane: friction log

What building a portal puzzle game showed about GAY Engine, used the way an outside developer
would. The first version (2026-12-09, four floors on a grid) asked whether a game can draw views
into other places with the engine's parts. It could, with gaps, and the engine has closed most
of them since. This version (2026-12-22, engine from ysengine main at 2bf7c29) uses those fixes,
and asks the next question: do scene files, scripts and 3D physics carry a whole puzzle game?
**Yes**, with the papercuts below. Same machine as the other examples: Linux x86_64 cloud
container, 4 cores, no GPU (lavapipe on the desktop, SwiftShader in Chromium).

## Numbers

| What | Measured |
|---|---|
| Game size | about 1,350 lines of YS in `main.ys` and `src/` (1,010 without comments and blank lines), 140 in tests; 12 scene files, 17 prefabs |
| The autopilot's climb (all twelve floors, 8,500 updates) | 3.1 to 3.7 ms per update headless (release), view, physics and scripts included |
| `shot` at 640 x 360 (lavapipe, PNG writing included), floor 5 through the rose pane | about 12 ms a frame with views off (`T` to 0), 18 ms one deep, 22 ms two deep, 24 ms three deep |
| `shot --scale 2` (1280 x 720), the same frames | about 32 ms with views off, 46 ms one deep, 53 ms two deep, 58 ms three deep |
| Browser, headless Chromium (offscreen, `tools/web_check.mjs --press v --ticks 240`) | ready in 1.2 s on WebGL2 and 1.1 s on WebGPU; 3 to 4 ms per update; the two frames differ in 45 pixels |
| Web export (`bundle --web`) | 28 MB, 98 files, physics included |
| Tests | 24 checks of the panes, weights, light, wardens and save, and the autopilot climbing every floor without starting one again |

The frame times are from a shared machine and moved by a third between runs; the first run of
the two and three deep views at 640 x 360 took 35 and 42 ms and is left out. Version one took
60 ms with views off and 146 ms two deep at 1280 x 720. The floors and the way of measuring
differ, so that is only a rough comparison.

## What the first version's gaps became

| Gap | Now |
|---|---|
| Mesh shaders' `xy` bent on slanted surfaces | fixed (ysengine #748) |
| No clip plane on `camera3d` | `clip: [nx ny nz d]` (#1081). Walls no longer have to line up with a grid, and a weight halfway through a pane is cut, where it used to pop |
| A view cost a whole-frame pass however small the pane | `scissor` on a group (#1093) |
| An `into` image was drawn even when nothing shows it | skipped by the engine (#1100) |

## What worked well

- **One world list for every view.** With `clip`, the commands of the world are made once and
  drawn from every camera. The first version made a cut-down list for each view.
- **`listens` keeps the wiring in the scene file.** No plate, lens or lever in the code knows what
  it opens. A new floor is a scene file, a line in `src/10-floors.ys` and a route for the
  autopilot.
- **`scripts-step-tree`** puts a gantry before the warden on it, so the warden aims from where it
  stands this tick.
- **The editor opens each floor as it plays**, once `init` reads `env.edit`. Without that it
  showed the title over floor 1 whichever floor was open.
- **An autopilot is the level checker.** It kept falling between the floor and the last gantry,
  so the gantry was slowed down before anyone else met it.

## Gaps

1. **The wrong message for a mesh shader's mistake.** A shader used only on meshes called `noise`
   with a 2D point (it takes a number; `noise2` takes a point). The error said `invalid field
   accessor "world"`, which was about something else: the shader is checked as a 2D shader and
   as a mesh shader, and when both fail only the 2D message shows. A shader that reads
   `world` can only be for meshes, so its mesh message is the one to show.

2. **A character can't walk into a hole that moves.** The slab behind a pane is a solid body, and
   a body can't have an opening. The game takes over near a pane and places the glasswright with
   `phys-set` until they are out of the frame. It works, and it is 40 lines of care about edges
   and sills that a "don't collide with this body for now" on `phys-move` would mostly remove.

3. **A test that changes the state loses its physics world, quietly.** `assoc` on a state makes one
   with no world, so the bodies stand still and nothing says why. `test-with-world` puts it back
   and docs/testing.md explains it, but the first sign is a check that fails far from the cause.

4. **Coloured light through a pane doesn't cross.** A lamp lights its own side only. The game
   puts a small light at each pane, which is enough for the look.
