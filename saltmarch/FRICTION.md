# Saltmarch: friction log

What building Saltmarch showed about GAY Engine, used the way an outside developer would
(`gay-engine` from `cargo install --git https://github.com/Bogay/ysengine --rev 083fe44
gay-engine --locked`, nothing changed in the engine). The point of this game is an RTS's
load: hundreds of units finding their way in groups and keeping out of each other's way,
box selection and a command panel, fog of war, an economy and build orders kept as data,
a computer opponent, and two players online. Same machine as the others: Linux x86_64
cloud container, 4 cores, no GPU (lavapipe in a window, SwiftShader in the browser).

## Numbers

| What | Measured |
|---|---|
| Game size | about 1,000 lines of YS (1,420 with comments), 170 lines of YAML rules (6 prefabs, the map and the computer's plan), 97 KB of art and sound |
| Load to first frame, headless | 0.41 s, 221 MB peak RSS |
| A match against the computer, early on | 0.5 to 0.6 ms per update |
| Two computers playing, the first 5 minutes (up to about 60 units) | 1.8 ms per update on average, 247 MB peak RSS |
| Battles, headless desktop (`shot`, two armies attack-moving into each other) | 100 units 3.0 ms, 200 units 5.7 ms, **400 units 12 to 15 ms**, 800 units 27 to 31 ms per update; 215 to 224 MB peak RSS |
| Where 400 units' time goes (`shot --profile`) | moving along the fields (waypoints, cost lookups) about 4 ms, pushing apart about 3 ms, per-tick lists and the id map about 1.5 ms, drawing about 1.3 ms: about 30 µs of YS per unit |
| Battles in the browser (headless Chromium, WebGL2; ysc's profiler, YS time per update) | 100 units 5.9 ms, 200 units 11 ms, 400 units 23 ms, 800 units 46 ms: about 1.5 times the desktop |
| Browser pace (SwiftShader) | 25, 23, 19.5 and 12.5 updates a second for 100 to 800 units; 20 a second at the start of a match, so rendering, not YS, sets the pace there |
| Window (`run` under Xvfb, lavapipe) | 12 to 21 updates a second whatever the unit count (100 to 400); F1 showed `tick 40-70 ms, ys 4-15 ms`. Most of the rest is the time-travel history measuring each kept state ([#418](https://github.com/Bogay/ysengine/issues/418), below) |
| Online, two desktops through `serve --lag 60 --jitter 20` (lockstep, delay 4) | in sync: both screens showed the same salt and positions, and both players' recordings replay to the same match. About 10 updates a second, since two software-rendered windows share 4 cores and lockstep runs at the slower one's pace |
| Memory over an hour | PENDING (soak run tonight) |

So on this machine **about 400 units fit in 60 updates a second headless**, and the browser
fits about 250. The cost is plain YS per unit, not the plugins.

## What worked well

- **The nav plugin's flow fields** are exactly what group movement needs: one `nav-flow` per
  goal, shared by every unit going there, and a cheap `nav-step` per unit. Keeping fields in a
  map by goal key, dropping the ones nobody asked for each tick and making the missing ones
  after the step (at most 16 a tick) kept it to a handful of fields even with 800 units.
  `nav-set` made buildings going up and coming down one line each.
- **`nav-flow`'s `"max"` gave fog of war for free**: a multi-goal flow on an all-open grid
  from a side's units, cut off at their sight, is every cell they see. One field per sight
  distance, every ten ticks, never showed in the profile.
- **The spatial plugin** answered "nearest enemy in sight" (one grid per side) and "who
  overlaps whom" without any cleverness in YS.
- **Lockstep online play needed no netcode in the game**: orders come from
  `net-input(in side)`, so a selection, a drag box and a right click are just state.
  `test-init-net` / `test-net-run` checked in a unit test that both machines end in the same
  match, and the relay's `--lag/--jitter` showed it holding up.
- **Rules as data**: prefabs' `props` for unit and building numbers, the scene file's tilemap
  layer for the map, and an `ai:` block in the same file for the computer's build order.
  Tuning the economy (it was far too slow at first) was editing YAML.
- **Mouse input in tests**: `test-step(s {"mouse" {...} "pressed" ["mouse-right"]})` drove
  box selection, right-click orders and building placement in plain checks (28 of them).
- **Error traces** (`in f, calling g` with file and line under `shot`) and **`shot
  --profile`** with source lines made the bugs and the hot spots quick to find.
- **The web export ran unchanged**: selection, placing a building and the fog worked with a
  real mouse in Chromium.

## Friction

Severity as in Sprout's log.

1. **Per-unit YS cost caps an RTS at about 400 units** (medium)
   ([#419](https://github.com/Bogay/ysengine/issues/419)). About 30 µs per unit per update for
   following a field, being pushed apart and looking for targets, with both plugins doing the
   searching. The game already pushes only half the units each tick, keeps each unit's next
   waypoint instead of asking `nav-step` every tick, and gives each side its own grid. An RTS
   wants 500 to 1,000 or more; a native "crowd step" (follow the field, push apart, stay out
   of closed cells) would move the ceiling a long way.
2. **The window is far slower than headless, and now I know why** (high if it holds on real
   GPUs) ([#418](https://github.com/Bogay/ysengine/issues/418), adds to
   [#371](https://github.com/Bogay/ysengine/issues/371)). Every update `run` measures how many
   bytes the new time-travel state adds, which costs in proportion to the state, and an RTS's
   state is big (several 4,000-cell vectors: the map, the nav costs, flow fields, fog). With
   that measuring switched off in a local diagnostic build, the engine's own `games/swarm`
   went from about 26 to 60 updates a second and a 100-unit battle from a fifth of real time
   to full speed; but then the uncapped history grew to 1.35 GB at 400 units. A cheaper
   measure, or a way to turn time travel down for a big game, is needed.
3. **`net-online?` was true offline** (medium, silent)
   ([#417](https://github.com/Bogay/ysengine/issues/417)). It also says yes for any map with a
   `"players"` vector, and I had named each side's selection state `players`. Labels,
   the results screen and whose input drives which side all went wrong without an error.
   Renamed to `pls`.
4. **No YAML data files** (low) ([#420](https://github.com/Bogay/ysengine/issues/420)).
   `data/` takes only JSON, so the rules went into prefab `props` and an extra top-level
   `ai:` key in the scene file, which works because the engine passes scene files through
   untouched. Whether the scene editor keeps that key when it saves wasn't checked.
5. **YS traps** (medium) ([#423](https://github.com/Bogay/ysengine/issues/423), same family
   as [#357](https://github.com/Bogay/ysengine/issues/357)): a fn literal inside a fn literal
   is refused (named `defn`s and `partial` everywhere instead); `clojure.string/join` is an
   unknown symbol at run time while `clojure::math/sqrt` and plain `join` work; a call-form
   `cond(...)` with a `(not(...))` test is "Unexpected end of input"; `": "` inside strings six
   more times; a negative literal as an argument again. Most showed up only when the line ran.
   In review, the editor's lint (`edit --cmd '{cmd: lint}'`) found two silent shadows that
   `run` and `test` never mention: the game's `pop` replaced clojure.core's for the prelude too,
   and `tile-at` the prelude's ([#405](https://github.com/Bogay/ysengine/issues/405)); renamed
   `folk` and `marsh-tile`.
6. **Test errors point at the test helpers** (low)
   ([#421](https://github.com/Bogay/ysengine/issues/421)): a nil reaching `cell-of` was
   reported as `main.ys: ys:32:20` with a comment line of the test prelude quoted; only the
   function names in the trace led to the game's code. `shot` names the right file and line.
7. **`cargo install --git` builds ship without the Rust dependency notices** (low, licensing)
   ([#422](https://github.com/Bogay/ysengine/issues/422)): the install warns that the notices
   couldn't be generated (`cargo metadata --offline` needs crates the install never
   downloaded), and `gay-engine licenses` and every bundle's `THIRD_PARTY_NOTICES.txt` then
   lack the Rust crates.
8. **Fog of war is only cosmetic online** (low, known) ([#44](https://github.com/Bogay/ysengine/issues/44)):
   lockstep gives every machine the whole match, so a modified client sees everything. Fine
   for friends; a competitive RTS needs the authoritative server of #44.
9. **Long simulations don't fit in `gay-engine test`** (low): a 5-minute computer-vs-computer
   match stops at the 20 s call limit ("an endless loop?"), so the long checks are `shot`
   runs with screenshots instead of tests. A per-test limit (or `test --timeout`) would let
   them be checks.
10. **`--net` rooms still have no lobby to go back to** (low, as in Gloamwell): Esc in a match
    joined with `--net` prints "this game has no relay" and keeps playing.

Not friction, but worth knowing: lockstep's pace is the slowest machine's, so the window
slowness in 2 above is also what limits online play here.

## Scored against the readiness audit (v2)

| Audit item | Seen in Saltmarch |
|---|---|
| 3 Memory limit | not hit; 247 MB peak headless; the window's time-travel history is the big user (1.35 GB uncapped at 400 units, see 2) |
| 7 Relay limits | not tested (a local relay with lag only) |
| 10 Soaks | PENDING (tonight) |
| Known limits | about 400 moving, fighting units at 60 updates a second headless on desktop, about 250 in the browser; "a few thousand entities" holds only for entities that do far less per tick |
