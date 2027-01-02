# Eaveline's features, and how to check a change

What a player can do, how to get there with `gay`, what shows that it works, and what trips people up.
Read it before a change; [README.md](README.md) says how the code is laid out. The steps here were run.

## Seeing it

From the repo root. Each step is "TICKS [keys] [@X,Y]" (`tools/make_input.ys`); the canvas is 1280 by 720.

```bash
mkdir -p out
gay script tools/make_input.ys out/e.jsonl "2" "1 escape" "5" "1 @334,654" "2 mouse-left" "200"
gay shot eaveline --input out/e.jsonl --out out/e.png     # a town that is ready, all of it standing
```

- **A game without a save starts with the page of places.** Begin with `"2" "1 escape"` for bare land in Edo, or with
  `"2" "1 @486,200" "1 mouse-left"` for Taiwan, whose seals along the bottom stand one place further left from the third on,
  `@794,200` for the castle town, `@1102,200` for Venice, `@178,470` for Yazd, `@486,470` for the Dong village, whose seals stand as Edo's do, `@794,470` for the turf farm, whose seals stand as Taiwan's,
  or `@1102,470` for the shell town, which has neither season nor rain, so that its seals stand two places further left from the third on.
- **A shot starts on empty land.** The seal 町 at 334,654 puts down a town: one click for the small one (a street,
  a shrine), a second for the larger one (a river, a shrine with a tablet), a third for the castle.
  Leave 20 ticks between clicks.
- **Houses rise one after another.** Wait 200 ticks after the first town, 260 and 300 after the others.
  Residents come out later still.
- To draw: choose the tool, press, move while held, let go, wait.
  `"2" "1 escape" "5" "1 1" "1 @400,400" "2 mouse-left" "20 mouse-left+shift @900,400" "80"` is a straight row.
- `"1 wheel=-6"` brings the view nearer, `"20 q"` turns it (a right drag does nothing
  in a recording), `"1 h"` hides the seals, `"1 f3"` shows numbers.
