# Rulewright: friction log

What making a small rule editor and a production line showed about GAY Engine, on its main at
7b7d82e. Linux x86_64 cloud container, 4 cores, no GPU.

| What | Number |
|---|---|
| An update at 1x, with the panel, 8 machines | 1.0 ms |
| An update at 16x, with the panel, 8 machines | 1.3 ms |
| A whole shift of 118 seconds, without a picture | about 70 ms |

## What worked well

- **Shifts are cheap to try.** 192 programs ran in 13 seconds in a test file, and a search that changes
  one rule at a time found the good ones. The recipes and orders were tuned until no single
  program was the best at everything.
- **`factory-set-rules` was enough** for changing a machine while it works.
- **The ui widgets covered the editor**: dropdowns, number fields and buttons, with the pictures
  of recipes drawn between them by `ui-draw`.
- **The random factories in the plugin's tests** also run the new rules, with a signal that
  changes every 17 ticks, against machines that never sleep.

- **Letting players build took no engine change.** The layout is a map in the state, belts find their
  way with a short breadth-first search, and undo keeps old layouts because they cost nothing to keep.
- **The control room took no change to the plugin**: signals and rules with several conditions were
  enough for commands that reach across the works.
- **`gay fuzz` with the build keys** played 119 random runs in a minute and found nothing.

## The big works, a stress test

It took the place of Millrace, a game of its own that only did this (removed after 2e67ea0). Both have
3,165 machines and about 100 of them awake a tick, so they were measured side by side, on the engine's
main at cc95920, after 3,000 updates with the whole factory in view:

| What | Millrace | The big works |
|---|---|---|
| Belts | 3,375 | 3,600 |
| Items on them | 37,100 | 30,100 (37,300 after 5,000 updates) |
| An update on the desktop, mean of 3,000 | 7.5 ms | 7.9 ms |
| An update in the browser, mean of 3,000 | 10.7 ms | 12.3 ms |
| Memory | state 22 MB | state 22 MB |

The browser ends in the same state as the desktop (`gay test --web`), and `gay mcp` runs 600 updates of
it in about 5 seconds.

What making it showed:

- **One `riders` command for many belts.** One command a belt took 25 ms a frame to read for 3,375
  belts; one a block has the same items and costs hardly more than they do.
- **Building over many updates** keeps the blocks out of step. Put down all at once, they all worked in
  the same few updates, and one update in twenty took 23 ms.
- **Lines thinner than a pixel cost as much as wide ones** (low). The game has to leave them out from
  far away itself (`FAR` in `src/55-big-view.ys`).
- **The profiler's own memory sample looks like a slow update** (low). With `--profile`, every 60th
  update takes about 15 ms more, and the report calls it a spike.

## Friction

None of these has an issue yet.

1. **A test can't press a widget by its id** (medium). A test of the editor has to click at pixels,
   so moving a button breaks it, and a click a pixel off does nothing without a word. Something like
   `test-click(s "smelter/0/up")` that looks the rect up in the ui would fix both.
2. **Mixing the two call forms in one block fails far from the cause** (low). Under `concat:`, a line
   `vector: ...` and a line `mapcat(...)` can't stand together, and the message is about a YAML
   "simple key". Lint could name the trap.
3. **Tuning in a test file has no way to write its table** (low). `write-file` is only there in
   `gay script`, which can't load a game, and a test stops after 20 seconds, so the search had to
   print its results as failed checks from four copies of the game.
4. **A variable called `ge` in a test file quietly replaces `>=`** (medium). After `ge =:: [{do: gear}]`
   every `i >= 3` in that file was true. `gay lint` has a warning for this (`shadow-core`), but it
   doesn't read `tests/`, and `gay test` says nothing.

## The open land

Works of 9 machines a block (two mines, two pits, two smelters, a press, two splitters), all in view, on
the same container. An update has 16.7 ms.

| Machines | Belts | Desktop, 1x | Desktop, 4x | Browser, 1x | Browser, 4x |
|---|---|---|---|---|---|
| 55 | 60 | 1.0 ms | | 1.1 ms | |
| 451 | 500 | | 5.7 ms | | |
| 667 | 740 | 5.5 ms | 8.3 ms | 4.2 ms | 6.4 ms |
| 991 | 1,100 | | 12.7 ms | 6.3 ms | 9.3 ms |
| 1,306 | 1,450 | 9.2 ms | | | |

At 991 machines one update in twenty takes more than 20 ms at 4x, so the land has room for 1,000. The
desktop numbers were taken with the profiler on. Drawing on a real graphics card was not measured.

What the engine could do about it, none of it needed yet:

- **Choosing what the camera sees** is over half of an update at 667 machines: a YS filter over every belt
  and machine, each frame. A list of shapes that stays with the renderer until it changes, and is cut
  to the view there, would take that away.
- **Saving** 200 KB of works stops the game for about 20 ms. The open land saves its coins only every half
  minute for that reason. Writing a save in the background would do.
- **Placing one machine** among 1,000 takes about 50 ms, since the layout is compared as a whole.
  That is the game's own to improve.
