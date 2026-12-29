# Skerrywind

A short third-person 3D platformer made with GAY Engine as a readiness test for its 3D
physics and rendering. A storm has blown the kite-maker's five kites out over the sea
stacks. Hop from stack to stack, ride the old ferry planks and the lifts, gather the kites
and climb to the lighthouse gallery to light the beacon. A run takes about a minute.

| | |
|---|---|
| Run | W A S D, left stick (where the camera looks) |
| Jump | Space, pad A; hold it for a higher jump |
| Camera | arrows, Q and E, right stick, or drag with the mouse |
| Pause | Esc, P, pad Start (Q on the pause screen gives up) |

On the title, Enter starts a run and **V watches one**: an autopilot runs the whole course
through the same controls a player has (it can fall in). The demo, the checks and the
numbers in [FRICTION.md](FRICTION.md) use it.

Falling in the sea takes you back to the last cairn you touched (the flag turns gold).

## How it is made

- **The island is made at run time.** `src/10-level.ys` works out a grid of heights (a
  dome, a hill and some noise) and sends it to the engine twice: as a `mesh-make` effect
  with vertex colours (sand, grass) and uvs for the ground texture, and as a fixed
  `mesh` body for physics. The sea is a `mesh-make` grid too. Both drawn grids have
  shared corners and uvs past 1, drawn with `repeat: true` so the ground and water
  textures tile; the water scrolls with `offset`.
- **The sky follows the sun**, with the engine's `atmosphere` plugin. `sun` in `src/50-view.ys` says
  where it stands: it goes down as a run's clock goes on, stays in the dusk for who takes longer, and
  once the beacon is lit night falls round it. The sky, the light and the haze come from that.
- **Everything else is built-in shapes with textures**: stacks are cylinders wearing
  `rock`, floating rocks and planks are cubes (`rock`, `planks`), the lighthouse a cylinder
  in `stripes`.
- **The hero** is a rigged model, `assets/hero.glb` (14,038 triangles, 17 bones), drawn with
  the `toon` plugin: `src/25-look.ys` gives each of its five materials a look. The
  `anim-graph` plugin picks and crossfades its clips from `animations/hero.yaml` (Idle,
  Walk and Run by speed, Jump, Fall, Land, Cheer), and morph targets make the face: it
  blinks, smiles at a new kite and is startled by a long fall.
- **The hero moves** as a `character` capsule with
  `phys-move` every update (`src/20-hero.ys`): gravity, a buffered jump with coyote
  time, a short hop when the button is let go, and acceleration on the ground and in
  the air are worked out in YS.
  `ride: true` carries it on the planks, which are `kinematic` bodies steered by velocity
  along an eased back-and-forth path.
- **The camera** circles a focus point that eases after the hero. A `phys-ray` from the
  focus to where the camera wants to be pulls it in when a stack or the tower is in the
  way, and another ray straight down puts the hero's round shadow on whatever is under it.
- **Billboards**: kites (the ones you have found fly behind you), cairn flags, grass
  tufts, clouds, gulls and the beacon's glow.
- **Sound**: jumps, landings, kites, cairns, splashes and the win, over a wind loop.

## Running it

```bash
gay run skerrywind        # play
gay test skerrywind       # the tests in tests/ (no physics: see FRICTION.md)

# The whole course with real physics, headless: the autopilot finishes with no falls.
gay script tools/make_input.ys out/sk.jsonl "30" "1 v" "3300"
gay shot skerrywind --input out/sk.jsonl --out out/sk.png --state out/sk.json
```

`out/sk.json` then has `"scene": "won"`, five `true`s in `"got"` and `"falls": 0`.

`assets/` is made by `python3 tools/skerrywind_art.py skerrywind`, but for the hero, which
a Blender 4.0 script models, rigs and animates in a few seconds, after a three-view sheet
from an image generator:

```bash
blender -b --factory-startup --python tools/skerrywind_hero.py -- skerrywind/assets/hero.glb
```

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
