# Dustline: friction log

What building Dustline showed about GAY Engine for a small arcade racer, used the way an
outside developer would (the engine from `cargo install --git https://github.com/Bogay/ysengine
--rev a9c68e9 gay-engine --locked`, nothing changed in the engine). The point of this game is
a track mesh built with `mesh-make`, a chase camera, speed, and many static props. Same
machine as the other examples: Linux x86_64 cloud container, 4 cores, no GPU (lavapipe on
the desktop, SwiftShader in Chromium).

## Numbers

| What | Measured |
|---|---|
| Game size | 806 lines of YS (576 without comments and blank lines; 71 more in tests); 220 KB of assets, 156 KB of it sound |
| The track | 250 samples 3 m apart (a 750 m lap); 8 meshes made at run time (road, 2 shoulders, 2 barriers, 2 banks, the ground: about 10,600 vertices); 446 props: 318 cacti and bushes and 18 flags as billboards, 99 rocks, 11 tyre stacks |
| Load to first frame, headless | 1.07 s (Brassdeep: 1.02 s), most of it laying out the track and the props at load |
| The autopilot's whole race (6,000 updates: 3 laps, then the results with the rivals still driving) | 2.5 ms per update headless, view included; 2.36 ms of it YS; state 22 KB, YS heap 45 MB at peak |
| Where those 2.36 ms go | culling the billboards (1.0 to 1.2 ms, see 1), the four cars' 36 parts (0.4 ms), driving four cars (0.3 ms: `locate` 0.17 ms), input actions (0.2 ms) |
| GPU, headless `shot` (lavapipe) | 21 ms a frame at 640 x 360 |
| In a window (Xvfb, lavapipe, zoom 2: 1280 x 720), mid-race | 42 FPS, 61 updates a second; F1 showed tick 3.4 ms, YS 3.3 ms, GPU 15.4 ms, 199 draw commands |
| Browser, headless Chromium (offscreen, `tools/web_check.mjs`, 2,100 updates of the autopilot) | ready 1.2 s on both; 3.0 ms per update on WebGL2, 3.4 ms on WebGPU; both draw the desktop's frame (2.5% of pixels differ a little, in the far distance) |
| Web export (`bundle --web`, from an engine checkout at the same rev) | 17 MB, 57 files |
| Tests | 26 checks in `tests/dustline.ys`: the track, its meshes, the props, driving, barriers, shoulders, boosts, laps, bumps, the countdown and the finish |

### The props, three ways

Watching a race in the Xvfb window, F1 read at the same moment of the race (tick 1,350):

