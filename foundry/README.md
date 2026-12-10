# Foundry

A small factory game made with GAY Engine as a readiness test. Mine iron and copper,
smelt them into plates and wire, assemble gears and circuits, and carry everything on
belts to a hub. Deliver 100 circuits to win.

| | |
|---|---|
| Pick a tool | 1-6 or the toolbar: belt, miner, furnace, assembler, hub, remove |
| Build | left click; drag a belt to lay a line around buildings |
| Remove | right click |
| Turn | R |
| Assembler recipe | E over an assembler (gear or circuit) |
| Move the view | WASD or arrows; the wheel zooms |
| Save / load | K / L (it also saves every two minutes) |
| Menu | Esc |
| Stress test | B builds 24 rows of 100 belts full of items |

Recipes: a furnace turns iron ore into a plate (1.6 s) and copper ore into two wire
(1.2 s); an assembler makes a gear from two plates or a circuit from a plate and two wire.
Miners dig the ore they stand on every 1.5 s. Each building pushes what it makes to the
cell it faces.

## What it uses

- **Grid simulation in YS**: belts, items and buildings are maps keyed by cell index;
  `src/20-sim.ys` steps buildings, then moves items along belts and passes them on.
- **Pathfinding**: dragging a belt runs `grid-path` (A*) in a box around the two ends, so
  a belt line goes around buildings (`src/30-build.ys`).
- **Procedural map**: `noise-grid` makes the ore patches from the seed, with one patch of
  each next to the start.
- **Drawing in batches**: the ground of the cells on screen is one `tilemap`, and belts,
  buildings and items are three `sprites` batches with rotations, in one camera group
  that pans and zooms.
- **Saves**: the factory goes in the `world` slot as flat lists (114 KB for the stress
  layout); the ore isn't saved, the seed makes it again.
- **ui kit**: the toolbar buttons, the title and pause menus.

## Running it

```bash
gay-engine run foundry                       # play
gay-engine test foundry                      # the tests in tests/
gay-engine replay foundry foundry/demos/circuits.jsonl   # watch a circuit factory build itself
```

`assets/` is made by `python3 tools/foundry_art.py` and the demo by
`gay-engine script tools/foundry_demo.ys foundry/demos/circuits.jsonl`.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
