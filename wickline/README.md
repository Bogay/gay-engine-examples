# Wickline

A programming puzzle game made with GAY Engine as a readiness test. The lamps of a small
town are lit by wicks, little lamplighter automata, and you write the one function every
wick runs once a beat, `step(me)`, in YAMLScript. Light every lamp of a street at once to
solve it. Each street solved gives the wicks a new tool, and the later streets need them:
oil that runs out, wind that puts lamps out again, a maze, two wicks running one program.

```yaml
!ys-0
defn step(me):
  if (me.here == "lamp") && not(me.lit):
    hash-map("do" "light" "say" "點燈")
    "east"
```

| | |
|---|---|
| Pick a street | arrows and Enter, or the mouse |
| Run the program | ctrl+enter or Run |
| Pause, one beat on, back to the start | Pause, Step, Reset |
| How fast the street runs | the 1x / 4x / 16x / 64x button |
| Back to the streets | Esc (the program is kept) |
| In the editor | tab puts in two spaces, Enter keeps the indent (two more after a `:`), completions pop up after two letters (up, down, Enter or tab, Esc) |

`me` always has `here` (`"street"`, `"lamp"` or `"well"`), `lit`, `beat` and `mem` (what
your last answer gave as `"mem"`), plus `oil` and `id` on streets with oil or two wicks.
The tools add `x`/`y` (compass), `look` (eyes), `dark` (ledger), the `["go" x y]` answer
(route) and `lit-lamps` (almanac). The street's beats are its limit; the game keeps your
best beats and your shortest program (in lines) for each street.

## What it uses

- **A game hosting a game**: your program runs in the street machine (`machine/`), a
  hosted game in a process of its own (`host-open`, `host-play`, `host-step` for speed,
  `host-state` for its summary, `host-error` for its errors, `host-close` when it stops
  answering). Run writes the program to `machine/src/bot.ys` with `fs-write` and opens a
  fresh machine, so an endless loop, a runaway allocation (`memory-limit: 256`) or a
  redefined name can't hurt the game, and nothing is left from the last run.
- **The engine's code checks**: problems as you type (unknown names, wrong arity, unused
  locals, YAML errors) and completions with signatures come from the `fs` `"code"`
  requests, run on the machine's code with your program laid over it, so they check what
  will actually run. A name your program shares with the machine (`light`, `move`, ...) is
  an error, and Run refuses it.
- **Errors where you wrote them**: a failed run shows the engine's message with "your
  program:4:3" and the line, and the line is underlined in the editor.
- **The ui kit's text area** in a Unifont font, with line numbers, plus tab, auto-indent,
  completions and squiggles built around it (`src/30-editor.ys`).
- **2D lights**: the street is a lit group at dusk; lit lamps are warm lights and each wick
  carries a small lantern.
- **Determinism**: the machine is pure YS stepped by update count, so the same program
  gives the same beats every time; the tests run reference programs for all eight streets
  and pin their beats.
- **CJK**: comments, strings and what the wicks say can be Chinese or Japanese (drawn in the
  code font over the street, with `host-from-game`).
- **Saves**: `progress` keeps the solved streets, the best results and every street's program.

## Running it

```bash
gay-engine run wickline                    # from this repository's root (or `run .` inside wickline/)
gay-engine test wickline                   # the game's own parts
gay-engine test wickline/machine           # the streets, solved by reference programs
```

In a browser it runs through the engine's `web/serve.py` with the game copied to the
engine's `games/wickline/` (`web/play.html#wickline`). It does **not** run from a desktop
bundle or a static web export: those can't write `machine/src/bot.ys`, and a hosted game
can only be opened from a folder (see FRICTION.md).

`machine/src/bot.ys` is written by the game and isn't in git. If you leave one there with
a clashing name, `gay-engine test wickline/machine` loads it too; delete it first.

`assets/code.otf` is a subset of GNU Unifont 15.1 (ASCII, Latin-1, punctuation, kana and
9,237 common Chinese and Japanese characters; see `assets/code-LICENSE.txt`), made with
`pyftsubset` (fonttools) as in `tools/wickline_font.sh`. The street tiles, icon and sounds
are made by `python3 tools/wickline_art.py wickline`.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
