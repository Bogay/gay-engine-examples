# Foundry: friction log

What building Foundry showed about GAY Engine, used the way an outside developer would
(the engine from `cargo install --git https://github.com/Bogay/ysengine --rev 5611b6d
gay-engine --locked`, nothing changed in the engine). The point of this game is scale:
many cells ticking every update, a big save, and a UI the player uses all the time.
Same machine as Sprout: Linux x86_64 cloud container, 4 cores, no GPU (lavapipe).

## Numbers

| What | Measured |
|---|---|
| Game size | 630 lines of YS, 56 KB of art and sound |
| Load to first frame, headless | 0.51 s, 225 MB peak RSS (`shot --ticks 1`; the 128x96 ore map from `noise-grid` included) |
| A small factory (6 buildings, 11 belts) | 1.6 ms per update; it delivers 27 circuits in a minute (`demos/circuits.jsonl`) |
| Stress layout (2,400 belts, about 2,000 moving items) | 14.8 ms per update, 10.3 ms of it the belt step (`shot --profile`, the first 5 s after B; nothing refills the rows, so they drain into the hubs in about 40 s) |
| Stress layout before drawing only the cells on screen | 22.6 ms per update |
| Save of the stress layout | 114 KB of JSON in the `world` slot; about 190 KB on disk, where `run` writes saves indented |
| Web export (`bundle --web`, headless Chromium, WebGL2) | runs: title, play, the stress layout and the toolbar look as on desktop |
| Memory over an hour | 316 MB at start and a 613 MB spike at minute 2 while the stress layout was built, then 257 to 268 MB from minute 5 to 60 with the stress layout draining: flat |

At 60 updates a second the budget is 16.7 ms, so the YS belt step tops out at about
2,000 to 3,000 moving items on this machine. A factory game wants tens of thousands.

## What worked well

- **`grid-path`** made "drag a belt around buildings" a dozen lines: A* in a box around
  the two ends, with a passable function that says no to buildings.
- **`noise-grid`** gave a seeded ore map in two calls.
- **`sprites` batches with `regions` and `rots`** drew thousands of belts and items in
  three commands; the renderer was never the bottleneck.
- **Saves** took a big nested value without trouble, as long as map keys are strings (cells
  are saved as flat lists for that reason).
- **The ui kit** toolbar and menus needed no layout code beyond rectangles.
- **Tests**: the whole simulation is pure YS, so `gay-engine test` covers belts, miners,
  furnaces, path laying and the save round trip (16 checks).

## Friction

Severity as in Sprout's log: **high** blocks or badly slows a shippable game, **medium**
costs real time or needs a workaround in every game of this kind, **low** is polish.

1. **The belt simulation is too slow in YS for a real factory game** (high)
   ([#360](https://github.com/Bogay/ysengine/issues/360)). About 2.5 µs per item per tick
   for the move, plus sorting the cells ready to pass on. Persistent maps of thousands of
   entries rebuilt every tick are the cost; the code is already the simple version
   (one pass to advance, two sweeps to pass on). A native belt/lane plugin with a YS
   API, like the spatial plugin, is the way out.
2. **No way to load a save while running** (medium)
   ([#358](https://github.com/Bogay/ysengine/issues/358)). Saves reach the game only in
   `init`, so "Load last save" works from a copy the game keeps in its own state after
   each save.
3. **F-keys and punctuation never reach the game** (medium)
   ([#356](https://github.com/Bogay/ysengine/issues/356)). Quick save and load wanted F5
   and F9; they are K and L.
4. **YS traps** (medium) ([#357](https://github.com/Bogay/ysengine/issues/357)):
   `update-vals` doesn't exist in ysc; infix inside a `fn` literal (`fn([c] a && b)`)
   failed with "unknown symbol &&" and needed a named function; a list of strings must be
   written `vector("a" "b")` in code (`["a" "b"]` is a YAML error).
5. **Drawing only what is on screen is the game's job** (low). The first version tested
   every belt against the view; looking up only the cells on screen took 7.8 ms off an
   update. The engine culls nothing in a `sprites` batch; that's fine, but worth a line in
   docs/performance.md.
6. **`shot --saves` never writes** (low, documented). To check a save, the test reads the
   copy in the state (`--state`), which works but took a search through the docs.
7. **`"color" nil` in a ui-button's opts draws a white button** (low)
   ([#364](https://github.com/Bogay/ysengine/issues/364)). The toolbar passed
   `{"color" nil}` for "no highlight"; ui-button checks that the key is there, not that
   it has a value, so every other button was white with near-white text. The fix in the
   game is to leave the key out.
8. **A click on the canvas drops the menu's keyboard focus** (low)
   ([#366](https://github.com/Bogay/ysengine/issues/366)). The web page asks the player to
   click the game first; that click lands outside the title menu, and Enter does nothing
   until an arrow key brings the focus back.

## Scored against the readiness audit (v2)

| Audit item | Seen in Foundry |
|---|---|
| 3 Memory limit | not hit with `memory-limit: 2048`; 234 MB peak with the stress layout headless, 613 MB in a window while the soak built it |
| 4 Saves in the user's data folder | not re-checked for a bundle (Sprout's bundle wrote to the data folder); `gay-engine run foundry` writes `foundry/saves/` next to the source, so a repo wants `saves/` in .gitignore |
| 10 Soaks | done: one hour in a window with the stress layout, memory flat after the spike (257 to 268 MB), no errors |
| Known limits: a few thousand entities | confirmed: about 2,000 to 3,000 moving items in YS fill an update (friction 1) |
