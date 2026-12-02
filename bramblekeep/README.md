# Bramblekeep

A tower defense made with GAY Engine as a readiness test. Bugs crawl out of their
burrows toward the keep. Plant hedges to make them walk a long maze, and thornbushes,
gourds, frostmint and firefly jars along it to squash them. Any cell of grass, flowers,
dirt or mud takes a plant, so the bugs' road is whatever you leave open; a plant that
would wall the keep off entirely is refused.

| | |
|---|---|
| Plant | pick a plant (1-5 or the bar along the bottom), then click the field |
| Pick a plant on the field | click it: the panel grows it (U), digs it up for 70% back (X) or changes what it aims at (T: first in line, toughest, nearest) |
| Send the next wave | Space, N or the button at the top |
| Speed | F or the x1 button: x1, x2, x3 |
| Pan, zoom | arrows or WASD, right or middle drag; the wheel zooms at the mouse |
| Menu | Esc (when nothing is picked) or P |

Two maps: **Meadow** (96 x 60 cells, two burrows, 15 waves) and **Mire** (160 x 100
cells, four burrows, rivers with fords, 25 waves growing to about 1,300 bugs a wave). The
game saves when each wave is cleared, and **Continue** on the title picks the run up at
the next wave. The title also has **Watch the gardener** (an autopilot plays the meadow,
or the mire) and **Stress test** (the gardener's hedge maze across the mire with 240
full-grown plants, and the map's `stress` wave of 2,300 bugs, three times).

| Plant | Does |
|---|---|
| Hedge | nothing but block the way; 3 gold, for mazes |
| Thornbush | quick thorns at one bug |
| Gourd | lobs a seed that bursts on every walker near where it lands |
| Frostmint | hurts and slows every bug near it |
| Firefly jar | a spark that jumps from bug to bug |

Bugs: beetles, quick ants, armored snails (thorns barely scratch them), moths (they fly
over everything, straight at the keep) and the stag beetle.

## It's all data

- **Maps** are scene files, `scenes/meadow.yaml` and `scenes/mire.yaml`: the ground is a
  tilemap layer, the burrows and the keep are entities tagged `gate` and `keep`. The
  scene editor opens them (`gay-engine edit bramblekeep`) and keeps the game's own keys.
- **Waves** live in the same files under `waves`, written by hand: each group sends
  `count` bugs of one kind, one every `every` seconds, from `at` seconds into the wave,
  from a named burrow or each in turn; `hp`, `speed` and `bonus` per wave. `start` is the
  gold and keep a run starts with.
- **Plants and bugs** are prefabs: `prefabs/thorn.yaml` names the plant, its key, its
  shot and its levels (each level only says what changes), `prefabs/beetle.yaml` the
  bug's hp, speed, bounty, harm, size and armor.

`tools/bramblekeep_maps.py` makes the ground, burrows and keep from a seeded noise and
keeps every other key in the file (the waves).

## What it uses

- **The nav plugin** (`requires: [nav]`): the map's walkable cells become a `nav-grid`
  (mud costs 3), and one `nav-flow` toward the keep's four cells steers every walker
  (`nav-step` each time a bug reaches a cell). Planting closes the cell with `nav-set`,
  makes the flow field again and checks that every burrow and every bug still reaches
  the keep; the same test colours the plant under the mouse red when it would wall the
  keep off (`src/20-field.ys`).
- **The spatial plugin** (`requires: [spatial]`): one `spatial-grid` of the bugs a step;
  each plant asks `grid-near` who is in range, each thorn and seed who it hits, each spark
  who to jump to (`src/40-plants.ys`).
- **Batching and culling**: the ground is one `tilemap` of only the cells in view, the
  plants, bugs, thorns and seeds are one `sprites` batch each (bugs off screen are left
  out), health bars two `rects` batches.
- **Scene files, prefabs** and `scene-tilemaps` for all the data above.
- **ui kit** buttons and menus, the **camera** (`camera-view`, `camera-to-world`), the
  scene stack (pause over the run), **input actions** from `input.yaml`, and saves.

## Running it

```bash
gay-engine run bramblekeep                 # play
gay-engine test bramblekeep                # the tests in tests/
```

`assets/` is made by `python3 tools/bramblekeep_art.py bramblekeep`.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
