# Halcyard

A quiet island to walk, made with GAY Engine: about a kilometre across, with a beach to land on
and a 119 m hill you can see all of it from. There is nobody to fight. This is the first of five
steps toward an exploration game with a ruin and puzzles; so far it has the island itself, a
visitor who walks it, and an autopilot that times the engine on the way.

| | |
|---|---|
| Walk | W A S D, left stick (where the camera looks) |
| Run, jump | Shift, pad B; Space, pad A |
| Camera | arrows, Q and E, right stick, or drag with the mouse |
| Pause | Esc, P, pad Start (Q on the pause screen goes back to the title) |
| Numbers | F3 |

On the title, Enter starts and **V watches a walk**: an autopilot goes round the whole island in
just under three minutes through the same controls a player has.

## How it is made

- **The island is data.** `data/island-halcyard.yaml` names its height map, where a visitor
  lands, the places with a name and the autopilot's walk. The code knows no place by name.
  `tools/halcyard_art.py` draws the height map (129 x 129 heights, 8 m apart), the ground
  textures and the sounds.
- **Two grounds** (`src/20-ground.ys`). Every 64 m chunk with land in it has a coarse mesh,
  straight from the map, made at the start, so the whole island is always in sight. The chunks
  up to three away from the visitor also have a fine one, a height every 2 m on a smooth curve
  through the map's, which is solid too. The chunk package says which to make and drop, one an
  update. `mesh-heightfield`'s `border` makes neighbours shade alike and its `skirt` hides the
  cracks between fine and coarse.
- **One shader paints the ground** (`src/60-view.ys`): sand by the sea, grass, and rock where it
  is steep, from three tiling images, with a second, larger reading of the grass so the tiling
  doesn't show.
- **Shadows reach 420 m** in three cascades, so the hill's own shadow shows from the beach and
  the visitor's hat still has a sharp one.
- **The visitor** (`src/30-visitor.ys`) is a `character` capsule moved with `phys-move`. They
  wade a little way into the sea and no further.

## Running it

It needs the engine's main branch with `cascades`, `image-repeat` and `mesh-heightfield`'s
`border` (after 0.6.0).

```bash
gay run halcyard
gay test halcyard
# The whole walk, with real physics; the state should end on the title with every place seen:
gay script tools/make_input.ys out/walk.jsonl "1" "1 v" "10"
gay shot halcyard --out out/halcyard.png --input out/walk.jsonl --ticks 10250 --state out/halcyard.json
# In the browser, from an engine checkout with scripts/build-web.sh done:
gay bundle halcyard --web --out out/web
node tools/web_check.mjs out/web --press v --ticks 3600 --settle 20
```

`tools/halcyard_art.py halcyard` makes the height map, textures, icon and sounds again. The font
is Outfit (SIL Open Font License, `assets/outfit-OFL.txt`).
