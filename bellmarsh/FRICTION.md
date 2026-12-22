# Bellmarsh: friction log

Bellmarsh was made to use the scene editor for real: a multi-scene adventure whose entities,
tile maps, tileset, clips, prefabs and controls were only touched through `gay edit`, in its
window (under Xvfb, with a mouse and keys) or with its `--cmd` commands. Engine main
`26bcc66` (0.6.0, with the dock, 2D handles, the Add dialog, looks in the inspector, scene lint
and Play-mode Keep). Linux x86_64 cloud container, 4 cores, no GPU (lavapipe).

What to fix first: **1, 2 and 3** stopped the work, and **4, 5 and 6** are bugs.

## Numbers

| What | Measured |
|---|---|
| Entities | 93 in 4 scenes (quay 35, marsh 22, chapel 18, undercroft 18), from 13 prefabs |
| Edited by hand in YAML | the two layer stubs of each scene (1); the prefab files deleted once, to save them again right (2) |
| Code | about 370 lines of YS, 106 of Yarn, 80 of tests |
| Per update, desktop headless, the 4,059 updates of a whole playthrough | 1.4 ms of YS, view included |
| Starting the editor for a batch of commands | 2.6 s; then about 60 ms a command (200 `set`s in one run: 14.9 s) |

## Step by step

1. **New game.** `create-game` made a folder that runs. Its one starter is a side-view game
   with physics; a top-down adventure throws all of it away.
2. **Cutting the sheets.** Naming regions by rect worked. One `slice` with `regions` and
   `pivot` dropped the pivot without a word (11).
3. **Tileset, clips, controls.** `tileset-set` with a whole tileset, `frame-clip`, `anim-key`
   and `bind` all did what their docs say the first time.
4. **Tile maps.** Stuck at once: no layer to paint on (1). With layers in place, `paint` with
   rects and cells drew all four maps in one run, and the shores and paths came out right.
5. **Prefabs.** The hero carries a lantern. Saving the pair as a prefab lost the lantern (2).
   Candles are a sprite and a light, and every one placed got a blue box for a look (4).
6. **Wiring.** Scripts, `props` and `listens` were the best part: a gate that hears two levers
   is one line of data, and Check scripts found every wrong prop.
7. **Playing.** In the window: Play, walk, watch the hero's row turn yellow, Keep, Stop, Save. Keep
   did what it says; a later save was refused for no reason (6).
   From `--cmd` there is no way to walk (8), so a test plays the game instead.
8. **What the editor didn't show.** The test found a lamp and a willow standing in the way of
   the boards (9). Neither can be seen while editing.

## What stopped the work

1. **A tile map can't be started from the editor.** The Tiles tool's **New layer** takes the
   first PNG in `assets/` as its sheet (here `fog.png`), and nothing in the panel changes a
   layer's sheet, cell size, tileset, name, `z` or `hidden`, or deletes or reorders layers.
   `--cmd` has no layer command at all: `scene-set` on `layers` answers that layers "have their
   own commands (add, set, paint...)", and none of those makes one. Image layers have no
   editor either. Worked around by writing two one-cell layers into each scene file by hand.
   *Wanted: a layer's settings in the Tiles panel (sheet, tileset, name, z, hidden, delete, up
   and down) and `layer-add`, `layer-set`, `layer-delete` commands.*
2. **Prefabs with parts can't be made or changed.** **Save as prefab** on an entity with
   children takes the entity alone; the child stays behind in the scene. The entity list says a
   prefab's children "are edited in the prefab", but the prefab panel has only rotation, scale,
   colour and tags. A prefab can't be saved over, renamed or deleted, so a first try stays.
   Worked around from `--cmd`: `add` an entity that has a `children:` map, then `prefab-from`
   it. The first tries were deleted by hand, as files, and saved again.
   *Wanted: Save as prefab takes the children along, saving over an existing one asks, and a
   way to open a prefab as if it were a scene.*
