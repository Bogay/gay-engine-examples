# Lectern: friction log

What building Lectern showed about GAY Engine as an engine for an application rather than a
game, used the way an outside developer would: the engine at
[f89daee](https://github.com/Bogay/ysengine/commit/f89daee) (0.2.0 plus later main), built
from a checkout as `cargo install --git ... --rev f89daee` would, and nothing changed in the
engine. The point of this app is text: Markdown parsed in YS, rich text in real fonts, a
terminal-style presenter screen, files read and watched, two screens, and pictures out.
Same machine as the others: Linux x86_64 cloud container, 4 cores, no GPU (lavapipe).

## Numbers

| What | Measured |
|---|---|
| App size | 1,020 lines of YS (Markdown 233, layout 235, show 99, presenter 137, overview and picker 61, main 255), 34 checks; 2.0 MB of fonts |
| Load to first frame, headless | under a second; 5 updates of the picker in 0.7 ms |
| A slide on screen, window (F1) | 140 FPS, 0.33 ms a tick (0.31 ms in YS), 23 draw commands, lavapipe |
| The presenter's screen, window (F1) | 92 FPS, 1.6 ms a tick (the `tui` call and two scaled slides), 111 draw commands |
| Laying a slide out (first time) | a few ms, nearly all `rich-layout`; opening the overview cold lays out all 12 slides in about 150 ms (one update), then it is cached |
| Live reload | the file saved, the slide updated on the same slide and build within about a second (the desktop watch polls three times a second) |
| Export (`tools/lectern_export.py`) | 12 slides at 2560 x 1440 plus a 1.6 MB PDF in 3.4 s: three `shot` runs |
| Two screens | relay + two desktop windows, and a desktop audience with a headless Chromium presenter: in step, no desync |
| Web export (`bundle --web`, from an engine checkout, #355) | 16 MB; ready 0.87 s after load on WebGL2 and on WebGPU, 0.2 to 0.3 ms an update; only the YAML deck (friction 3) |

## What worked well

- **Rich text** did most of the work. Inline Markdown turns into `[b]`, `[i]` and two custom
  tags (`code` switches to the mono font, `link` the colour), and `rich-layout` wraps it in
  real fonts with real bold. Its layout cache makes a frame cheap.
- **`tui` with live content inside.** The presenter's screen is one `tui` call; empty
  paragraphs with an `id` leave panels whose places come back in `areas`, and the real slides
  are drawn into them as scaled, clipped groups. `tui-row` makes the list of slides
  clickable. `tui-text(tui-buffer(...))` tests the screen as text.
- **`group` with `scale` and `clip`** made thumbnails, the overview and push/cover/wipe
  transitions without any other feature.
- **`fs-read` and `fs-watch`**: edit the talk in any editor and the slides follow, on the
  same slide. Three lines.
- **`shot --scale 2 --at ...`** is an exporter: the same app, played headless from an input
  file, gives exactly the pictures the audience sees, at four times the pixels, with sharp
  text.
- **Lockstep as a second screen.** Two copies of the app in a relay room, `view` choosing
  by `net-me`, and every key moves both. The desync report named the field that differed.
- **Tests** (`test-run`, `test-step`, and the parser as plain functions): 34 checks, no files
  needed.

## Friction

Severity as in Sprout's log.

1. **A group can't be drawn half transparent** (medium)
   ([#462](https://github.com/Bogay/ysengine/issues/462)). Crossfades, builds fading in and
   the toast all need it. Lectern walked every command and rewrote each colour's alpha;
   overlapping shapes showed through each other, and anything it didn't know to rewrite
   stayed opaque. Lectern now uses the engine's group `alpha`.
2. **No second window** (medium) ([#467](https://github.com/Bogay/ysengine/issues/467)).
   A presenter's screen is the reason presenter apps exist. The relay route works (and
   lets a phone be the presenter), but it takes a relay, two processes, two windows placed
   by hand and 4 ticks of input delay, for what is one app on one machine.
3. **Text files that ship with the app can't be read everywhere** (medium)
   ([#466](https://github.com/Bogay/ysengine/issues/466)). `decks/*.md` work under `run`,
   `shot`, a desktop bundle and `serve.py`, but a web export on a static host doesn't ship
   them, and online games read no files at all. `data/` reaches everywhere but takes only
   JSON and YAML, so a YAML deck may hold Markdown as one `markdown:` string, and the web
   gallery shows only the YAML deck.
4. **A regex literal drops `+` after `*` inside a character class** (medium, silent)
   ([#463](https://github.com/Bogay/ysengine/issues/463)). `/[-*+]/` didn't match `+`, so
   `+` builds were read as paragraphs. The front end strips "possessive quantifiers" without
   looking at classes. Written as `[-+*]`.
5. **`replace` with a function inserts `#function[fn]`** (low)
   ([#464](https://github.com/Bogay/ysengine/issues/464)), and **`split` keeps trailing
   empty strings** (low) ([#465](https://github.com/Bogay/ysengine/issues/465)): two ysc
   differences from Clojure met in a parser. `$1` replacements and tolerant code instead.
6. **Keeping `net-me` in the state as `me` desyncs** (low)
   ([#468](https://github.com/Bogay/ysengine/issues/468)). The net prelude says to keep it
   in the state, but only `state.net.me` is left out of the desync hash. Kept as `net` now.
7. **YAML traps in YS code** (low, known). Strings with `: ` (`"Now: "`, an online status
   line) broke loading, `[...]` flow lists of strings needed `vector(...)`, `defn f()::`
   with `=>:` returned a map with a `=>` key, a block `if` after `=>:` broke the file, and
   misplaced parens in `\(when(...) x)` called `nil`. All already in the README's tips or
   the project's gotchas; each cost a run.
8. **An unknown draw command prints the whole command** (low, not filed). Passing a `tui`
   result's `view` (a list) as one command printed 10 KB of JSON for one mistake.
9. **Web export needs an engine checkout** (high, known)
   ([#355](https://github.com/Bogay/ysengine/issues/355)), as for every example.

## Scored against the readiness audit (v2)

| Audit item | Seen in Lectern |
|---|---|
| Text and fonts | strong: real TTF bold, wrapping, alignment and custom tags; sharp at any `--scale` |
| Non-game apps | doable, and pleasant for the parts games share (input, drawing, tests); the gaps are app-shaped: group opacity, a second window, shipping text files |
| Files | `fs` and watches are good on the desktop; the browser and online reach only `data/` |
| Multiplayer | lockstep doubles as a remote control, desktop and browser together |
| Export | `shot --scale` and an input file make a faithful exporter with no app code |
| Tests | 34 checks in `tests/lectern.ys`, including the presenter's screen as text |
| Web export | runs on WebGL2 and WebGPU; YAML decks only (#466) |
