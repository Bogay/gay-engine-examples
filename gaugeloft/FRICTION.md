# Gaugeloft: friction log

What building Gaugeloft showed about GAY Engine used for an application rather than a game.
The engine was 0.2 at 08c55f7 (now e9a2489, see "Since then"), built by `native/build-engine.sh` with this app's `sysstat`
plugin added (FRICTION 1: there is no other way); nothing else in the engine changed. The
point is an app: a terminal-style UI made only with the `tui` plugin, a native plugin of its
own wrapping a Rust library (`procfs`), the `http` effect for a real API, `fs` for a feed and
a token, and the same app in the browser. Same machine as the other examples: Linux x86_64
cloud container, 4 cores, no GPU (lavapipe).

## Numbers

| What | Measured |
|---|---|
| App size | 820 lines of YS (main.ys and src/), 500 lines of Rust in the plugin (with its tests), a 180 KB recorded feed |
| One tick, headless | 3.6 ms: 1.3 ms each for the two `tui` calls (update reads hits and areas, view draws; 120 x 45 cells, a chart, a bar chart, sparklines, two tables), 0.65 ms building the tree each time |
| `sys-sample()` | 0.96 ms for 86 processes (about 11 us a process, so a desktop with 400 processes is about 4.5 ms, once a second); `sys-cpu` + `sys-top` on two samples 0.05 ms |
| A window (Xvfb, lavapipe) | 175 FPS for 30 updates/s, 237% CPU, nearly all drawing the same 117 commands again (friction 5) |
| Web export (`bundle --web` from the patched checkout) | 11 MB; ready in 0.8 s in headless Chromium on WebGL2 and WebGPU, 4.9 ms an update, the feed playing; the Repos tab asks GitHub from the page |
| Tests | 53 checks in `tests/` on the feed and handed-in source answers, the screen read as text, plus 4 Rust tests and a speed test in the plugin crate |

## What worked well

- **The tui plugin makes a dashboard easy.** A line chart of two minutes of CPU, a bar per
  core, line gauges, sparklines, sortable tables with a selection that ratatui keeps in view,
  popups with `area:`, a text field with a cursor: all plain maps, no layout code and no
  fonts. Box drawing, blocks, braille and bullets drawn as shapes kept everything crisp in the
  bitmap font.
- **Writing a native plugin was the easy part.** `NativePlugin` is a name, a description and a
  table of functions on ysc values; spatial's crate was a good model. Wrapping `procfs` took
  an hour, and a plugin compiled for `wasm32` just answers `{"supported" false}` there.
- **Keeping the impure part small paid off.** `sys-sample` returns running totals and keeps
  nothing; `sys-cpu` and `sys-top` turn two samples into rates and are pure. The same code
  shows the live machine and the recorded feed, and the tests, shots and browser all use the
  feed.
- **`tui-text(tui-buffer(...))` in tests**: "the token field hides it" is one check on the
  screen's text (`••••1234`).
- **`http` answers in the input.** The gallery tour (`demos/tour.jsonl`) carries GitHub's
  answers on tick 5, so `shot` and `replay` show the Repos tab without the network, and a test
  feeds an error the same way.
- **`data/` and `user://`**: the feed and the watch list are `env.data`; W writes a new feed to
  the player's folder, T a token, the same on the desktop and in the browser (OPFS).
- **Shadowing warnings** caught `emit` (a prelude name) and `double?` (a core one) at load.

## Friction

Severity as in Sprout's log.

