# Millrace: friction log

What Millrace shows about GAY Engine as a place for a big factory. The engine is main at 516e508,
with nothing changed for this game. Same machine as the other examples: Linux x86_64 cloud
container, 4 cores, no GPU (lavapipe on the desktop, SwiftShader in Chromium), so the GPU times only
compare with each other.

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
   batch takes one flat list, so all of it is made again though little changed. What would
   help is for step 2 to measure.
2. **`if (zero?(x)):` calls the answer** (low). The extra parentheses around a call, right around
   an infix condition, make it a call of a boolean ("can't call a boolean (false)").
   `gay lint` says nothing.
