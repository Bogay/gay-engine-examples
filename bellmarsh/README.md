# Bellmarsh

A small adventure made with GAY Engine to find out how far the scene editor goes. Fog has
closed the marsh since its three bells stopped, and no boat will cross. Walk between four
places, find a key, a rope and a clapper, and ring the bells again. It takes a few
minutes.

| | |
|---|---|
| Walk | Arrows, WASD, d-pad or left stick |
| Talk, pull a lever, ring a bell, go on | Space, E, Z, Enter, pad A |

## Made in the editor

Every entity was placed, wired and changed with `gay edit bellmarsh`, in its window or through
its `--cmd` commands; so were the tile maps, the tileset, the sheets' regions, the clips, the
prefabs and `input.yaml`. What had to be done by hand in the YAML, and why, is in
[FRICTION.md](FRICTION.md). The code, the talk and the art were written outside the editor.

- **Scenes**: `quay` (where it starts), `marsh`, `chapel` and `undercroft`, in `scenes/`. Open
  any of them in the editor and press Play: the game starts in the scene that is open.
- **Ways between them** are `way` prefabs: an entity with the `door` script, whose props say
  which scene (`to`), at which entity to arrive (`at`), how much ground it covers (`size`) and
  what it needs (`needs: key`). An arrival point is an entity with nothing but a place and a
  `face`.
- **Wiring** is data on the receiver: `gate2` in the undercroft has
  `listens: {pulled: [lever1, lever2]}`, and the levers know nothing about gates.
- **Standing in the way**: a tile is solid when the tileset says so (`tiles: water: solid`),
  unless the `over` layer has another tile on it (boards over water). An entity's `foot` prop
  is the box it stands on.

## The code

| File | What it does |
|---|---|
| `src/10-places.ys` | Spawns one scene at a time; what you changed in a place (levers, gates, things taken) is put back when you return |
| `src/20-scripts.ys` | The scripts the entities name: hero, lantern, talker, pickup, door, lever, gate, bell |
| `src/30-play.ys` | The tick, the events the scripts send, the fog, the bag and the talk box |
| `dialogue/bellmarsh.yarn` | The talk, in Yarn; it asks the game `has("key")` and `rung()` |

`gay test bellmarsh` plays the whole game, from the first word to the third bell.

The art and sounds are made by `tools/bellmarsh_art.py` (Pillow and numpy).
