# Nightglow: friction log

What building Nightglow showed about GAY Engine, used the way an outside developer would
(the engine from `cargo install --git https://github.com/Bogay/ysengine --rev 5611b6d
gay-engine --locked`, nothing changed in the engine). The point of this game is many
moving things at once: hundreds to a few thousand enemies, bullets and pickups, found
with the spatial plugin and drawn in batches, with particles on every kill.
Same machine as Sprout and Foundry: Linux x86_64 cloud container, 4 cores, no GPU
(lavapipe).

## Numbers

| What | Measured |
|---|---|
| Game size | 625 lines of YS, 444 KB of art and sound (the music loop is most of it) |
| Load to first frame, headless | 0.42 s, about 220 MB peak RSS |
| Early night (under 100 gloom) | 0.6 ms per update (`shot --profile`) |
| A whole night with the autopilot (up to 1,789 gloom, 2,827 kills) | 8.1 ms per update on average over 18,000 updates, headless |
| Stress test, about 1,600 gloom, 36 motes, 130 shards | 13.6 ms per update headless; 13.4 ms of it YS |
| Where those 13.4 ms go | moving the gloom 4.1 ms (2.6 µs each), building their `sprites` batch 3.7 ms (2.3 µs each), the rest spread thin (motes, shards, effects, the grid) |
| Stress test in a window (Xvfb, lavapipe) | about a quarter of real time; F1 showed tick 83 ms, YS 19 ms, GPU 3 ms ([#371](https://github.com/Bogay/ysengine/issues/371)) |
| Memory over an hour | 200 MB on the title, 331 to 347 MB from minute 1 to 60 with the autopilot playing night after night: flat |

So headless, YS keeps up with about 2,000 enemies at 60 updates a second, close to the
"a few thousand entities" in the engine's known limits, and the cost is the per-entity
work in YS (about 5 µs to move and draw each), not the spatial queries. In a window on a
software renderer it falls far short of that, and the time is outside YS and the GPU.

## What worked well

- **The spatial plugin** did its job: one `spatial-grid` an update and a `grid-near` per
  mote, ember, pulse and the wisp never showed up near the top of the profile.
- **`sprites` batches with `regions`** drew 1,600 animated enemies of three kinds in one
  command.
- **VFX files**: `vfx/pop.yaml` with a colour param and `vfx/pulse.yaml` (a ring and a
  swelling glow) took a few lines each; `vfx-play`, `vfx-step` and `vfx-view` wired in
  without surprises.
- **juice** shake and flash, the **rng** helpers (`roll-weighted` for kinds,
  `roll-shuffle` for upgrade choices) and a **repeating sprite** for the endless ground
  all worked as documented.
- **Tests**: spawning, movement, damage, shards, upgrades and the best-night save are pure
  YS, checked by `gay-engine test` (20 checks).

## Friction

Severity as in Sprout's log.

1. **Per-entity YS cost sets the ceiling** (medium). About 2.6 µs to move an enemy and
   2.3 µs to put it in a `sprites` batch. Nothing in the game is clever, and there is no
   obvious cheaper way to write either in YS. Bullet heavens want 3,000 to 5,000 enemies;
   a native "move toward" batch helper (or the spatial plugin also moving its entities)
   would be the next step, in the spirit of #360 for belts.
2. **The window is far slower than headless at this scale** (high if it holds on real
   GPUs) ([#371](https://github.com/Bogay/ysengine/issues/371)). On lavapipe the stress test
   ran at a quarter speed in a window while headless it needs 13.6 ms per update. I could
   not tell from outside whether it's the software renderer, the view conversion or the
   time-travel history.
3. **A panic when the window closed** (medium, bug)
   ([#369](https://github.com/Bogay/ysengine/issues/369)): `Surface::configure` failed
   during close under Xvfb, the `--profile` summary was lost, and `crash.log` landed in the
   game's folder, where it is easy to commit.
4. **YS traps, again** (medium) ([#357](https://github.com/Bogay/ysengine/issues/357)):
   - `min((240 * dt) / d 1)` failed at run time with "expected a number, got function",
     the same misparse as in Sprout but loud this time;
   - `when((a > 0) && (b <= 0) x)` failed with "unknown symbol: &&" (the condition needs
     its own parens);
   - a `cond` key written `(seq(near)):` calls the result of `seq` and fails with
     "can't call nil"; `seq(near):` works;
   - a string with `": "` (`"Best: "`) and a block call whose value starts with a quote
     (`hash-map: "gloom" 6 ...`) are YAML errors.
   `tools/ys_infix_check.py` (in this repo) flags infix mixed with other call arguments; it
   found no more cases in all three games; something like it in `gay-engine check` or the LSP would catch these.
5. **No warning for a huge view** (low). A HUD that drew one heart per hit point drew
   99,999 sprites when the stress test gave the wisp 99,999 hit points, and the game
   crawled with no hint why. A warning past some number of draw commands (or the count in
   `--profile`) would have pointed at it at once.

## Scored against the readiness audit (v2)

| Audit item | Seen in Nightglow |
|---|---|
| 3 Memory limit | not hit; about 220 MB peak headless, 347 MB in a window over the soak hour |
| 10 Soaks | done: one hour in a window, autopilot restarting each night, memory flat (331 to 347 MB), no errors |
| Known limits: a few thousand entities | confirmed headless (about 2,000 at 60 Hz); far fewer in a software-rendered window (2) |
