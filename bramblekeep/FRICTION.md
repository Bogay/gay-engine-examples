# Bramblekeep: friction log

What building Bramblekeep showed about GAY Engine, used the way an outside developer would
(the engine from `cargo install --git https://github.com/Bogay/ysengine --rev 917553d
gay-engine --locked`, nothing changed in the engine). The point of this game is a tower
defense at scale: a big tile map, pathfinding for every bug through a maze the player
builds, hundreds of plants and their shots, waves read from YAML, an upgrade panel and
saves. Same machine as the other games: Linux x86_64 cloud container, 4 cores, no GPU
(lavapipe).

## Numbers

| What | Measured |
|---|---|
| Game size | 1,208 lines of YS, 93 lines of tests (28 checks), 192 KB of art and sound, 84 KB of YAML maps and waves |
| Load to first frame, headless | 0.42 s, 224 MB peak RSS (`shot --ticks 1`) |
| Meadow (96 x 60), the gardener plays all 15 waves at x3 | wins with 5 of 20 keep left, 1,280 bugs; 1.0 ms per update on average over 40,026 updates |
| Mire (160 x 100, four burrows), the gardener plays all 25 waves at x3 | wins, 10,124 bugs; 1.5 ms per update over 150,030 updates; 607 MB peak RSS over the run |
| Stress test: 240 full-grown plants, about 1,400 bugs on average and up to 1,700, first 40 s | **9.9 ms per update** headless, 9.75 ms of it YS; moving a bug 2.3 µs, a plant's turn 1 to 3 µs |
| The same stress test before the bugs were split into maps of 8 keys or fewer | 22.8 ms per update ([#397](https://github.com/Bogay/ysengine/issues/397)) |
| ...and before culling the bugs to the view and keeping the plants' batch | 33.4 ms per update |
| The wall-off test on the mire (`nav/set`, `nav/flow`, `nav/dist` per burrow and bug) | 3.6 ms, once per cell the mouse enters with a plant picked ([#401](https://github.com/Bogay/ysengine/issues/401)) |
| Window (Xvfb, lavapipe), meadow and mire without bugs | 60 updates/s, tick 1.4 and 2.0 ms (F1) |
| Window, stress test | about 20 updates/s; with F1 open 5/s, tick 256 ms of which YS 8 ms ([#408](https://github.com/Bogay/ysengine/issues/408)) |
| Web export (`bundle --web`, 11 MB), headless Chromium, WebGL2 | ready 0.8 to 0.9 s; meadow 1.5 ms per tick at 60 fps; stress test 12.9 ms per tick (25 ms worst), 38 fps; WebGPU (SwiftShader) runs it too, at 10.4 ms per update unthrottled (review, `tools/web_check.mjs`) |
| Memory over an hour | PENDING (in `tools/soak.sh` since review; next soak run) |

So headless, YS keeps a real tower defense at 60 updates a second with about 1,500 bugs
and 240 plants on a 16,000-cell map, and the nav and spatial plugins are a small part of
the tick. The ceiling is per-entity YS work, which was twice as high until the bugs were
reshaped around a map-size cliff nobody would guess from outside. In a window, the
stress test falls far behind, and the time is neither YS nor the GPU.

## What worked well

- **The nav plugin** is the whole of the bugs' pathfinding: one `nav/flow` toward the
  keep's four cells, a `nav/step` when a bug reaches a cell, `nav/dist` for "first in
  line" targeting, `nav/set` when a plant goes in or comes out. Routes for drawing are a
  `nav/step` loop from each burrow. About 40 lines in all, and never near the top of the
  profile.
- **The spatial plugin**: one `spatial/grid` of the bugs a step; plants, thorns, seeds and
  sparks ask `spatial/near`. Fast, and the index lists made damage-by-index easy.
- **Scene files and prefabs as game data**: the ground is a tilemap layer the scene
  editor can paint, burrows and the keep are tagged entities, and the waves sit in the
  same file under the game's own key. The editor kept `waves`, `start` and `stress` when
  it saved the map (checked with `gay-engine edit --cmd`). Plants and bugs as prefabs with
  `props` read just as well.
- **Determinism made an autopilot cheap**: the gardener plays whole runs headless, so
  `shot --input ... --state` gave full-game numbers and the bug that stalled a wave.
- **`tilemap` with a slice of the rows**, `sprites` batches with `regions`, `rots` and
  `colors`, `camera-view` and `camera-to-world`, ui kit buttons and menus, the scene stack,
  `input.yaml` actions and save slots all worked as documented.
- **Tests**: field, planting and the wall-off test, bugs walking and leaking, every shot,
  waves from the YAML, growing, digging up, saves and the stress setup, 28 checks.

## Friction

Severity as in Sprout's log: **high** blocks or badly slows a shippable game, **medium**
costs real time or needs a workaround in every game of this kind, **low** is polish.

1. **Maps of 9 or more keys are 3 to 5 times slower** (high for entity-heavy games)
   ([#397](https://github.com/Bogay/ysengine/issues/397)). A bug started as one map of 21
   keys. Profiling showed 6.4 µs per bug to move it; a bench showed the cliff: `assoc` of
   two keys costs 0.69 µs on an 8-key map and 3.3 µs on a 9-key one, reads 3x more.
   ysc keeps up to 8 entries as a vector and switches to two persistent trees after that.
   Splitting each bug into three maps of at most 8 keys halved the stress test.
2. **The window is far slower than headless when many small values change each tick**
   (high if it holds on real GPUs) ([#408](https://github.com/Bogay/ysengine/issues/408),
   more data for [#371](https://github.com/Bogay/ysengine/issues/371)). 16 draw commands,
   8 ms of YS, 256 ms ticks; the plain maps with the same big flat vectors in the state run
   at full speed, and the history held only 67 states, so the per-tick history or the
   state view looks like the cost.
3. **YAML game data has no folder of its own** (medium)
   ([#399](https://github.com/Bogay/ysengine/issues/399)). `data/` takes only JSON. Waves
   went into the map's scene file and plants and bugs into prefabs, which works, but the
   first editor save drops the comments that explain the wave format, and neither is what
   those files are for.
4. **"Would this plant wall the keep off?" costs a whole flow field, and has a trap**
   (medium) ([#401](https://github.com/Bogay/ysengine/issues/401)). 3.6 ms per test on the
   mire, so the game caches it per hovered cell. The gardener first planted only "off the
   route" without a test, and with diagonal steps two plants on the corners of a diagonal
   step closed it: a burrow was sealed, its snails stood still, and the wave never ended.
5. **YS traps, again** (medium) ([#357](https://github.com/Bogay/ysengine/issues/357)):
   - `:when (not(...))` in a `for` binding calls the boolean ("can't call a boolean");
     write `:when not(...)`;
   - `1e12` is an invalid number;
   - `ceil` is an unknown symbol on ysc while `floor` works (`clojure::math/ceil` does);
   - a `defn` in a test file is not hoisted: a helper used above it is "unknown";
   - nested `\(...)` fn literals, a string with `": "` (twice) and
     `min(f.w int(x) + 1)` (mixed infix in call arguments, caught by
     `tools/ys_infix_check.py`).
6. **No way to ask whether the mouse is over a widget** (low)
   ([#400](https://github.com/Bogay/ysengine/issues/400)). The game keeps its own copy of
   the HUD rects so a click on the build bar doesn't also plant under it.
7. **Every `gay-engine edit` warns that the engine's own plugins were made for 0.1** (low,
   bug) ([#398](https://github.com/Bogay/ysengine/issues/398)).
8. **Small CLI things** (low) ([#359](https://github.com/Bogay/ysengine/issues/359)):
   `shot --out out/x.png` with no `out/` folder fails with "No such file or directory (os
   error 2)" and no path; `gay-engine shot --help` and `gay-engine help shot` are errors.
   On the web, "Quit" on the title does nothing, and the game can't tell to hide it.

## Scored against the readiness audit (v2)

| Audit item | Seen in Bramblekeep |
|---|---|
| 3 Memory limit | not hit; 224 MB at load, 607 MB peak over a whole mire run headless |
| 10 Soaks | PENDING (tonight) |
| Known limits: a few thousand entities | about 1,500 bugs plus 240 plants and their shots at 60 Hz headless, with entity maps kept to 8 keys (1); far fewer in a software-rendered window (2) |
