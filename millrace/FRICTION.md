# Millrace: friction log

What Millrace shows about GAY Engine as a place for a big factory. Step 1 ran on the engine's main
at 516e508; step 2 adds the `riders` draw command (ysengine #1204). Same machine as the other
examples: Linux x86_64 cloud container, 4 cores, no GPU (lavapipe on the desktop, SwiftShader in
Chromium), so the GPU times only compare with each other.

## Step 2: 225 blocks, and items the engine places

Step 1 ended with each item's place worked out in YS every update. `riders` moves that to the
renderer: the game says once when an item set off and where it has to stop, and says it again only
for belts something got on or off. The factory is now 225 blocks: 3,165 machines, 3,375 belts and
37,000 items after 3,000 updates, all of them in view.

| What | Before | Now |
|---|---|---|
| An update, 36 blocks | 5.2 to 5.9 ms | 0.6 to 0.7 ms |
| An update, 225 blocks | 26 to 28 ms | 4.6 ms, 2.9 of them the factory itself |
| Reading a frame's drawing into vertices, 225 blocks | 16.6 ms | 12.6 ms, belts and machines without edges from far away |
| An update in the browser, 225 blocks | not measured | 7.8 ms on WebGL2, 9.1 ms on WebGPU |
| Memory, 225 blocks | state 21 MB | state 22 MB, YS heap 80 MB |

An update and its drawing take about 17 ms on this 2.1 GHz cloud core, so 60 frames a second needs a
core a little faster than that, and a real GPU. Neither has been tried yet: P saves the numbers
from a real computer.

### What worked well

- **`f.changed`** in the package, the belts something got on or off in this tick, was all the game
  needed to keep the rest of the drawing as it was.
- **One command for many belts.** The first try had one `riders` command a belt, and reading 3,375
  commands took 25 ms a frame. One command a block has the same items and hardly costs more
  than they do.
- **Building over many updates** also keeps the blocks out of step. Put down all at once, they
  all worked in the same few updates, and one update in twenty took 23 ms.

### Friction

1. **The profiler's own memory sample looks like a slow update** (low). With `--profile`, every
   60th update of this factory takes about 15 ms more, and the report calls it a spike. It is
   the profiler measuring 22 MB of state, not the game.
2. **Lines thinner than a pixel still cost as much as wide ones** (low). The game has to leave them
   out from far away itself (`FAR` in `src/20-view.ys`).

## Step 1: the package, and a factory of 36 blocks

| What | Measured |
|---|---|
| Size | 320 lines of YS in the package, 230 in the game, 130 of tests |
| The factory finished (36 blocks) | 510 machines, 540 belts, 5,980 items on them |
| An update without the drawing | 0.4 ms; 16 machines take a turn in it |
| An update with every item in view | 5.8 ms, about 1 µs an item to work out where it is |
| Browser (headless Chromium, `tools/web_check.mjs`, 2,000 updates) | ready in 0.8 s on WebGL2 and 0.6 s on WebGPU; 6.3 and 5.7 ms an update. The belts' edges, thinner than a pixel from this far, come out a little fainter than on the desktop |
| Memory | state 2.9 MB, YS heap 28 MB |
| Tried ahead of step 2: 225 blocks (3,165 machines, 3,375 belts, 38,000 items) | 2.9 ms an update without the drawing, about 40 with it (profiler on) |

Running the factory is cheap: a belt has no work of its own, so thousands of belts leave most of
an update free in plain YS. Foundry, which moves every item, spent 10.3 ms on 2,400 belt cells. The
cost has moved to the drawing: each item's place is worked out in YS every update, though
nearly all of them only slide along a straight line at one speed.

### What worked well

- **Plain values all the way.** A factory replays and rolls back with no code for it, and the
  tests compare whole factories with `==`.
- **`sprites` with `regions`** draws every item of seven kinds in one command.
- **`shot --profile`** showed at the first try where the time goes.

### Friction

1. **Items that only slide still cost a number each every update** (high for this kind of game). A
   batch takes one flat list, so all of it is made again though little changed. `riders`
   is the answer (step 2).
2. **`if (zero?(x)):` calls the answer** (low). The extra parentheses around a call, right around
   an infix condition, make it a call of a boolean ("can't call a boolean (false)").
   `gay lint` says nothing.
