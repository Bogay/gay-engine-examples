# Wickline: friction log

What building Wickline showed about GAY Engine, used the way an outside developer would
(`gay-engine` from `cargo install --path` of Bogay/ysengine at 083fe44, `--locked`, nothing
changed in the engine). The point of this game is the engine as a **scripting host inside a
game**: the player writes YS in an in-game editor, the game checks it with the engine's code
tools and runs it in a sandbox with limits, and errors come back to the player's lines. Same
machine as the others: Linux x86_64 cloud container, 4 cores, no GPU (lavapipe).

## Numbers

| What | Measured |
|---|---|
| Game size | 786 lines of YS for the game, 480 for the street machine (130 of them street maps), 198 of tests; 1.1 MB code font, 77 KB of sound, 1 KB of tiles |
| Load to first frame, headless | 0.41 s (`shot --ticks 1`) |
| Run to first beat | 0.43 s: write `bot.ys`, start a new machine process, load it, 8 updates (0.13 s) to the first beat. So about 0.3 s of it is the new process and its load |
| A beat | about 0.2 ms on Crooked Lanes, with an A* `["go" x y]` and the ledger every beat (2,000 beats in 0.4 s, in `gay-engine test`) |
| 64x | Mill Corner (25 beats) is lit 0.95 s after Run, opening included |
| Memory, in a window under Xvfb | game 291 MB RSS, machine process 66 MB; each Run replaces the machine process (ps shows one during play) |
| An endless loop in `step` | caught after 2.5 s (the game's limit; the engine marks the viewport "not answering" at 2 s), the machine closed |
| A loop at load (outside `step`) | caught after 6 s (opening a machine normally takes 0.3 s) |
| Tests | 26 checks on the machine (all 8 streets lit by reference programs with their beats pinned, bad answers, mem, sensors, wind, determinism) and 30 on the game (including the stuck-machine guard), 0.4 s each |
| Web (`web/serve.py`, headless Chromium, WebGL2) | first state 0.8 s; a pasted program with CJK comments and strings runs and lights the street as on desktop |
| Desktop bundle, static web export | **can't run a program** (friction 1) |
| Memory over an hour | not soaked: the machine is a new process every run, and the game itself holds a program text and a summary |

## What worked well

- **`host` is a real sandbox for player code.** A process per run, `host-error` with the
  player's file, line, column and a caret, `host-busy?` to catch an endless loop, `host-close`
  that ends it at once, `memory-limit` for the machine, `host-step` for fast-forward and
  `host-state` with paths for a small summary. The player's mistakes never reached the game.
- **The code checks are good enough for players.** The `fs` `"code"` lint finds unknown names,
  wrong arity and unused locals as you type, and `"complete"` gives names with signatures and
  docs. Checked against the machine's own code (with some work, friction 3), they say exactly
  what will fail.
- **ysc's errors** are clear once cleaned of the engine's frames: "your program:4:3: index 0
  out of bounds" plus the line.
- **Determinism** came free: the street is pure YS stepped by update count, so a program gives
  the same beats every time, in tests and in the window.
- **The text area** handled a 1 MB Unifont subset, CJK widths, line numbers, selection,
  copy and paste with no trouble.
- **2D lights** made dusk in a dozen lines: an `ambient` group, a light per lit lamp, a small
  one on each wick.
- **`host-from-game`** let the game draw the wicks' speech over the viewport in its own font.

## Friction

Severity as in Sprout's log: **high** blocks or badly slows a shippable game, **medium**
costs real time or needs a workaround in every game of this kind, **low** is polish.

1. **No supported way to run a player's YS** (high)
   ([#410](https://github.com/Bogay/ysengine/issues/410)). `eval`/`load-string` take Clojure,
   in the game's own namespace, with no limit short of the 5 s tick. The hosted-game sandbox
   needs the program in a file in the hosted folder, so Run writes `machine/src/bot.ys`. That
   works under `gay-engine run` and `web/serve.py` only: a desktop bundle's folder is
   read-only to `fs`, `host-open` can't open `user://`, and on a static web export the writes
   stay in the page while the hosted game fetches its files over HTTP. So Wickline can't be
   shipped as a bundle. `host-open` taking source files in memory, like it takes `"scenes"`,
   would fix all three.
2. **Where is the hosted folder?** (medium) ([#411](https://github.com/Bogay/ysengine/issues/411)).
   `host-open`'s folder is relative to the directory `run` started in (in the browser, the
   page's root), while `fs` is relative to the game, and the game isn't told its folder. The
   game tried `machine`, `wickline/machine` and `games/wickline/machine` in turn, until the engine
   looked in the game's own folder. In the
   browser, `serve.py` gives no `sources.json` for a nested folder, so the machine loaded with
   no `src/` ("unknown symbol: new-street"); a static `machine/sources.json` works around it,
   which is also why Reset writes an empty `bot.ys` before showing the street.
3. **Code checks only see the game's own folder** (medium)
   ([#412](https://github.com/Bogay/ysengine/issues/412)). To check the player's program
   against the machine, the game reads the machine's files, lays them over its own (blanking
   its own `src/`), and adds the program as `src/player.ys`. A path like
   `machine/src/bot.ys` in `"files"` is silently ignored. A name the program shares with the
   machine is reported only on the machine's file, so `"only"` must include it and the game
   moves the problem to the player's line.
4. **No IME** (high for CJK players) ([#413](https://github.com/Bogay/ysengine/issues/413)).
   Neither the desktop nor the browser takes input-method text, so Chinese and Japanese can
   only be pasted. Once in, they draw and run fine.
5. **The text area isn't a code editor yet** (medium)
   ([#414](https://github.com/Bogay/ysengine/issues/414)). The cursor, selection, scroll and
   geometry are prelude internals (`ui-impl-fields-*`), tab moves the focus, and there is no
   auto-indent: for YS, where indent is syntax, the game adds both (stripping `tab` from the
   input). The area keeps its cursor when the game swaps the text for another street's, and
   the first version crashed on `subs` past the end. Auto-indent only works when a newline
   arrives alone in an update (typed, not pasted with other text).
6. **YS compile errors** (medium) ([#415](https://github.com/Bogay/ysengine/issues/415), with
   [#357](https://github.com/Bogay/ysengine/issues/357)). `_ =: f(x)` in a `defn`, and a
   `=>:` block holding a `concat:` block after a local inside `when`, compile to "interface
   conversion: *lang.Vector is not lang.IPersistentMap: missing method AssocEx" with no line;
   it took bisecting by `defn`. `": "` inside a string in code ("Tools: ", "line 3: msg") is
   a YAML "mapping values are not allowed" error, six times in this game, and players of a
   programming game meet the same message from the lint. The scanner's line numbers can be one
   off.
7. **Hosted game that fails to load prints engine internals** (low)
   ([#416](https://github.com/Bogay/ysengine/issues/416)): "keeping state: unknown symbol:
   engine-keep" on the console, each time a player's program has a syntax error.
8. **The game's `update` hides `clojure.core/update`** (low). `update(w "oil" dec)` in the
   machine called its own `update(s in)` with the wrong number of arguments. Every game
   defines `update`, so core's is never usable in game code; worth a line in the README.
9. **The browser needs `fonts: [code]` in `config`** (low, documented). The desktop loads every
   font in `assets/`, so the game ran there and failed in the browser with "no font 'code'".
   A warning on the desktop when a font isn't listed would catch it before shipping.
10. **ysc has no lazy infinite sequences past `take`** (low, documented): `first(drop-while(..
    iterate(..)))` is "this infinite seq needs take or take-while first"; `recur` it is.
11. **Driving the editor from tests** (low). `xdotool` typed CJK as garbage on Xvfb, and
    Playwright's `insertText` reaches nothing (no IME, friction 4); both had to paste.
    `ctrl+a` from `xdotool key` arrives with ctrl already up; `keydown ctrl` first works.

12. **A program can redefine the prelude's and core's names** (low, found in review). A
    `defn assoc(...)` in `bot.ys` replaces `assoc` for the whole machine, prelude included
    (it broke the engine's own state keeping), and Wickline's clash check only covers the
    machine's names. It stays in the sandbox: a hosted game's effects other than sounds and
    logs are dropped (`src/host.rs`), so a review probe that returned `fs-write-text` effects
    this way wrote nothing. But a program could fake a "lit" summary, so a game with
    leaderboards would want the engine to refuse those names in a hosted program.

## Scored against the readiness audit (v2)

| Audit item | Seen in Wickline |
|---|---|
| Sandboxing (#158) | holds for player code through `host`: separate process, no files or network but what the machine's effects ask for; `eval` would not have been safe |
| Error surfacing | good: file, line, column, caret, call chain; the game trims the engine's frames |
| Shipping (bundles, web export) | blocked for this genre by friction 1 |
| Text input | good for Latin text; CJK only by paste (friction 4) |
| Known limits: tick time | a beat costs 0.2 ms; 64x is limited by opening the machine, not by beats |