- `--at 100,200` takes several pictures (`out/e-00100.png`), `--state out/e.json` writes the state after the last tick:
  a number there (`follow` is the resident's) proves more than a small picture. `| grep -v sound` keeps the output short.

## The features

"Row" is the straight row above. Steps go after it, or after the towns named.

| What the player does | Steps | What shows it |
|---|---|---|
| Houses, key 1 | the row | a row of houses with roofs that meet |
| Path, 2: a gate through a row, a bridge over a river with a lantern at each end, a shrine among trees | row, `"1 2" "1 @640,250" "2 mouse-left" "20 mouse-left+shift @640,600" "120"` | the row has a gate, the path goes through |
| Wards: a street with houses on both sides has a gate at each end, shut from ten at night | the town 町 of the first click, or two rows with a path between | posts with a beam and small side doors; the state's `plan` has `kido` |
| River 3, field 4, fence 5 | as the row, with that key | water, paddies, a fence |
| Paths that meet over a pond | a ring with 3 (`"1 3"`, then the mouse round to its start), a path across, and another that ends at it over the water; `tests/piers.ys` draws them | a platform in the water with three bridges to it; the state's `plan` has `pier` |
| An island in a lake | a wide ring with 3, and a small one in it, or a river that ends in it; `tests/lakes.ys` draws them | land in the water, a boat that goes round; the state's `grid` has `isles` and `courses` says the boats' ways |
| A building of its own on an island | one click with 1 inside a ring in a pond, two floors, in Edo, the castle town or Venice; `isle-town` in `tests/lakes.ys` | lotus in Edo's wide ponds from spring to autumn; the piece's `kind` is `benten`, `toll` or `friary` |
| Tree, 6 | `"1 6" "1 @560,300" "2 mouse-left"` | one tree a click |
| Floors, 7 | row, `"1 7" "1 @600,370" "2 mouse-left" "90"` | that row is a floor higher |
| Rub out, 8 | row, `"1 8" "1 @600,370" "2 mouse-left" "90"` | one house is missing |
| Pull, 9 (Shift moves the whole line) | row, `"1 9" "1 @640,370" "2 mouse-left" "20 mouse-left @640,500" "120"` | the row bends |
| Castle, 0: a closed ring grows a keep if wide enough | `"1 0"`, then a ring by mouse, or the third town | turrets on corners |
| Hill, -: hold to heap, Shift digs | `"1 -" "1 @640,300" "90 mouse-left" "20"` | the land rises, with dabs of the brush round it |
| A row, a path over a hill | that hill, then the row through 300,420, or a path up it as above | a wall of stones under the houses, stairs on the path; at the top a shrine with a torii below, if there is room |
| A waterfall | `"1 3"`, a river from 150,420 to 1100,330, `"1 -" "1 @560,330" "130 mouse-left" "60"` | the river lies higher by the hill, with a fall at each end; a boat stays on one stretch |
| A lock, in the castle town only | a river from 150,420 to 1100,330 with a hill as above, then a row beside the river just below the fall, and wait | stone walls and four gates in place of the waterfall; a boat waits, rises or sinks, and goes on |
| A field on a hill | that hill, `"1 4" "1 @520,330" "2 mouse-left" "30 mouse-left @780,330" "90"` | rice terraces; tea, a vineyard, olive or almond trees in the other places |
| A new town, the seal 白: the page of places | row, `"1 @390,654" "2 mouse-left" "5"`, then `"1 @486,200" "2 mouse-left" "30"` | seven pictures, then bare land with Taiwan's seals |
| A qanat, in Yazd only | a line with the third tool from 300,340 to 1000,340, then a path across it | a row of wells, steps down to the water beside the path, a basin at the lower end |
| Undo, redo | `"1 ctrl+z"`, `"1 ctrl+y"` | the line is as before |
| Season, light, rain | `"1 t"`, `"1 n"` (once noon, twice evening), `"1 r"`; other keys in between | the seals 春 時 晴 change too |
| Drawing style, G or the seals on the right | the first town, `"1 g"` | the seal 影 is red, thick strokes and hot light |
| A model on a table, M | the first town, `"1 m"` | the middle is sharp, what is nearer and farther blurs, the ink too; the sheet round it stays sharp |
| Racks, in the Dong village only | the ring of a castle with the tool 0, `"1 @486,470"` first | racks hung with rice, inside them granaries over a pond |
| Fish racks, on the turf farm only | the same with `"1 @794,470"` first | racks hung with split fish, inside them a boat drawn ashore |
| Album, B; a hint by a click on a blank | `"1 b" "5"` | 52 places |
| True story of a find, two clicks on its red seal in the album | `tests/stories.ys` does it with a ward gate | seals with a yellow corner have one; a page with when, what, where it is from and what is a guess, and a button back |
| Follow a resident, V, again for the next | second town, `"260" "1 v" "120"` | the view is close, a red mark over one; those who walk come first |
| Residents eat windfalls | the castle town's first sample, `"1 t"` twice for autumn, then some 1500 ticks | red apples lie under the apple trees; in the state one of `folk` has `ate` |
| Fish | a river of 20 points or more (key 3), or a closed one | slim silver fish side by side in Edo and Taiwan; in a pond dark carp, in Edo one red, in Yazd all |
| People to meet, on the walk only | go near a resident and click them, click again for the next line, B for the book; `tests/meet.ys` plays every tale in every culture | they stop, turn and speak in a bubble; what is given is held on the right, a guide walks ahead and waits, and the book of the walk keeps whom one has met |
| Limbs that move | walk, or look near a path; `tests/gait.ys` | whoever walks within 58 metres of the eye strides with legs and arms, shadows too; hermit crabs go on their legs and merfolk beat their tails; helpers on wheels roll and don't hop |
| Strangers of history, on the walk only | `tests/meet.ys` brings each guest of each culture in turn (`come` in `src/63-guests.ys` sets one down in a shot) | one at a time appears out of sight, talks, and is gone once nobody looks; the book has a page for them after the first |
| Help in the book and the album, only on request | `src/64-clues.ys`, `tests/clues.ys`; on the walk B, then a click on a blank row and on its button; in the album two clicks on a blank seal | first the riddle, then whom, where and when, then what this town has (red squares) and lacks (empty ones) |
| Incense at the earth god's shrine, in Taiwan only | on the walk, stand before the shrine and click the burner; `tests/offer.ys` does it | the seal 香 shows near it, the eyes bow three times over held sticks, which then stand in the burner and smoke, with a spark at night |
| By boat | a river with a path beside it, `"1 c"` on that path, Space, some 420 ticks, Space | the view sits at the bow and goes along the river; Space again puts it on the bank |
| On the road | a path as long as the screen is wide, `"1 c"` on it, wait until something free comes by, Space, some 200 ticks, Space | the view sits in it and goes along the road; Space again puts it beside the road. Carts turn at the ends of a road, wait for each other and stay off stairs and bridges. Venice has none |
| Walk in first person, C, back with C or Esc | any town, `"260" "1 c" "80" "60 w"` | the view from the street, no seals but the one that leads back; `stroll` holds where and which way |
| Shrine tablet | second town, `"260" "35 w" "20 a" "30" "1 @636,190" "2 mouse-left" "90"` | a board with circles fills the view |
| Colour prints, in Edo only | a stall at a busy bridge; `tests/print.ys` plays it: a click on a block, the sheet dragged into its marks, its back rubbed | four blocks, a sheet on which lines, yellow, red and blue come out one after the other, green where blue falls on yellow |
| A small game at its piece, one or two in a place | a place's `"games"` in `90-culture.ys` names them, and the `"piece"` of each what it hangs on; `tests/` has a file for each that plays it | a board comes down over the view; what is solved has a red stamp and a page in the album |
| A small game on the walk | stand on the walk before a shrine's tablet or a wall of tiles; `tests/walkplay.ys` does it in both | its seal shows from 9 m, a click opens the board, Esc leads back to the same place on the walk |
| Turn a row's front round, F over it | row, `"1 @600,370" "1 f" "90"` | the plain backs face the view |
| A picture with the town in it, P; open one, O | `tests/picture.ys`; for the whole way run in a window with `GAY_ENGINE_DIALOG=/tmp/a.png`, which answers both dialogs | the PNG has no seals and a chunk `eaVe`; O puts the town down as it was |
| A postcard with a front, words and the town in a stamp, Shift+P | `tests/postcard.ys`, `tests/short.ys`; a recording with `"keys": {"shift": true, "p": true}` and `"pressed": {"p": true}` in a line opens the page in `gay shot`; for the saved picture run in a window with `GAY_ENGINE_DIALOG=/tmp/a.png` | the page with both sides; the PNG is the front above the back, and O opens it, and a small JPEG of it |
| The parts of a postcard's back (`src/75-back.ys`) | `tests/back.ys`: every order of parts on small and large stamps, in every place. A new part goes into `PARTS`, `part-node` (the height it would like, and the least), `part-name`, `part-clicked` and `part-view` | the rows of the page with their arrows and crosses, and nothing on the back runs into anything else |
| The sum on a postcard's back (`src/73-riddles.ys`) | `tests/riddles.ys` works out each answer. A new sum goes at the end of `RIDDLES`, as a town's text keeps its place in that list, with a figure in `FIGURES` |
| A short link and its small stamp on the front, off at first | `tests/link.ys`, with the server's answers put in by hand; `eaveline-post/` run beside the game and `--server eaveline-post=http://127.0.0.1:8791` for the real thing |
| A town opened by a short link's page, beside the player's own | `tests/visit.ys`; with `eaveline-post/` beside it, `gay run eaveline --server eaveline-post=http://127.0.0.1:8791 --param town=CODE` | two buttons at the top; the save keeps the own town until one is pressed |
| The town as the desktop's wallpaper | `tests/wallpaper.ys`; `gay shot eaveline --param wallpaper=1 --at 300,16000 --ticks 16000 --out out/e.png`, with `--saves DIR` for a saved town | no page and no seals, the whole town seen from a camera that goes round, evening in the second picture |
| Copy a town, Ctrl+C; paste one, Ctrl+V | `"1 ctrl+c"`; pasting only in a test, `paste-town(s text)` | the hint says it is copied |

## Testing it

`gay test eaveline` (8 to 15 s; engine 0.6 stops a file after 20 s, later ones after 60, so a long new
test goes in a file of its own), `gay lint eaveline`, `gay fmt --check eaveline`. `tests/eaveline.ys`
has towns and helpers at the top, then checks. Use its helpers for a new check:

- `draw(s0 "path" [[0 -9] [0 9]])` draws in metres as the hand does; `stood(s)` lets everything rise.
- `kinds(s "l1")` lists the pieces of the first line drawn, `made(s "gate")` counts a kind in the town.
- `planted(s0 [[4 9]])` plants, `in-season(s 1 true)` sets season and night, `pull(s a b whole)` pulls.
- `hand(s x y down pressed)` and `tapped(s "b")` are the real mouse and keys, by way of `update`.
- `town` and `village` are the first two towns, standing.

`tests/hand.ys` checks saving and undo while the hand holds something.

`tests/choose.ys` is about the page that begins a new town.

`tests/taiwan.ys` does for `plugins/taiwan/` what `tests/eaveline.ys` does for Edo. It begins with `into-culture(test-init(1) "taiwan")`.
`tests/europe.ys` does it for `plugins/europe/`, `tests/venice.ys` for `plugins/venice/`, `tests/yazd.ys` for `plugins/yazd/`, `tests/dong.ys` for `plugins/dong/`, `tests/iceland.ys` for `plugins/iceland/`, `tests/reef.ys` for `plugins/reef/` and `tests/santa.ys` for `plugins/santa/`, and all check that every page of the album can be come upon.
A name at the top of a test file replaces the game's function of that name without a word: don't call a town `gated`, `across` or `crossing`.

`tests/cultures.ys` has a stand-in for another culture, and checks that a town, its pieces, its save, undo and the album go by
the culture that the town is of. `s.culture` is its name, `s.found` holds `{culture ids}`, and `into-culture` changes it.

`tests/land.ys` makes a few towns at random, of each culture in turn, with hills, and checks rules on all of them. After a change to what
stands on the ground, run many more: `GAY=path/to/gay python3 tools/eaveline_hunt.py --towns 100 --minutes 5` (about 5 s a town).
It prints a town that breaks a rule as a few steps; mend the game, then put those steps in `KEPT`. With `--speed` it times
updates while the hand heaps in a town, and fails when they are slow. A new rule is a function that
gives what is wrong or nil, and a line in `wrong-with`; a new kind of step is a line in `rand-step` and one in `stepped`.

`tools/eaveline_styles.py` puts all styles on one sheet; look at it after a new material or light.

A test proves the pieces. Whether they look right only a shot says, so look at one for anything drawn.

## Where a change goes

- Something that must keep clear of its neighbours grows by itself: a search in `plugins/edo/40-finds.ys` (`placed`, `edo/SEARCHES`),
  a shape in `26-marks.ys`, a line in `edo/KINDS` (`60-tables.ys`) and one in `edo/ALBUM`. A search doesn't see what another search has just found.
- What a kind of piece needs from the rules (room, sound, smoke, visitors) is a key in `edo/KINDS`, and what a kind of line
  needs is one in `edo/LINES` (`src/41-kinds.ys` explains them). A rule never names a new building.
- A piece needn't stand with its middle on its line: ask `span-of(p key other)`, not `half-of`, for what lies behind
  and before it. Houses of a line with `depth` differ in depth (`"deep"` in the piece, `depth-of` in `src/20-plan.ys`).
  Edo has neither, nor arcades (`src/41-arcade.ys`); Taiwan has all three, the castle town, Venice, Yazd, the Dong village, the turf farm, the shell town, Santa's village and the base on Silica the first two, and so has the stand-in "south" in `tests/cultures.ys`.
- A sound is made in `tools/eaveline_sounds.py` (one function for each place) and named in the place's `85-sounds.ys`; the keys are in
  `src/44-sound.ys`. `gay shot` prints `[sound] NAME` for each one that is played.
- What is Edo's own goes in `plugins/edo/`, its names begin with `edo/`; Taiwan's in `plugins/taiwan/` with `taiwan/`, the castle town's in `plugins/europe/` with `europe/`, Venice's in `plugins/venice/` with `venice/`, Yazd's in `plugins/yazd/` with `yazd/`, the Dong village's in `plugins/dong/` with `dong/`, the turf farm's in `plugins/iceland/` with `iceland/`, the shell town's in `plugins/reef/` with `reef/`, Santa's village's in `plugins/santa/` with `santa/`, the base's in `plugins/planet/` with `planet/`. A plugin loads before `src/`: its functions may
  call the rules and the building kit, its values at the top of a file may not. `python3 tools/eaveline_names.py`
  finds a culture's name in `src/`. What the rules ask of a culture is listed in `src/05-culture.ys`; a new key goes
  there, in `90-culture.ys` and in `ASKED` in `tests/eaveline.ys`.
- A shader function that a culture's shader and the game's both call goes in `plugins/town/`: a shader can only call what
  loaded before it. A new material is a number in `10-materials.ys` and a line in `edo/town` (`80-look.ys`).
- A decoration that always sits at one spot of a piece is a prop in that piece's shape. What lights up in the evening
  is named in the culture's `glows`. A piece needs a `body` even when it is all props.
- What a bridge looks like comes from what is round it (`edo/bridge-style` in `plugins/edo/30-bridges.ys`), looked at when the hand rests.
  Players are meant to find that out: the README doesn't tell, the album only hints.
- Never write a height: ask `land-y(s.grid x z)`. A piece of a line takes its height from `base-of` and the stones under it from
  `stones-under` (`src/20-plan.ys`). Something that grows by itself is dropped on a slope (`level-find?`) unless it brings
  its own stones, as the shrine does (`on-its-ground`).
- Clear of a path is about 2.4 m from its line, clear of a river about 3.8 m, clear of a house about 4 m.

## What trips people up

- **Run `gay lint eaveline` before a test or a shot**; it names most slips in a second.
- **A top-level name in the test file replaces the game's function of that name**, in the game too. `round`
  or `spot` there breaks things far away. Search `src/` for a new name first; `gay lint` doesn't see it.
- `{…}` with a call or a negative number inside is a YAML error; write `hash-map("a" f(x))`. A ` #` in a
  string on a code line starts a comment. Each pair of operators needs its parentheses: `((a + b) - c)`.
- The mouse over a seal or an open page doesn't draw. The strip at y 34 to 66 is the hint's.
- What grows by itself (`src/38-finds.ys`) is looked for only once the hand rests, and a town put down by 町 adds
  nothing to the album.
- The font holds only the signs the game uses: add one to `SIGNS` in `tools/eaveline_art.py` and cut it again.
- A text that changes in English loses its translation: change its line in `lang/zh-TW.yaml` or the culture's own, then
  run `python3 tools/eaveline_tongue.py` and `tests/tongue.ys`. `gay shot … --locale zh-TW` shows the Chinese sheet.
- In a `defshader` both branches of an `if` are worked out, so a branch saves no time.
- Without a graphics card a shot is right, but its frame times say nothing.

Change a key, a seal's place or a feature, and change its line here.
