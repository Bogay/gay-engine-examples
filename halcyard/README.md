# Halcyard

A quiet island to walk, made with GAY Engine: about a kilometre across, with a beach to land on
and a 119 m hill you can see all of it from. There is nobody to fight. A sundial
moves the sun, a door waits for a shadow, and the ruin behind it has a stone to push, water to let
in and out and a harp to tune, which raises a way over to an islet. Six tablets tell what the
place was. An autopilot plays it all and times the engine on the way.

| | |
|---|---|
| Walk | W A S D, left stick (where the camera looks) |
| Run, jump | Shift, pad B; Space, pad A |
| Use what is in reach | F, pad X |
| Camera | arrows, Q and E, right stick, or drag with the mouse |
| Pause | Esc, P, pad Start (Q on the pause screen goes back to the title) |
| Numbers | F3 |

On the title, Enter starts or goes on with the saved visit, N begins a new one, and **V watches a
walk**: an autopilot goes round the whole island, through the ruin to the ending and
over to the islet in under six minutes, through the same controls a player has. **O opens the islands other people made.**

As the desktop's wallpaper on Linux with Wayland (GAY Engine newer than 0.8.0), the island turns below
your windows without the title's words:

```bash
gay run halcyard --wallpaper --scale 0.75
```

## Islands from other people

An island can be a file. O on the title lists the ones you have; "Open a file" takes a `.gay` file,
shows a card with what the file says about itself, and "Land there" goes to it. Try it with
[`examples/lagoon/Lagoon.gay`](examples/lagoon/Lagoon.gay).

- Every island keeps a save of its own, so a visit to one never touches another. The × takes an
  island off the list, with its save; twenty fit.
- "Save its file" gives you the file again, as it came, to pass on.
- A file holds numbers and words, never code. `src/28-check.ys` reads all of it before anything uses
  it and refuses one that asks for too much, names what isn't there or sets a flag past its end.
  Such a file only gives a line that says what is wrong.
- The author's name on the card is what the file says. Nothing checks it.

### An island of your own

You make one in a copy of this folder:

1. Copy `halcyard/` and draw the land: a grey picture from above, a kilometre a side, north at the
   top. `tools/halcyard_heights.py` turns it into heights (it takes from -20 to 140 m; the sea is 0):

   ```bash
   cp -r halcyard myisland
   python3 tools/halcyard_heights.py halcyard/examples/lagoon/heights.png myisland/data/heights-halcyard.json --low -9 --high 90
   ```

2. Write your own `data/island-halcyard.yaml` and `data/items.yaml`. Give the island another `id`, as
   its flags and things start with it. [`examples/lagoon/`](examples/lagoon) is a small whole one: a
   sign, three tablets, a harp and its string, a bridge and a walk for V. "Adding to the island" below
   has the rest. An island needs no rooms (`areas: []`), no `dial` and no `walk`.
3. Run it with `gay run myisland`, and save files while it runs.
4. O on the title now has "Save this island": your name, what others may do with it, and the file.
   When something in it would be refused, the page says what.

What there is to build with is this game's own: its kinds of thing, its four plants and its
look. A file can't bring new code, pictures or sounds. The land is always 129 x 129 heights.

## How it is made