1. **A native plugin can't come from outside the engine** (high)
   ([#489](https://github.com/Bogay/ysengine/issues/489)). The plugin is a crate in this
   repository, but it only builds inside an engine checkout: `native/build-engine.sh` clones
   the engine at a rev and edits the workspace, `crates/ysc-host`'s features and its plugin
   list. Everything after that needs the custom build too: the browser module, `bundle --web`
   and the gallery. A stock engine stops with *unknown capability or package "sysstat"*.
2. **A plugin that reads the outside world breaks replays** (high)
   ([#490](https://github.com/Bogay/ysengine/issues/490)). `sys-sample` isn't recorded, so a
   `run --record` doesn't replay what was shown, and `shot` and `test` read the live machine
   (a shot of the first tick shows this container's processes, different each time). The app
   can't tell it's in `shot` or `test`, so it can't pick the feed by itself: the tests press D
   first, and so does the tour. A recorded "source" kind of plugin function, answered like
   `http`, would fix it.
3. **`http` doesn't trust the system's certificates** (medium)
   ([#491](https://github.com/Bogay/ysengine/issues/491)). Behind a TLS-inspecting proxy every
   request on the desktop answers `invalid peer certificate: UnknownIssuer`, while curl and the
   browser work. In this container the desktop Repos tab could only be checked with recorded
   answers.
4. **Nowhere to keep a token** (medium) ([#493](https://github.com/Bogay/ysengine/issues/493)).
   Private repositories need one. The app keeps it in `user://github-token`, which works, but
   the `fs` answer is in every `run --record` recording and the token is in the state, so the F1
   pane shows it. README.md says not to share such a recording.
5. **An idle dashboard draws flat out** (medium)
   ([#492](https://github.com/Bogay/ysengine/issues/492), with #471 and #477). 30 updates a
   second, 175 frames, 237% CPU under lavapipe for a picture that changes once a second. Turn-
   based would suit an app, but then nothing wakes it for the next sample.
6. **The tui result is made twice a tick** (low, not filed). `update` needs the hits and
   areas of what's on screen, `view` the draw commands, so both call `tui`: 2.6 ms of the 3.6.
   Fine at 30 Hz; a bigger screen would want `update` to get the last frame's result.
7. **YAMLScript as code** (low, known). A string with `": "` in it ends the expression (`"no
   feed: ..."` is a YAML error at load), and `{...}`/`[...]` can't be a whole value in code mode
   (`sec =: {"dt" 1.0}`): `hash-map(...)`, or data mode with `=::`. The errors point at the line,
   so each took a minute.
8. **The browser has no `/proc`** (expected): the plugin answers `{"supported" false "os"
   "web"}` and the app plays its feed. Process names are the kernel's 15-character `comm`.

## Scored against the readiness audit (v2)

| Audit item | Seen in Gaugeloft |
|---|---|
| Non-game apps | a dashboard is a good fit for the tui plugin; the missing pieces are around it: outside plugins (#489), recorded sources (#490), idle drawing (#492), secrets (#493) |
| Plugins | writing one is easy; shipping one is a fork (#489) |
| Networking | `http` works in the browser and in recordings; on the desktop it fails behind TLS-inspecting proxies (#491) |
| Web export | runs on WebGL2 and WebGPU with the feed; needs the patched engine's module |
| Tests | 53 checks on the recorded feed, including the screen as text; 4 plugin tests in Rust |
| Determinism | holds only because the app sticks to the feed in tests and shots (#490) |

## Since then: sources (engine e9a2489)

Friction 1 and 2 are fixed in the engine, and Gaugeloft now uses both fixes:

- **1, an outside plugin** (#489, the engine's docs/plugins.md "A plugin of your own"):
  `native/gay-extra` lists `gay-sysstat`, and the engine's `scripts/build.sh` builds with it
  when `GAY_PLUGINS` names it. `native/build-engine.sh` no longer edits the engine's files;
  it clones a pinned rev and runs that script. One catch remains: the plugin crates name
  the checkout's `gay-plugin` and `ysc` by path, so the checkout has to be at `.engine/`.
- **2, recorded reads** (#490, "Sources"): `sys-sample` is now the sysstat source's
  `sample` call. The app asks once a second and takes the answer from the next input, so a
  `run --record` recording holds the samples and `replay` shows them again. A shot is told
  the source is off and the app plays the feed; a test gets samples only if it hands them in
  (the tests do both). The tests and the tour still press D, which plays the feed at once
  rather than after the first answer.
- **A process source**: `plugins/gitstat` is about 100 lines of Python answering JSON lines,
  with `kind: source` and its op in `plugin.yaml`; the engine starts it on first use. It
  needed no build step, and the same `source-call` and `source-value` as the Rust one. The
  browser can't start programs, so there it answers that process sources are desktop only,
  which the panel shows.
- One ask at a time: the app keeps `asking` until the answer comes, so a slow `/proc` read
  can't queue asks behind it.
