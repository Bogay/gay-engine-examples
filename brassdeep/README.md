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
  moves them. `tools/brassdeep_levels.py` wrote the first version of each level from a
  text map and checks that it is closed and solvable.
- **Art is geometry.** The engine's meshes draw vertex colours but no textures yet, so
  `tools/brassdeep_art.py` turns pixel art into meshes: each run of one colour in a row of
  pixels is a quad. Walls are boxes wearing a 16 x 24 pixel face, foes and items are flat
  pixel cards that the game turns to face the camera, and the floor and ceiling are big
  plates of tiles.
- **Light is worked out in YS.** The engine has one sun and no point lights, so each
  lamp lights the cells around it (`src/10-level.ys`), every mesh is tinted by the light
  where it stands and dimmed with distance (`src/50-view.ys`), a shot brightens
  everything for a moment, and an additive disc under each lamp fakes its pool of light.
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
```

`assets/` is made by `python3 tools/brassdeep_art.py brassdeep`. `scenes/` and `prefabs/`
were first made by `python3 tools/brassdeep_levels.py brassdeep`; the scene files are the
source now, so don't run it again unless you mean to start the levels over.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
