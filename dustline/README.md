# Dustline

A small arcade racer made with GAY Engine as a readiness test for 3D tracks made at run
time, a chase camera, speed and many static props. Three laps of a raised causeway over
the salt flats against three rivals (Bluebolt, Verdigris and Marigold), with boost pads, a
long hill and a crest before the last bend. A race takes a little over a minute.

| | |
|---|---|
| Accelerate | Up, W, pad RT or the A button |
| Brake, reverse | Down, S, pad LT or the B button |
| Steer | Left and Right, A and D, the left stick |
| Pause | Esc, P, pad Start (Q on the pause screen gives up) |
| Props | B swaps between one baked mesh and one command each (see FRICTION.md) |

On the title, Enter starts a race and **V watches one**: the player's car is driven by the
same driver as the rivals. The demo, the checks and the numbers in
[FRICTION.md](FRICTION.md) use it.

## How it is made

- **The track is built from a loop of 12 points** (`src/10-track.ys`):
  `curve-catmull-points` and `curve-bake` give a smooth centre line, cut into samples 3 m
  apart, each with its height (a hill and a crest), heading and right-hand direction.
  The road, the sand shoulders, the red and white barriers and the banks under the raised
  road are strips of quads along the samples, sent once with `mesh-make`. The desert
  floor is one big quad whose sand texture tiles (`repeat: true`), and the camera's `fog`
  fades the far desert into a sandy haze.
- **Each car is one 3D `group`**: its boxes and wheels are written once in the car's own
  space, and the group's `pos` and `rot` place it, pitched on the hill and rolled in turns.
- **Cars need no physics engine** (`src/30-car.ys`): speed along the heading, steering
  that weakens with speed, shoulders that cap the speed, barriers that push the car back
  and slow it, boost pads, and cars that bump apart as circles. `locate` finds where a car
  is on the track (the nearest sample near its last one), which gives its height, how far
  it is round the lap and how far off the centre line. Laps count when a car crosses the
  line having been halfway round.
- **The rivals drive with `ai-controls`**, the same control map the keyboard makes:
  steer at a point down the road in a drifting lane, and ease off before bends.
- **The chase camera** (`src/40-race.ys`) sits behind and above the car, its heading
  easing after the car's so it swings round in turns, further back and with a wider field
  of view the faster you go.
- **Props** (`src/20-props.ys`): about 1,100 cacti, bushes and flags as billboards, one
  `billboards` batch per kind made once at load (the engine skips what is off screen),
  rocks and tyre stacks either baked into one `mesh-make` or drawn as one `mesh` command each (B), mesas far out, the start
  arch and the grandstand. They are placed by a fixed pattern, the same every run.
- **Sound**: the engine is a looping voice whose pitch follows the speed; beeps for the
  countdown, boosts, bumps, laps and the finish.

## Running it

```bash
gay-engine run dustline        # race
gay-engine test dustline       # the tests in tests/

# A whole race, headless: the autopilot finishes first in about 1:10.
gay-engine script tools/make_input.ys out/dl.jsonl "30" "1 v" "5500"
gay-engine shot dustline --input out/dl.jsonl --out out/dl.png --state out/dl.json
```

`assets/` is made by `python3 tools/dustline_art.py dustline`.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
