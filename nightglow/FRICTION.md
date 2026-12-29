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

- **The spatial plugin** did its job: one `spatial/grid` an update and a `spatial/near` per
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

## The survivor-like rework: RPG mechanics

Nightglow was then grown into a survivor-like, to see how the engine takes the usual RPG
parts, on 0.2.0 (`--rev 083fe44`). What was added, and what each part showed:

| Mechanic | How it is built | What it showed |
|---|---|---|
| Stats and modifiers (`src/15-stats.ys`) | 14 stats (nothing grants regen yet); a modifier is `{stat flat pct}`; a stat is (base + flats) x (1 + pcts); modifiers come from the light, the passives (per level), the Lantern-keeper's ranks and timed buffs; worked out once an update into `s.stats` | plain maps were enough; 0.03 ms an update; no engine help needed. A candidate for an optional `stats` plugin |
| Weapons as data (`src/35-arsenal.ys`) | 5 weapons in YAML tables, a row of numbers per level, each of a kind (volley, orbit, ring, lance, chain) with one function per kind | YAML data in `=::` blocks read well; the per-kind code costs under 0.1 ms an update even with all five, next to 3+ ms for moving and drawing 1,500 gloom |
| Level-up choices | offers from what can grow or fit a free slot (4 weapons, 4 passives), shuffled, 3 shown (4 with luck), heal and glimmers when nothing is left; rerolls and skip | `roll-shuffle` and `roll-chance?` were all it took; the card wanted icons and a second line per item, which `ui-menu` can't do (friction 7) |
| Evolutions and chests | a weapon at its top level plus its passive becomes the evolved weapon from the next chest; wardens (an elite each minute) drop chests | pure data and scene pushes; 6 test checks. The autopilot, which flees crowds before it fetches chests, opened only 1 chest in a full night |
| Crits and drops | per foe per update, from a stateless hash of the foe and the time | the prelude's rolls thread the state, which doesn't fit hundreds of rolls inside a damage `reduce` (friction 6) |
| Crit numbers, beams, buffs | crit numbers float up, capped at 30 `text` commands; lance and spark beams as `line` commands; lantern oil a timed +50% might | cheap; nothing to report |
| Enemy scaling | hp grows 1% every 6 s; an elite warden a minute | tuning the curve took three full-night runs of the autopilot (about 2 minutes each headless) |
| Meta-progression (`src/75-meta.ys`) | glimmers banked at the end of a night into a `meta` save slot; 8 ranks bought with rising prices, refundable; 3 lights (Cinder bought, Spark earned by reaching dawn) | `load-save` with defaults merged old and new saves without migration code |
| Stat sheet | the pause screen lists every stat and what the wisp carries | |

Numbers after the rework:

| What | Measured |
|---|---|
| Game size | 1,241 lines of YS (was 625), 524 KB of art and sound |
| Load to first frame, headless | 0.48 s, 217 MB peak RSS |
| A whole night with the autopilot | reaches dawn at level 40 with all four weapon slots at their top, one evolution (Starfall) and 4,493 kills; 6.4 ms per update on average over 18,000 updates headless |
| Stress test (2,000 gloom, all five weapons) | 14.5 ms per update headless (13.6 before the rework); the weapons are not in the top of the profile |
| Watching in a window (Xvfb, F1) | 288 FPS, 1.8 ms per update in the first minute |
| Web export (`bundle --web` from an engine checkout at 083fe44) | 15 MB; ready 0.9 s after load in headless Chromium (WebGL2); the autopilot levels up and takes passives as on desktop |
| Tests | 47 checks (was 20): stats, buffs, choices, slots, evolutions, chests, each weapon kind, the shop, refunds, unlocks and banking |

Friction from the rework, continuing the list above:

6. **No stateless roll for per-hit chances** (medium)
   ([#392](https://github.com/Bogay/ysengine/issues/392)). Crits and drops use a home-made
   hash of the foe index and the time.
7. **`ui-menu` items are text only** (low) ([#393](https://github.com/Bogay/ysengine/issues/393)).
   The level-up card, the shop and the light picker draw their icons beside the menu by
   hand, and the shop can't grey out what the player can't afford.
8. **The game's `update` hides `clojure.core/update`** (medium)
   ([#383](https://github.com/Bogay/ysengine/issues/383#issuecomment-7354986437)).
   `update(foe "hp" f)` failed with "wrong number of args (3) passed to update": every game
   defines `update(s in)`, so no game can call the core one by that name.
9. **The `": "` trap again** (low) ([#357](https://github.com/Bogay/ysengine/issues/357)):
   a test named "nothing left: heal and glimmers" was a YAML error.
10. **Found too late: `fmt-time` and the steering helpers** (low). The game had its own
    m:ss clocks (now `fmt-time`) and a hand-made "push away from what's near" for the
    autopilot (still there), written before finding `fmt-time` and
    `steer-flee`/`steer-separate` in the prelude docs: the prelude is big enough that a
    searchable index of its names would pay off.

## SDF light (added 2026-12-05, engine c6fb48e)

The night's veil, the pulse ring and the lance moved to the `sdf` plugin (Bogay/ysengine
#591, #592) in about 60 lines (`src/45-light.ys`). What it was like:

- **Good:** shapes are plain data built by functions, so the lance's hit test reads the
  very capsule the shader draws. Melting the embers' lights into the wisp's with
  `smooth-union` was one op. The update costs the same in the stress test (4.6 to 5.5 ms
  against 4.5 to 4.6 on main, noise from run to run); the veil runs only in the view.
- **One shader per structure:** the veil with 0 to 4 embers is five shapes, so five
  `sdf/define`s, picked by the count. Fine at five; a variable number of lights would
  want an array param.
- **`+[` vs `[`:** a shape at the start of a line needs `+[`; inside a call `+[` is the
  `+` function and `sdf/define` fails with "not an sdf shape - #function[+]". The docs say
  this, but the error doesn't point at the cause.
- **The glow's tail shows** (Bogay/ysengine#637): `glow` fades as `0.6 exp(-d / glow)`, and the
  command's rect stops at 4 x glow past the shape. Blending is in linear light, so the
  0.011 left there is a visible box edge (a lit rectangle round the lance at `glow` 10 on
  this dark ground). Small glows (2.5) and a bigger `pad` hide it.
  *Fixed in ysengine #680 (0.4): the glow now fades to 0 at the rect's edge. The pulse ring
  glows at 6 and the lance at 10, with no `pad`; boosted 6x, a ring frame of `gay-engine
  movie` shows no edge.*

## Scored against the readiness audit (v2)

| Audit item | Seen in Nightglow |
|---|---|
| 3 Memory limit | not hit; about 220 MB peak headless, 347 MB in a window over the soak hour |
| 10 Soaks | done: one hour in a window, autopilot restarting each night, memory flat (331 to 347 MB), no errors |
| Known limits: a few thousand entities | confirmed headless (about 2,000 at 60 Hz); far fewer in a software-rendered window (2) |