- **The island is data.** `data/island-halcyard.yaml` names its height map, where a visitor
  lands, the places with a name and the autopilot's walk. The code knows no place by name.
  `tools/halcyard_art.py` draws the height map (129 x 129 heights, 8 m apart) and the sounds.
  `src/11-work.ys` puts all of it, the rooms and the items too, into one map of plain data, the
  island's *work*, and that is the only thing the game loads. An island from a file is the same map,
  packed with the engine's
  [`creation` plugin](https://github.com/Bogay/ysengine/blob/main/docs/creation.md).
- **Landing is spread out** (`src/52-landing.ys`): the heights, the plants a portion at a time, then
  the ground's meshes, so the sea keeps moving on the way.
- **Two grounds** (`src/20-ground.ys`). Every 64 m chunk with land in it has a coarse mesh,
  straight from the map, made at the start, so the whole island is always in sight. The chunks
  up to three away from the visitor also have a fine one, a height every 2 m on a smooth curve
  through the map's, which is solid too. The chunk plugin says which to make and drop, one an
  update. `mesh-heightfield`'s `border` makes neighbours shade alike and its `skirt` hides the
  cracks between fine and coarse.
- **It is drawn like a comic** (`src/55-look.ys`, every shader is there): flat colours, shade
  hatched with a pen, and an ink line round everything. The hatching lies in the world and doubles
  as the camera comes near, so the strokes keep their distance on screen. The line is a `post` that
  finds where `depth` bends, over a group with the world in it, so the words stay clean. The kinds
  of thing draw plain meshes; `styled` gives them their shader and the ruin's lamps.
- **No texture paints the ground**: sand, grass and layered rock are worked out from the place, the
  height and the slope. The slope comes from an image (`lay`), so near and far chunks
  shade alike, and the sea reads the depth under it from the same one for its shallows and foam.
- **The grass is one `meshes` command that never changes** but for one point ahead of the camera. The
  vertex shader puts each tuft at the nearest place that repeats, reads the ground's height there
  from an image (`land`, 16 bits in two colours) and shrinks it away on sand and rock.
- **Those two images are canvases** (`src/56-maps.ys`) that shaders draw once from the 129 x 129
  heights, on the same curve the fine ground follows. So an island is numbers and words, with no
  picture to make for it.
- **Pines, cypresses, bushes and boulders** (`src/22-plants.ys`) are round lumps that melt together,
  made with the `shape` plugin at three finenesses that `lod` picks between. Where they stand is worked out at the start, in groves,
  clear of the paths and the things.
- **Shadows reach 420 m** in three cascades, so the hill's own shadow shows from the beach and
  the visitor's hat still has a sharp one.
- **The visitor** (`src/30-visitor.ys`) is a `character` capsule moved with `phys-move`. They
  wade a little way into the sea and no further.
- **The sun is a flag.** The dial's hour gives the sun's angle, and the cascaded shadows do the
  rest: a test works out that the needle's shadow really covers the door's seal at the answer.
- **The ruin is three scene files** (`scenes/ruin-hall.yaml`, `ruin-pool.yaml`,
  `ruin-chamber.yaml`) for the scene editor, which shows the open one as the ruin does
  (`src/80-editor.ys`): `slab`s are its solid stone, `lamp`s light it and each `thing` is one of
  the story's, with its keys in `props`. The island file's `areas:` says where each room stands in
  its area, and the game puts the areas side by side away from the island. A
  visitor who goes down leaves the island's fine chunks behind; they are made again, in the dark
  of the stair, on the way up.
- **A stone can be lost in a corner**, so there is a lever that puts it back. Without it the check
  below fails.

## Adding to the island

Everything to find is in `data/`, and most additions need no code:

- **A thing** is an entry under `things:` in `data/island-halcyard.yaml`: an id that starts with
  the island's name, a `kind`, where it stands and the kind's own keys.
- **More trees** are a line under `plants:`: which one, how many, and the ground it likes.
- **An item** is an entry in `data/items.yaml`. Whoever carries `gnomon` has the flag
  `item.gnomon`.
- **Flags are the only wiring.** A flag is a whole number with a name. The dial sets
  `halcyard.ruin-open` at its answer and the door is open while that is 1; neither knows of the
  other, so a new puzzle can open the same door.
- **A new kind** is one map of functions, listed in `src/25-kinds.ys`: its flags, the moves a
  visitor can make at it, its text, its solid boxes and how it looks. The ones it leaves out are
  not needed.
- **The save** (`src/45-story-play.ys`) keeps flags by name. An old save opens in an island with
  more in it, and a flag this version doesn't know is kept for one that does.

### What the islet took

The islet over the bridge was added last, with nothing in `src/` changed for it, to see that this
holds. It is a wind-blown peg, a small harp that wants it, and a door the harp opens to the sixth
tablet:

- in `data/items.yaml`, one line for the peg;
- in `data/island-halcyard.yaml`, a flag, a place with a name, five things and the autopilot's way
  round them:

```yaml
flags:
  halcyard.islet-open: {max: 1}
things:
- id: halcyard.small-harp
  kind: harp
  at: [544, 870]
  turn: 200
  behind: {halcyard.bridge: 1}
  needs: small-peg
  sets: {halcyard.islet-open: 1}
  says: "The small harp answers, a fifth above. Stone slides on stone."
- id: halcyard.islet-door
  kind: door
  at: [560, 879]
  turn: 180
  open: {halcyard.islet-open: 1}
```

The land itself is five lines in `tools/halcyard_art.py`, which draws the height map. The count of
tablets, the save and the ending's check took the new things in by themselves. A visit that was
over before the islet had anything on it opens with "Tablets 5 of 6" and can go and find the last.

### Trying it while the game runs

Save a file in `data/` while `gay run halcyard` is open and the visit goes on with the new data: a
stone you add is there at once, and solid. `island-changed` (`src/50-play.ys`) makes the physics
world again when the data's `stamp` is a new one. A new height map is drawn again too, but the
visitor stays at the height they were.

### Whether the ending stays in reach

A flag changes only through a **move**: when these flags are so, a visitor at the thing can make
it, and it sets those (`src/15-story.ys`). That makes the whole logic of the game data, so it can
be checked. `tests/ending.ys` hands the same moves to the engine's
[`explore` plugin](https://github.com/Bogay/ysengine/blob/main/docs/explore.md), which looks at
every order a visitor can do them in, 55,324 states in all, and says whether the ending stays in
reach from each of them:

```bash
gay test halcyard ending
```

It takes about 16 seconds, for two walks: the island as it is, and the island without the lever
in the hall, where it must find a visitor stuck. Of that one it gives the shortest way there, nine
moves that end with the stone pushed against the wall. It takes for granted that a visitor can
walk to every thing, except where a room or a thing says `behind:` which flags they need for
that. The autopilot shows that they can for the way it goes.

## Running it

It needs the engine's main branch, for the `shape` and `creation` plugins.

```bash
gay run halcyard
gay test halcyard
# The whole walk, with real physics; the state should end on the title with every place seen and
# halcyard.bridge and halcyard.tablet6 at 1:
gay script tools/make_input.ys out/walk.jsonl "1" "1 v" "10"
gay shot halcyard --out out/halcyard.png --input out/walk.jsonl --ticks 21000 --state out/halcyard.json
# In the browser (Chrome and its chromedriver; an engine with the browser's wasm packages): a
# minute of the walk there and on the desktop must end in the same state.
gay script tools/make_input.ys out/web-walk.jsonl "1" "1 v" "3600"
gay test halcyard --web --input out/web-walk.jsonl --settle 6
```

`tools/halcyard_art.py halcyard` makes the height map, icon and sounds again. The font
is Outfit (SIL Open Font License, `assets/outfit-OFL.txt`).
