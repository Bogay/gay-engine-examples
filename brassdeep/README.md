# Brassdeep

A retro first-person shooter made with GAY Engine as a readiness test for its 3D. The
pumping works under a drowned city have gone wrong, and the clockwork that ran them has
turned on anyone who comes down. Fight through three levels with a rivet gun and a
scatter cannon, find the cogs that open the gates, and reach each level's green exit
hatch.

| | |
|---|---|
| Move | W A S D (A and D strafe), left stick |
| Turn | the mouse (click the game to lock the pointer), arrows, Q and E, right stick |
| Fire | click, space, ctrl, pad RT or A |
| Pick a gun | 1 and 2, the wheel, Tab, pad Y |
| Pause | Esc, P, pad Start (Q on the pause screen gives up) |

On the title, Enter (or a click) starts the first level, 2 and 3 start a later one, and
**V watches a run**: an autopilot plays all three levels by itself (it can't die). The
demo, the tests and the numbers in [FRICTION.md](FRICTION.md) all use it.

The levels: **Intake Works** (tickers, a gazer, the red cog), **The Boiler Hall** (the
scatter cannon, stompers, the blue cog) and **The Mainspring** (an open hall with pillars,
everything at once, both cogs).

The foes: **tickers**, clockwork beetles that run at you and bite; **stompers**, walking
boilers with hammer arms that take a lot of rivets; and **gazers**, floating lenses that
keep their distance and shoot bolts you can step out of the way of.

## How it is made

- **Levels are scene files** (`scenes/*.yaml`): the walls are a tilemap layer (one cell
  is 2 x 2 world units, 3 high) and everything else (the start, foes, items, lamps) are
  entities with `[x y z]` positions and prefabs, so the scene editor's 3D tool shows and
  moves them. `tools/brassdeep_levels.ys` wrote the first version of each level from a
  text map and checks that it is closed and solvable.
- **Walls are pixel-art geometry.** `tools/brassdeep_art.py` turns pixel art into meshes
  (written when the engine's meshes had no textures): each run of one colour in a row of
  pixels is a quad. Walls are boxes wearing a 16 x 24 pixel face, and the floor and
  ceiling are big plates of tiles. The walls and lamps of a level are a few `meshes`
  batches made once when it loads, one per kind of wall (`src/50-view.ys`); the engine
  leaves out what the camera can't see. Gates move, so they are drawn one by one.
- **Foes and items are billboards** from one atlas, `assets/things.png` (a region per
  frame), standing on the floor and turning only about the vertical (`lock: y`), all of
  them in one `billboards` command; bolts and sparks are a second, unlit one.
- **Light**: each lamp is a point light (`light3d` with a `pos`; the engine uses the 8
  nearest the camera), so lamps light the walls, floor and ceiling around them per
  pixel; the camera's `fog` fades the works into the dark, and a shot is a point light at
  the gun for a moment.
- **Hitscan** is a grid walk (DDA) to the first wall, then the nearest foe the ray passes
  within reach of before it (`src/20-world.ys`, `src/40-play.ys`). Foes see the player with
  the same ray, chase them straight when they can and along `tilemap-path-points` when
  they can't (`src/30-foes.ys`).
- **Sound**: every shot, hit, death, pickup and gate has a sound, panned and quieter with
  distance (`sound-from`), over a looping engine-room track.

## Running it

```bash
gay-engine run brassdeep        # play
gay-engine test brassdeep       # the tests in tests/
gay-engine edit brassdeep       # the scene editor (Tool menu: 3d)

# The whole autopilot run, headless (about 7,900 updates, back to the title).
gay-engine script tools/make_input.ys out/bd.jsonl "30" "1 v" "7900"
gay-engine shot brassdeep --input out/bd.jsonl --out out/bd.png --profile
```

In the editor's 3D tool the title shows the level with its ceiling and its dark, as the
game does: tick **Cut above y** in the View row (2 cuts through the walls under the
ceiling) and **Full bright** to see and edit the whole level from above. The title is
meant to show the open scene's level, without its words, from `env.edit`; the editor
doesn't pass that to the game yet ([#645](https://github.com/Bogay/ysengine/issues/645)),
so for now it shows the first level whichever scene is open.

It needs the engine from main at 8341b2c or newer (point lights and fog, batches,
billboards). `assets/` is made by `python3 tools/brassdeep_art.py brassdeep`. `scenes/`
and `prefabs/` were first made by `gay-engine script tools/brassdeep_levels.ys brassdeep`; the
scene files are the source now, so don't run it again unless you mean to start the levels
over.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
