# Thistlebout: friction log

What building a local multiplayer brawler with 2D IK rigs showed about GAY Engine, used the way
an outside developer would (the engine built from ysengine main at 5d95b21, nothing changed in
the engine for the game). Same machine as the other examples: Linux x86_64 cloud container, 4
cores, no GPU (lavapipe on the desktop, SwiftShader in Chromium), no sound card and no
gamepads.

The questions the game answers: do the prelude's IK rigs carry fighters whose blows land where
their limbs reach, and can two to four people play on one machine with keyboards and pads?
**Yes to the rigs, and yes to the players with one gap.** `ik-two-bone` poses every limb of four
fighters in well under a millisecond, and hitboxes taken from the IK's own end points feel
right. The gap is input: actions can't be split by player, so each pad is read by hand (1
below, ysengine #757).

## Numbers

| What | Measured |
|---|---|
| Game size | 816 lines of YS in `main.ys` and `src/` (624 without comments and blank lines), 93 in tests; no images or sound files |
| Four computers fighting (1,500 updates) | 0.6 ms per update headless (release), view included: 16 IK limbs posed for the hits and again for the drawing each tick |
| A whole fight of four computers | about 55 s of game time to the last life (11 knock-offs), 8 s headless |
| Browser, headless Chromium (offscreen, `tools/web_check.mjs --press p --ticks 1500`) | ready 1.6 s on WebGL2, 1.3 s on WebGPU; 1.3 ms per update on WebGL2, 2.1 ms on WebGPU; the two renderers draw the same pixels |
| Web export (`bundle --web`) | 19 MB, 26 files |
| `gay-engine movie` | 10 s of four computers with sound in 16 s, 1280x720 at 60 fps |
| Tests | 23 checks in `tests/thistlebout.ys`: joining with each half of the keyboard, a pad (faked in `input.pads`) and the computer, the feet on the ground, a jab's hand a whole arm out, a jab and a kick landing, knockback growing with hurt, guarding, dropping through a ledge, falling off and coming back, a pad's stick and buttons, four computers fighting to one winner |

## What worked well

- **`ik-two-bone` is the whole animation system.** No keyframes: the game decides where the
  feet and hands should be (planted, stepping, tucked, guarding, striking) and the IK bends
  knees and elbows to get there. The `bend` argument keeps knees forward and elbows down for
  both facings (`bend` is `-face` for legs and `face` for arms). It returns `end`, where the
  tip really landed, which is exactly what a hitbox needs: a jab reaches one arm's length and
  no farther, whatever the target point said.
- **Deterministic everything.** The computer's whims come from a hash of the fight's clock
  (no `roll` effect), so a test can play four computers to the end and get the same winner
  every time, and `movie` and the gallery's screenshot show the same fight.
- **The prelude's camera.** `camera-follow` plus a zoom eased toward the spread of the
  fighters frames a four-way fight with a few lines.
- **Polylines with a colour per point** make the sky gradient: one 1280-pixel-wide polyline
  down the screen. Round joints and caps make the limbs.

## Friction

1. **Actions can't be split by player** (ysengine #757). An action bound to `pad-a` is on
   when *any* pad presses it, and `input-stick` reads the first pad pushed. Local
   multiplayer needs one set of actions per pad, and per half of the keyboard. The game names
   the keyboard halves as separate actions in `input.yaml` (`k1-left`, `k2-left`, ...) and
   reads each pad's `buttons`, `pressed` and axes from `input.pads` by hand (`pad-control`),
   with its own dead zone, so pads lose rebinding, `strength` and touch buttons. A
   per-player view of the bindings (`input-actions-for(in binds {"pad" 2})`) would make this a
   line.

2. **No gamepads to test with.** The container has none, so the pad path is tested by
   faking `input.pads` in `test-step` input (which works well: the input is plain data), and
   the browser check can't press a pad at all. A `shot --input` recording can carry pads,
   but `tools/make_input.py` has no way to write them; noted, not filed.

3. **YS mistakes, all caught by lint or the parser.** `\(when(test) value)` with the test in
   its own parentheses reads as two forms (lint `fn-literal-many-forms` caught it); an
   infix `&&` after a parenthesised group in call arguments (lint `infix-run-in-args`);
   `move(...).0` after a call isn't valid; and a missing closing parenthesis in a long
   one-line `mapv` is reported as "Unexpected end of input" at the start of the line, not
   where it is missing. The parser's message is the only one that cost time.

4. **Movement is the game's own, by choice.** The physics plugin (Rapier) has one-way
   platforms and character movement, but a platform fighter wants knockback, hitstun and
   landing exactly under its control, and four fighters on four flat ledges need no more
   than landing on a line from above. That is about 60 lines (`move` in `src/30-fight.ys`).
   Not a gap.

## Workarounds in the game

- `src/10-controls.ys` `pad-control`: each pad read by hand (1).
- `src/30-fight.ys` `separate`: fighters push apart, since a blow reaches past a body and two
  fighters standing inside each other can't hit at all.
