# Halcyard

A quiet island to walk, made with GAY Engine: about a kilometre across, with a beach to land on
and a 119 m hill you can see all of it from. There is nobody to fight. This is the second of five
steps toward an exploration game: it has the island, a visitor who walks it, the first puzzle (a
sundial that moves the sun, and a door that waits for a shadow) and an autopilot that plays it
all and times the engine on the way. The ruin behind the door comes next.

| | |
|---|---|
| Walk | W A S D, left stick (where the camera looks) |
| Run, jump | Shift, pad B; Space, pad A |
| Use what is in reach | F, pad X |
| Camera | arrows, Q and E, right stick, or drag with the mouse |
| Pause | Esc, P, pad Start (Q on the pause screen goes back to the title) |
| Numbers | F3 |

On the title, Enter starts or goes on with the saved visit, N begins a new one, and **V watches a
walk**: an autopilot goes round the whole island and opens the ruin in under three and a half
minutes, through the same controls a player has.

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

- **The sun is a flag.** The dial's hour gives the sun's angle, and the cascaded shadows do the
  rest: a test works out that the needle's shadow really covers the door's seal at the answer.

## Adding to the island

Everything to find is in `data/`, and most additions need no code:

- **A thing** is an entry under `things:` in `data/island-halcyard.yaml`: an id that starts with
  the island's name, a `kind`, where it stands and the kind's own keys.
- **An item** is an entry in `data/items.yaml`. Whoever carries `gnomon` has the flag
  `item.gnomon`.
- **Flags are the only wiring.** A flag is a whole number with a name. The dial sets
  `halcyard.ruin-open` at its answer and the door is open while that is 1; neither knows of the
  other, so a new puzzle can open the same door.
- **A new kind** is one map of functions in `src/25-kinds.ys`: its flags, the moves a visitor can
  make at it, its text, its solid boxes and how it looks. The ones it leaves out are not needed.
- **The save** (`src/45-story-play.ys`) keeps flags by name. An old save opens in an island with
  more in it, and a flag this version doesn't know is kept for one that does.

A flag changes only through a **move**: when these flags are so, a visitor at the thing can make
it, and it sets those (`src/15-story.ys`). That makes the whole logic of the game data, so it can
be checked. `tools/halcyard_story.ys` hands the same moves to the
[avgc](https://github.com/Bogay/avgc) compiler, which looks at every order a visitor can do them
in and says whether the ending stays in reach from everywhere:

```bash
# ../avgc is a checkout after `cargo build --release -p avgc`; needs typst too.
gay script tools/halcyard_story.ys ../avgc
# halcyard, the ending can be reached from all 8 states
```

It takes for granted that a visitor can walk to every thing. The autopilot shows that they can
for the way it goes.

## Running it

It needs the engine's main branch with `cascades`, `image-repeat` and `mesh-heightfield`'s
`border` (after 0.6.0).

```bash
gay run halcyard
gay test halcyard
# The whole walk, with real physics; the state should end on the title with every place seen and
# halcyard.ruin-open at 1:
gay script tools/make_input.ys out/walk.jsonl "1" "1 v" "10"
gay shot halcyard --out out/halcyard.png --input out/walk.jsonl --ticks 13500 --state out/halcyard.json
# In the browser, from an engine checkout with scripts/build-web.sh done:
gay bundle halcyard --web --out out/web
node tools/web_check.mjs out/web --press v --ticks 3600 --settle 20
```

`tools/halcyard_art.py halcyard` makes the height map, textures, icon and sounds again. The font
is Outfit (SIL Open Font License, `assets/outfit-OFL.txt`).
