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
- **`factory-set-rules` was enough** for changing a machine while it works, as Millrace's notes hoped.
- **The ui widgets covered the editor**: dropdowns, number fields and buttons, with the pictures
  of recipes drawn between them by `ui-draw`.
- **The random factories in the plugin's tests** also run the new rules, with a signal that
  changes every 17 ticks, against machines that never sleep.

- **Letting players build took no engine change.** The layout is a map in the state, belts find their
  way with a short breadth-first search, and undo keeps old layouts because they cost nothing to keep.
- **`gay fuzz` with the build keys** played 119 random runs in a minute and found nothing.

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
