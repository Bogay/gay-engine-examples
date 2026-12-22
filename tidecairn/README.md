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
| Details (chunks, meshes, edits) | G |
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
- **Streaming** (`src/30-world.ys`): the engine's chunk package (`requires: [chunk]`) says
  which chunks to make, nearest first, one a tick, within the draw distance + 1, and which to
  drop once they are 2 past it. Edits are kept per chunk as a flat list and applied when a
  chunk is made again.
- **Meshing** (`src/40-mesh.ys`): each chunk's visible faces become one mesh with a
  `mesh-make` effect (corners, normals and a colour a corner), drawn by name at the chunk's
  corner. A chunk is meshed once its four neighbours are made, so its edge faces are right;
  an edit marks its chunk (and a neighbour, on an edge) to be meshed again under the same
  name, and a dropped chunk's mesh is freed. An update makes a chunk or meshes one, not
  both. The draw distance starts at 4 chunks, on the desktop and in the browser.
- **Player** (`src/50-player.ys`): walking, jumping, swimming under the tide and flying,
  with box collision against the blocks; block picking is a 3D grid walk (DDA) along the
  view ray, up to 6 blocks.
- **Saves** (`src/70-play.ys`): the save slot holds the seed, where you are, your bag and
  the lit waystones; the edits go to `user://world-SEED.json`, read back with `fs`
  before the world is made again. Saving every 60 s and when you leave.
- **Sound**: dig, place, light and the sea, made by `tools/tidecairn_assets.py`.

## Running and checking

```bash
gay run tidecairn          # play
gay test tidecairn         # 37 checks
gay shot tidecairn --out out/tidecairn.png --ticks 600   # headless
gay script tools/tidecairn_bigsave.ys out/big 100 4000   # a save with 400,000 edits (see FRICTION.md)
gay shot tidecairn --saves out/big --out out/big.png --ticks 300
```

`user/` is generated and ignored by git.
