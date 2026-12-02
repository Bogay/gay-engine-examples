# Tallowdeep: friction log

What building Tallowdeep showed about GAY Engine, used the way an outside developer would
(`gay-engine` from `cargo install --git https://github.com/Bogay/ysengine --rev 2b8576e
gay-engine --locked`, then checked on 0.2.0 at 083fe44; nothing changed in the engine). The point of this game is a
terminal-style UI made only with the `tui` plugin (ratatui's widgets as data), a turn-based
game loop, field of view and memory, and the `procgen` and `nav` plugins together. Same
machine as the others: Linux x86_64 cloud container, 4 cores, no GPU (lavapipe).

## Numbers

| What | Measured |
|---|---|
| Game size | 666 lines of YS, no art or sound files (everything on screen is the tui grid) |
| Load to first frame, headless | 0.87 s, 256 MB peak RSS |
| Drawing the screen | 1.4 ms a frame for the tui call (80 x 30 cells, about 300 draw commands), whatever the game does |
| One turn | about 7 ms in YS: the map rebuilt as styled spans (about 5 ms, friction 2), field of view, one `nav` flow field for the monsters. With X (explore) about 8 ms more for the frontier and a second flow field |
| Playing by hand in a window (F1) | 84 FPS, 1.8 ms per update on lavapipe; exploring 72 FPS |
| Watching the bot in a window (F1) | 24 FPS with the state pane open, which lists the whole state (2,600 lines) every frame |
| The bot ("Watch the candle") | 7 runs in 15,000 updates (about 8 minutes of play), the best reaching depth 6 of 6; 7.0 ms per update headless, a turn every second update |
| Web export (`bundle --web`, from an engine checkout, #355) | 14 MB; ready 0.9 s after load in headless Chromium (WebGL2); the title, play and X look as on desktop |
| Memory over an hour | not soaked: a turn-based game holds still between keys; the bot mode is the soak driver for a later run |

## What worked well

- **The tui plugin.** The whole game is one `tui` call a frame on a tree of plain maps:
  panels with rounded borders and titles, gauges, a table, a sparkline of the wax, a
  braille canvas candle on the title, a list menu and popups with `area`. No layout code,
  no fonts, no art. The bitmap font is ASCII only, but borders, blocks and braille are
  drawn as shapes, so they join cleanly.
- **`tui-text(tui-buffer(...))` in tests.** A test reads the screen as text: "the map
  shows you", "the title says depth 1 of 6".
- **`grid-fov`** gave the field of view in one call, and `grid-flood` the reachable cells.
- **`procgen-rooms` + `roll-on`** made each depth, the same for a saved run's depth when it
  is made again.
- **The `nav` plugin.** One `nav-flow` toward you a turn moves every monster
  (`nav-step`); with `"blocked"` set to the cells you haven't seen, the same call drives
  auto-explore toward the edge of the known map. Moving from the prelude's `tilemap-flow`
  was a three-line change, with the same answers, and took the flow fields out of the
  profile.
- **OS key repeat** (`in.repeated`) made held arrow keys walk, with no timer in the game.
- **Saves** took the run as plain data (the map as strings, the seen cells as a list).

## Friction

Severity as in Sprout's log.

1. **A game function named like a core function replaces it silently** (medium)
   ([#383](https://github.com/Bogay/ysengine/issues/383)). `defn take(s i)` (pick up an
   item) turned another file's `take(8 xs)` into a call to the game's `take`, failing
   inside it with "expected a number, got vector" and nothing about the name. `key` had
   the same problem. Renamed to `take-item` and `key-hint`.
2. **Getting a map into the tui costs more than the rest of a turn** (medium)
   ([#384](https://github.com/Bogay/ysengine/issues/384)). The map is a paragraph of styled
   spans, built in YS from 1,232 cells after every turn: about 5 ms. The game keeps the rows
   in its state so the frame doesn't pay for it. A bigger map or a real-time game in this
   style wants a cell-grid node that takes characters and style indices.
3. **`fx` results are opaque** (low) ([#385](https://github.com/Bogay/ysengine/issues/385)).
   Saving when the depth changes, but not over another effect, needs the state and the
   effects apart. The prelude's `engine-split` does it but reads as internal and isn't in
   the core docs; `test-step` drops effects, so the "a run's end clears the save" test
   calls the game's function and splits the result itself.
4. **`partition-by` is missing in ysc** (low)
   ([#357](https://github.com/Bogay/ysengine/issues/357#issuecomment-7354552596)); joining
   cells with the same style is a `reduce` instead.
5. **Roguelike keys** (low) ([#356](https://github.com/Bogay/ysengine/issues/356)). `>`,
   `.`, `?`, `,` never reach a game, so the stairs are G or Enter, waiting is Space and help
   is F; H is taken by vi-keys.
6. **The F1 state pane lists a vector of one-letter strings one per line** (low). The
   map's rows (22 vectors of 56 tiles) become 1,200 lines in the pane, and the pane is
   rebuilt every frame (the bot drops from about 40 to 24 FPS with it open). Worth knowing
   before keeping a big grid in the state; not filed.
7. **0.2.0 warns about its own procgen package** (low)
   ([#386](https://github.com/Bogay/ysengine/issues/386)): the built-in packages still say
   `engine: "0.1"`, so every start prints a warning the game can't fix.
8. **Web export needs an engine checkout** (high, known)
   ([#355](https://github.com/Bogay/ysengine/issues/355)), as for every example.

## Scored against the readiness audit (v2)

| Audit item | Seen in Tallowdeep |
|---|---|
| Plugins (tui, procgen, nav) together | worked on the desktop and in the browser with `requires: [tui, procgen, nav]` |
| Tests | 29 checks in `tests/tallowdeep.ys`, including the screen as text |
| Known limits: YS speed | a turn-based game hides it; the map-to-spans step is the cost (friction 2) |