3. **An entity with more than one look can't be edited in the inspector.** It says "2 looks
   (edit them in the YAML)". Anything that glows is a sprite and a light, so that is every
   lamp, candle and lit house here. `--cmd` can (`path: look.1.light`).

## Bugs

4. **Adding a prefab whose look is a list replaces the look with a blue box.** The new entity
   gets `look: {rect: [32, 32], color: '#8fb6ff'}` of its own, which hides the prefab's. The
   same happens to a prefab with no look (a door's zone). In `editor/src/10-doc.ys` the size
   that Add gives checks for a map look only. Worked around by dropping each one's `look`.
5. **The selection box ignores the pivot in the atlas.** A sprite whose region has the pivot
   `[0.5, 1]` is drawn standing on its place, and its box and handles hang below and to the
   right of it (`ed-sprite-box` in `editor/src/40-view.ys` reads the look's own `pivot` only).
   A sprite that plays a clip (the hero, Orla) gets no box at all.
6. **A whole number typed as a decimal makes the editor argue with itself.** Set `rot` to `1.0`,
   save, set it to `2`, save: "not saved - changed here and on disk, pick Mine or Disk", though
   nothing else touched the file. The file says `1` where the editor remembers `1.0`, and
   `ed-on-save-check` in `editor/src/21-disk.ys` takes the two for different. Met in the window
   after turning the hero, and it happens every time from `--cmd`:
   `{cmd: set, id: hero, path: rot, value: 1.0}`, `{cmd: save}`, the same with `2`, `{cmd: save}`.


## Rough edges

7. **A dark scene can't be seen while it is edited.** The undercroft's ambient light is
   `#1b2030`. The 3D tool has Full bright; the 2D view has nothing like it.
8. **`{cmd: play}` can't be given keys**, so an agent can start the game but not play it, and
   `live-keep` can only keep what happens by itself.
9. **Zones and footprints are invisible.** How much ground a door covers (`size`) and where an
   entity blocks the way (`foot`) are props, and the view shows a dot. A script can't tell the
   editor to draw a prop as a box. The Tiles tool's Path can't help: it doesn't know the
   entities in the way.
10. **A prop can't be typed as a pair of numbers.** `defscript`'s types have no point, size or
   list, so `size: [16, 7]` is either untyped or a warning.
11. **`slice` ignores `pivot` when it has no `grid`.** The docs do say the pivot goes on the
    grid's cells; a note in the reply would save the search.
12. **After an error the view keeps the last scene that ran**, under the open scene's dots and
    camera. For a while the quay looked like the chapel.
13. **Play isn't cut off at the game's screen.** The world goes on past 320 x 180, so an overlay
    the size of the screen (the fog) ends in the middle of the view.
14. **Camera, Follow says (none)** when the file names an entity that isn't there yet, so a
    missing one looks like an unset one.
15. **The Timeline opens by itself** after the first `anim-*` command and covers a third of the
    view in every shot after it. No command for closing it was found.
16. **Deleting a scene has no command**; in the window it is one button.
17. **A script's defaults show grey in the inspector, but the game doesn't get them** unless it
    calls `script-with-defaults`. The first run stopped on a prop that looked set.
18. **While playing, the arrow keys also move the selection** when the entity list was clicked
    last: the hero walks and the inspector jumps to the row above.
19. **Commands take longer than the docs say.** "A few milliseconds" each is about 60 here, so a
    scene's worth of edits is a wait of 10 to 20 seconds.

## What worked well

- **`env.edit`.** Two lines of `init` make each scene open and play by itself, which made four
  scenes as easy as one.
- **Terrain painting**: rects of `water` and `path`, and the edges are done.
- **`--cmd` for bulk work.** The same ids, sizes and undo steps as the window, one line of
  JSON back for each command, and a shot to look at.
- **The Add dialog** (plus, three letters, Enter) and the entity list's menu.
- **Files stay readable.** The scenes the editor saved diff well and could be read in review.
