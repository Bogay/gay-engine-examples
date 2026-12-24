# Archline: friction log

Archline is Eaveline made over for Taipei around 1910, from a copy of its folder. The question was how far one
design of a building toy reaches: which parts another country can keep, and which have the first one built in.
Linux x86_64 cloud container without a graphics card; engine main at b1134c0.

| What | Number |
|---|---|
| Lines of Archline that are Eaveline's, unchanged | 2797 of 3713, three in four |
| New files | 396 lines: the shophouse, the table of kinds, who walks under what |
| Files changed least | land, drawing, pulling, saving, making meshes in turn, the residents: 91 to 97% the same |
| Files changed most | gates (23% the same), trees and things (66%), what grows by itself (70%), lots (76%) |
| Eaveline's files with nothing to take over | castle, town houses, storehouses and temples, the maths tablet |
| An update while a row and a path are drawn in the sample town | median 0.8, 95% under 3.7, worst 15 ms |

## What stretched without a change of idea

- **Lines, and pieces worked out from them.** A town is still a list of lines. Undo, saving, pasting,
  bending, following a resident and the order in which houses rise came along as they were.
- **Lots from the row's start.** Narrower ones are two numbers.
- **One shader with numbered materials.** Nine new ones (brick, red tiles, stucco, glazed vases, ...) are
  nine functions and nine lines of a `cond`.
- **The residents.** Trades, homes and ways are places and hours, not buildings. Only the names of the places
  changed.

## What didn't

From the most work to the least. The first four are worth changing in a shared version.

1. **What a kind of building is was spread over eight files.** Its shape, block for the pointer, depth, height,
   yard, sound and album page each had a list of kinds of their own. `src/39-kinds.ys` puts all but the album
   into one table: a new kind is a shape and one line. Eaveline could take this file over without looking different.
2. **Everything stood in the middle of its line.** Aiming, trodden ground, "is this inside a house" and the
   outline under the pointer all measured the same distance to both sides. An arcade house has its front on the line
   and all of its depth behind it. Each piece now says how far it reaches back and fore (`span-of`), which covers the
   old case too.
3. **A house's size was a constant.** Depth, eaves and slope were read by name in many files. Here the depth
   belongs to the house, as paths, water, older rows and bends limit it. That is the largest new rule
   (`depth-of`), and it asks for neighbours up to 32 m away where 15 m were enough.
4. **People walked beside a path at a fixed distance.** Nothing could be over their heads. An arcade needs the walk to
   know how far out and how high it is at each point (`src/41-cover.ys`). Galleries, bridges with
   roofs and temple corridors would need the same.
5. **The country is in the lists.** What grows by itself, the album, trades, trees, small things, seals, texts and
   the mountain on the horizon are Edo's. They are data or small functions, so they are quick to
   replace, but they sit in the same files as the rules that use them.
6. **Seasons reach into every shader.** This version has one season. The season stays in the params, fixed,
   because shaders that share a params map must all read every key.
7. **The sample towns fit one depth.** Rows drawn for houses 7 m deep stand in each other's way at 14 m, so
   both towns were drawn anew.

## A small game taken over

Eaveline's `src/47-games.ys`, which plays the maths tablet, plays the wall of tiles here. Its idea held: a game is a map with
a start, a step and a view. Two things were missing, as the tablet leaves nothing behind: `start` now gets the piece
the game hangs on, and `keep` puts what was made there into the town. What a wall keeps belongs to its row, not to the
piece, because pieces are worked out anew and only lines are saved, undone and copied.

## Six styles at once

The look was meant to be picked once, and all of the trials stayed. That is cheap, because a style is one `defshader` over
the finished picture and one line in a table: about 230 lines for six, no pictures of their own, and only the chosen
one runs. The buildings had to learn one thing, to leave out their joints where a style asks for flat colour.
What it costs is looking: a new material or light has to read well in six styles, by day and by night, and no
test sees that. `tools/archline_styles.py` makes one sheet to look at.

A theme with its own houses and plants would be another matter, as every piece would need a version for each.

## A shared version, if there is a third

Two copies are cheaper than a frame for both as long as there are only two. If a third country comes, the cut would be: a
common part with the land, lines, lots, pieces, tools, saving and residents, and a folder for each country with its
table of kinds, shapes, finds, album, materials, trees and towns. Points 1, 2 and 4 can go into Eaveline
first, one at a time, each without a visible change. Seasons and the castle can stay Edo's own.

## Found in the engine's language

- **`fn([a b]):` with a block takes one argument and opens it, `fn([a b] ...)` in brackets takes two.** The
  block form is like `defn f(a b):`, so two arguments are `fn(a b):`. Mixed up, the first error came far from
  the mistake, or not at all.
- **`f(x)(y)` doesn't call what `f(x)` returns.** It is two expressions, and the second calls `y` with nothing.
  When `y` is a map that gives nil without an error, so every house had no shape, and the only sign was "no mesh"
  from the renderer. `gay lint` could warn about a call followed directly by a parenthesis.
- **A top-level name in a test replaces the game's function of that name**, here `crossing`. It is known from
  Eaveline and still took a while to see; a lint warning would help.
- **A material number plus metres in one uv** runs into the next material when the metres are negative. The
  test now checks that all corners of a quad are of one material.
