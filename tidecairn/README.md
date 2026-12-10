# Tidecairn

An original voxel sandbox, made with GAY Engine as a readiness test. You come ashore on
islands of turf, peat, chalk and slate that a slow tide washes over. Dig blocks, carry
them, build with them, and light the three tide-lights: stack a cairn of at least four
blocks on a waystone and set an ember on top. The world is endless in every direction,
made from the seed as you walk, and your changes to it are saved.

| | |
|---|---|
| Walk | WASD, arrows, left stick |
| Look | mouse (the cursor is locked while you play), Q and E, right stick |
| Jump / swim up | Space, pad A |
| Sink (flying, swimming) | Shift, pad B |
| Fly on and off | F, pad Y |
| Dig | left click, X, pad RT |
| Place | right click, C, pad LT |
| Pick a block | 1 to 7, wheel, Tab, pad bumpers |
| Draw distance | N nearer, M farther |
| Details (chunks, files, how it is drawn) | G |
| Pause | Esc, P, pad Start (then Q saves and goes back to the title) |

On the title, Enter or a click goes ashore (or carries on a saved world), N starts a new
world, V watches the autopilot fly over the islands, and B flies the benchmark route for 40
seconds and quits (use it with `run --profile`).

## How it is made

- **Blocks** (`src/10-blocks.ys`): nine kinds, each a colour. Nothing is copied from any
  other game: the block set, the tide and the cairns are this game's own.
- **Terrain** (`src/20-gen.ys`): 16 x 32 x 16 chunks. Height from 3 octaves of value noise
  sampled on a lattice every 4 blocks and interpolated; strata by depth; caves from 3D
  noise, again on a lattice, skipped for columns no cave can reach; a waystone on some
  hilltops; embers deep down. A chunk is packed into 512 numbers (4 bits a block, 16
  blocks a long), and the top and bottom of each column into one more vector, because
  small vectors cost about 4 KB each on ysc (see FRICTION.md).
- **Streaming** (`src/30-world.ys`): the chunks within the draw distance are made nearest
  first, one a tick, and chunks far behind are dropped. Edits are kept per chunk as a flat
  list and applied when a chunk is made again; a chunk's version is a hash of its edits and
  its neighbours' edge edits.
- **Meshing** (`src/40-mesh.ys`, `src/45-bake.ys`): the engine can't take a mesh from data
  (Bogay/ysengine#427), so there are two routes. Near chunks are drawn as boxes: each run
  of equal blocks along x is one `cube` command. When the game can write files under
  `assets/` (a `run` on the desktop), it also writes each chunk's visible faces as a
  vertex-coloured `.obj` file, a few at a time, and draws chunks that have a file of their
  current version as one mesh. That reaches twice as far. The game checks the route first:
  it writes a probe mesh, draws it and picks it, and only bakes if the renderer drew it (in
  the browser it doesn't, Bogay/ysengine#430).
- **Player** (`src/50-player.ys`): walking, jumping, swimming under the tide and flying,
  with box collision against the blocks; block picking is a 3D grid walk (DDA) along the
  view ray, up to 6 blocks.
- **Saves** (`src/70-play.ys`): the save slot holds the seed, where you are, your bag and
  the lit waystones; the edits go to `user://world-SEED.json`, read back with `fs`
  before the world is made again. Saving every 60 s and when you leave.
- **Sound**: dig, place, light and the sea, made by `tools/tidecairn_assets.py`.

## Running and checking

```bash
gay-engine run tidecairn          # play (bakes chunk files into tidecairn/assets/chunks)
gay-engine test tidecairn         # 38 checks
gay-engine shot tidecairn --out out/tidecairn.png --ticks 600   # headless, boxes only
gay-engine script tools/tidecairn_bigsave.ys out/big 100 4000   # a save with 400,000 edits (see FRICTION.md)
gay-engine shot tidecairn --saves out/big --out out/big.png --ticks 300
```

`assets/chunks/` and `user/` are generated and ignored by git. Delete `assets/chunks/`
before `bundle`, or the bundle carries the chunks of your last run.
