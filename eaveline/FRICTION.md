# Eaveline: friction log

What making a building toy that makes its own houses showed about GAY Engine, on its main at
9fabacb. Linux x86_64 cloud container, 4 cores, no GPU, so there are no frame times of a real screen.

| What | Number |
|---|---|
| Making one house in YS, plan to mesh | about 2 ms |
| An update while a row and a path are drawn on empty land | median 0.7, 95% under 6.3, worst 9.1 ms |
| The same over a town of 40 houses | median about 4, 95% under 10, worst 15 ms |
| Pulling a row of that town out of its place | median about 5, 95% under 10 ms for a short row and about 15 ms for one of twenty houses |
| Twelve rows, about 80 houses, drawn one after another | median 1.1, 95% under 9.1, worst 12 ms |
| A castle: a length of its wall, a turret, a keep of five floors | 0.2, 2 and 8 ms, each made once |
| A storehouse, a bath house, a temple's hall | 2, 3 and 8 ms, each made once |
| Drawing a castle on empty land, and a moat round it | median 0.4, 95% under 5, worst 17 ms |
| Fourteen residents: an update of all, one finding a way, all paths and places after a change | 0.05, 0.7, and 7 + 5 ms over two updates |
| Putting down a whole town | under 15 ms an update, as houses arrive one an update; 40 to 50 ms once when the seal is clicked again before the last town is done |
| In the browser (headless Chromium), an update in the sample town | at rest about 2 ms, while drawing 95% under 14, worst 21 ms |
| In the browser, handing a frame to the graphics card | about 5 ms, 350 draws |

So YS is fast enough to build houses while the hand moves, as long as an update makes only a few
(`MAKE-RATE` in `src/40-stand.ys`) and only pieces that changed. No native plugin was needed.

## What worked well

- **`mesh-make` from plain lists**, replaced under the same name while it is on the screen, is all a
  procedural house needs.
- **Shaders in YS** carried the whole look: 16 materials, water, paddies, fireworks and a print's sky,
  without one texture.
- **`canvas` pictures read by the ground's shader, vertex and fragment**, made paths, rivers and
  fields a drawing job: a few wide polylines that add up to soft edges.
- **`post` with `depth` and `world-at`** gave the ink line in about 20 lines.
- **`gay shot --input`** with made recordings was the way to look at everything, and
  `gay test` runs the hand's own functions, so the rules of what grows are tested without a picture.
- **`gay fuzz`** ran 300 games of random drawing, some over a full town, and found nothing.

## What made the browser stutter

A player with a real graphics card found the browser version a little rough, most when nothing was drawn.

- **The page paces its frames by `setTimeout`, not by the screen** (the loop at the end of `web/engine.js`).
  A frame came 12.7 to 20.7 ms after the last one. When that falls close to a refresh, up to 30% of the
  frames share a refresh with another, and as many refreshes show nothing new. A copy of the page that
  waits for `requestAnimationFrame` and then for the tick had one frame for every refresh, at rest, while
  turning the view and while drawing. The engine could do the same.
- **`if` and `cond` in a shader work out all of their values** (they become `select`), so one shader for
  16 materials paid for 16 on every pixel. A `cond` that ends the function of a `reduce` is a real branch:
  `reduce(fn(acc once) cond(...)) start range(1)`. That took a fifth off a frame drawn in software and
  left the picture as it was. The docs say how both work (docs/drawing.md, "Limitations"), but not that the
  loop is the way to a branch; a form of its own for that would be clearer.
- **The page draws every pixel of a dense screen**, four times the work at a pixel ratio of 2. `?res=game` is the
  only other choice; a key for the largest picture a game wants drawn would help.
- **Two shadow cascades draw everything that casts once more each.** One was enough here.
- **In the game itself**: everything that follows from letting go of a line was done in one update. Now each
  update does one step of it (`search-step` in `src/38-finds.ys`), which also made undo and
  loading a town light.

## Gaps

- **A see-through mesh is the only way out of the depth a `post` reads.** Grass and falling petals got
  an ink line each until their colour was given an alpha of 0.99. A key that says "not in the
  depth" would say what is meant.
- **A shader that moves vertices casts the shadow of the mesh as it was.** Growing houses had to be
  scaled with `pos` and `scale` instead.
- **Shaders that share a params map must all read every param**, or each draw warns "unknown
  params". The look (night, season, snow) goes to six shaders, so some read a value times 0.
- **Extra parentheses call the result.** `(let([...] vector(...)))` and `(when(...))` inside a call try to
  call what they return, and so does `(((a + b) - c))`. The error comes only when the line
  runs ("can't call a float"): one hid in the outline under the pointer until a click
  found it. `gay lint` could warn about a call whose head is a parenthesised sum.
- **A comment between the lines of a call that spans several is a syntax error**, reported at the next
  line as "did not find expected key".
- **`: ` in a string on a code line breaks the file.** The hint in the message helps.
- **`gay shot --profile` lists functions by their own time only.** Where an update goes is easier to see by
  total time, so the rows for `replan` or `still-view` had to be searched for.
- **`gay fuzz` doesn't try keys that the game reads through data**, here 1 to 8 from a table of tools; they
  have to be named with `--keys`.
- **A `billboard` with soft edges writes depth, a `mesh` with them doesn't.** Spray by a waterfall got a ring of ink round every
  puff; `blend: add` takes it out of the depth.