| How the props are drawn | draw commands | tick (YS) | GPU | FPS |
|---|---|---|---|---|
| billboards: all of them, a list made once at load; rocks and tyres: one baked mesh | 438 | 2.18 ms (2.08) | 20.2 ms | 34 |
| the same, but rocks and tyres as one `mesh` command each (B) | 569 | 2.57 ms (2.45) | 21.7 ms | 32 |
| billboards culled in YS (near and in front of the camera); one baked mesh (the game's default) | 199 | 3.43 ms (3.32) | 15.4 ms | 42 |

So: baking static meshes with `mesh-make` is worth it (131 fewer commands for 99 rocks and 11 tyre stacks, 0.4 ms of CPU
a tick, even though the separate commands were also a list made once); and culling
billboards in YS costs 1.2 ms of CPU but saves 5 ms of GPU on lavapipe, so the game does
it. On a real GPU that trade would probably go the other way (1).

## Since then (engine main c455c85, 2026-12-05)

Three of the gaps below are fixed in the engine, and the game now uses the fixes:

- **Billboards are batched and culled by the engine** (#588, for 1). Each kind of cactus
  and bush, and the flags, is one `billboards` command over a list made once at load, and
  the engine skips what is behind the camera. The YS culling is gone, so the desert is
  three times as dense (1,079 billboards and 290 rocks and tyre stacks, from 336 and 110)
  and props reach 110 m from the road instead of 50 m.
- **Each car is one 3D `group`** (#563, for 2): its 9 parts are written once in the car's
  own space, and the group's `pos` and `rot` place it. With the cost gone, cars now pitch
  on the hill (from the track's height ahead and behind) and roll in turns.
- **The ground texture repeats** (#582, for 3): the sand is one quad with uvs 0 to 30 and
  `repeat: true`, instead of a grid of squares with four corners each.
- **Desert haze** (#633): the camera's `fog` fades far props and mesas into the sky's sand
  colour, which also hides where the denser props stop.

The autopilot's whole race (6,000 updates), headless: **0.9 ms per update** (p50 0.78 ms)
with three times the props, from 2.1 ms (p50 1.89 ms) before. The last frame's GPU time
on lavapipe is 27 ms (17 ms before), for about three times as many things on screen.
The tables below are the numbers from when the game was written.

## What worked well

- **`mesh-make` for a track.** The road, shoulders, barriers and banks are each one
  `mesh-make` of a strip of quads along the samples, built once in `init`: a race track
  from 12 points in about 100 lines. Textures on the road (a dashed centre line every
  other quad), the barriers and the sand came out right on WebGL2, WebGPU and the desktop.
- **The curve module.** `curve-catmull-points` with `"closed" true`, `curve-bake` and
  `curve-at` gave evenly spaced samples with headings. It is a 2D module, but a 3D track
  is just its points on x and z with a height added.
- **A car without a physics engine.** Speed, steering, barriers, shoulders, boosts, laps
  and bumps are 120 lines of plain YS, deterministic, and fully testable with
  `gay-engine test` (unlike a Rapier game, #353).
- **Voices for the engine sound.** One `play-sound` with an `"id"`, `"loop" true` and a
  `"pitch"` from the speed, returned every update, is a car engine. The docs' example is
  exactly this.
- **The rivals and the autopilot use the player's control map**, so one driver function
  gives three opponents, a demo and an end-to-end test (a whole race in 15 s headless).
- **Determinism**: the web export and the desktop draw the same frame after 2,100 updates.
- **`lint` caught real problems**: a constant named `NS` replaces `*ns*` for all code
  (`shadow-core`), and five `vec(map ...)` it suggested as `mapv`.

## Friction

Severity as in Sprout's log.

1. **Fixed by #588.** **Billboards: no batch command and no culling** (medium)
   ([#553](https://github.com/Bogay/ysengine/issues/553)). 318 cacti and bushes and 18 flags
   are one command each, and the engine draws them all, behind the camera or 300 m away.
   Culling them in YS is the biggest cost in the game (1.0 to 1.2 ms of 2.4 ms), and it
   still pays for itself on a software GPU (table above). A `billboards` batch like
   `sprites`, and frustum culling in the engine, would remove both costs.
2. **Fixed by #563.** **No parent transform for meshes** (medium) ([#550](https://github.com/Bogay/ysengine/issues/550),
   found by Skerrywind). Each car is 9 parts placed in YS with a hand-written yaw rotation
   (0.4 ms for four cars); the cars don't pitch on the hill or roll in turns, because
   doing that per part in YS was not worth it.
3. **Fixed by #582.** **Mesh textures don't repeat** (low here) ([#549](https://github.com/Bogay/ysengine/issues/549)).
   The road, shoulders, barriers and ground give every quad its own four corners for
   their textures to repeat; for a strip that costs little, but the road can't have
   smooth normals across quads.
4. **The track's numbers live in YS** (low, no issue). Placing boost pads, the grid and
   the start by distance along the lap works, but there is no way to see the track while
   editing those numbers short of running the game; the scene editor's 3D tool shows
   entities, not meshes made at run time. A track editor is a game's own business, but a
   game-made mesh showing in the editor would help.
5. **Closed upstream.** **"no mesh" warnings on the first frame** (low) ([#551](https://github.com/Bogay/ysengine/issues/551),
   found by Skerrywind). `run` logs a dozen "no mesh" lines for the 9 meshes `init` makes
   (the title draws them before the `mesh-make` effects land); nothing is wrong after that.
6. **YS traps, again** (low) ([#357](https://github.com/Bogay/ysengine/issues/357)):
   - `best: nil` in a data block (`defn new-car(...)::`) is the string `"nil"`, not nil
     (YAML's null is `null`); `fmt-time` then failed far away ("expected a number, got
     string");
   - `"half" (if(c a b))` in a `hash-map(...)` calls the result of the `if`
     ("can't call a boolean");
   - a test name with `": "` in it (`"the road: four corners"`) is a YAML error;
   - `fn([i side] ...)` must fit on one line, so every multi-line helper is a `defn`.

## Scored against the readiness audit (v2)

| Audit item | Seen in Dustline |
|---|---|
| 3 Memory limit | not hit; 45 MB YS heap at peak |
| 10 Soaks | not run (a race is short; the autopilot can race again from the title if wanted) |
| Known limits: 3D | a racer with a made track, a chase camera and a few hundred props runs at full speed; billboards (1) and parenting (2) are the gaps |
| Testing | the whole game is plain YS, so every rule is tested without the renderer |