- **`tools/make_input.ys` writes no mouse `dx` and `dy`**, so a drag that turns a camera does nothing in a
  recording made with it (this repository's own tool).
- **The engine's web files don't run as a Claude artifact as they are**: it refuses `.ys` and `.yaml`,
  so they were renamed and `fetch` wrapped, as for Rulewright.
- **A test file's top-level name replaces the game's function of that name, and nothing says so.** The game's own test had a
  `crossing` that stood in for `crossing` in `src/10-land.ys`: every row planned after that line got its gates in the
  wrong place. `gay lint` could warn.
- **`gay shot --help` answers "shot needs --out FILE.png"**, and `gay test --help` looks for a folder of that name. Five of eight
  sessions new to the game lost a look at the docs to it.
- **`gay shot --state` keeps the last tick only.** With `--at`, a state for each picture would save a run for each.
- **A `mesh-heightfield` of 20 by 20 squares takes about 5 ms**, which is too much for land that moves under the hand. The plots of
  hills are made by the game itself with the sheet's parts worked out by column and row, and with squares twice as wide while the
  hand heaps, which took heaping from 13 ms an update to about 5.
  Among houses an update also does only one of its jobs at a time (`heap-job`): in the browser 95% went from under 38 ms to under 19. A mesh whose heights alone can be sent again would do it better.
- **`0.0 == 0` is false**, so a test for "nothing heaped here" with `==` was true nowhere and cost ten times the work until
  a profile showed it. `zero?` is right. `gay lint` could warn about `== 0`.
  It came back with water: heights that were 0 one time and 0.0 the next made undo plan houses again where nothing had moved.

## A second culture

Taiwan began as a copy of this game, Archline, to find out how far one design of a building toy reaches. Three lines in four stayed
as they were. Both are one game now: the rules in `src/`, and a plugin for each culture. What didn't stretch, from the
most work to the least:

- **What a kind of building is was spread over eight files**: shape, block for the pointer, depth, height, sound, album page. It
  is one table now.
- **Everything stood in the middle of its line.** An arcade house has its front on the line and all of its depth behind.
- **A house's size was a constant.** Now it is limited by paths, water, older rows and bends, and asks for neighbours up to 32 m away.
- **People walked beside a path at a fixed distance**, and nothing could be over their heads.
- **Seasons reach into every shader.** A culture with one season has it fixed.
- **The sample towns fit one depth.** Rows drawn for houses 7 m deep stand in each other's way at 14 m.

A third, the castle town of about 1500, was a test of that. It is about 1,550 lines in `plugins/europe/`, its font, its towns and
its tests. What the rules still had to learn:

- **Two things that both others had moved out of them**: the walls of a house whose ends slant (`src/32-walls.ys`) and what a closed row has in
  its yard (`src/37-yards.ys`).
- **Ground, crop and signs of styles by culture**: three keys that a culture may leave out.
- **Wide lots**: a river passed under a house whose middle it missed, and the house stood in the water.
- **An old mistake came to light.** A row's front was settled by its first two points when the hand was slow, so it could turn its back on
  a path. No shot of the others had shown it, for from most sides both fronts look alike there.

A fourth, Venice, is about 1,540 lines in `plugins/venice/` and about 180 changed in the rules. Two thirds of those are parts that the castle town
had and that both need now: faces of a wall for windows (`src/34-faces.ys`), the square before a church and the washing lines (`src/39-spots.ys`).
What was new to the rules:

- **A line that moves to another**: a row beside a canal. It happens when the hand lets go, or the row would jump while it is drawn.
- **More than one boat on a river**, and boats of several kinds.
- **A front that looks for water before it looks for a path.**
- **The page of places** had room for three.
- **An old mistake of the tests.** A town in `tests/europe.ys` was called like a function of the rules, `gated`, so no gate was made in the
  towns after it, and no check said so.

A fifth, Yazd, is about 1,390 lines in `plugins/yazd/` and about 60 changed in the rules, the fewest so far. The niche with a pointed head
that it needs everywhere is in `src/34-faces.ys` now, where Venice takes its windows' heads from. What was new to the rules:

- **A place without rivers.** Nothing in the rules asked for one; only a test did, that wanted a mesh for a boat.
- **Ground that is not a meadow**, in the shader of the ground and of the tufts of grass.
- **A row that a house alone can look at, but that is no house** (`"noted"`), and one that stands on the ground at its `"middle"`.
- **An old mistake came to light.** With one more culture the random towns fell to other cultures, and one of Venice's had a water gate 2.7 cm in the ground.

A sixth, the Dong village, is about 1,370 lines in `plugins/dong/`, and nothing in the rules had to change for it: `src/34-faces.ys` only took
over the helpers for walls round a shape with many corners, which Yazd had and which towers need too. What it showed:

- **A house on posts needs no wall of stones.** The rules for ground (`"ground" "all"`) had that from Venice. The test of the random towns had the
  length of Venice's walls written into it, and asks the shape itself now.
- **Rivers are too narrow for the long bridges** that this place is known for. The bridge goes on over both banks instead, where the path is straight and nothing is near.
- **The square before a tower was often missing**, since the land rolls more than a level square allows. It lies on the land like a cloth there.
- **The same trap of the tests again**: a town called `crossing` took the place of a function of the rules, and a fence got two gates.

A style of drawing is cheap, about 40 lines and no pictures of its own, but it costs looking: a new material has to read
well in all of them by day and by night, and no test sees that.

Found in the engine's language meanwhile:

- **`fn([a b]):` with a block takes one argument and opens it, `fn([a b] ...)` in brackets takes two.** Mixed up, the first
  error came far from the mistake, or not at all.
- **`f(x)(y)` doesn't call what `f(x)` returns.** It is two expressions. When `y` is a map that gives nil without an error.
- **A material number plus metres in one uv** runs into the next material when the metres are negative. A test checks
  that all corners of a quad are of one material. Round things that begin deep in the ground or end high up fell into it all the same,
  the lamp posts of the other two among them; `turned` (`src/30-kit.ys`) keeps clear of it now.
