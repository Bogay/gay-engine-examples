# Gaugeloft

A system and repository monitor that looks like a terminal app, made with GAY Engine to see
how far the engine goes past games. It has three tabs:

- **Overview**: CPU over the last two minutes, each core, memory and swap, load, network
  in and out, tasks, and the ten busiest processes.
- **Processes**: every process with its CPU, memory, state and threads. Sort it, find one by
  name or PID, and open one to watch its CPU while the details are open.
- **Repos**: pull requests, commits and workflow runs of the GitHub repositories in
  `data/watch.yaml`, asked for every five minutes. It watches Bogay/ysengine, which is
  private: press T and give a token with read access (it's kept in `user://github-token`, so
  don't share a `run --record` recording made with it; FRICTION.md 4). Public repositories need
  none, within GitHub's 60 asks an hour. Beside them, *This checkout* is the git checkout the
  app runs from: branch, ahead and behind, changed files and the last commit.

There is no terminal. The screen is the engine's `tui` plugin (ratatui's widgets described
as data and drawn with ordinary draw commands), the numbers come from a native plugin of
this app's own, `sysstat`, the checkout's status from a Python program, `gitstat`, and GitHub
answers through the engine's `http` effect.

| | |
|---|---|
| Tabs | 1, 2, 3, Tab, or click a tab |
| Pick a process or pull request | Up, Down, PgUp, PgDn, Home, End, the wheel, a click |
| Sort processes | C (CPU), M (memory), P (PID), N (name) |
| Find a process | / then type; Enter keeps it, Esc clears it |
| A process's details | Enter or a double click; Esc closes |
| Another repository | Left, Right, or click it |
| Ask GitHub now | R |
| Give GitHub a token (private repositories) | T, then paste or type it and Enter |
| Pause sampling | Space |
| This machine or the recorded feed | D |
| Record a feed | W (60 s, written to `user://feed.yaml`) |

## The native plugin

`native/gay-sysstat` is a Rust crate that implements the engine's `NativePlugin` trait and
wraps the [procfs](https://crates.io/crates/procfs) crate. It is a **source** (the engine's
docs/plugins.md, "Sources") and two functions:

| | Gives |
|---|---|
| `source-call("sysstat" "sample" id)` | in a later input, `source-value(in id)`: this machine's counters now: CPU ticks (total and per core), memory, load, tasks, bytes in and out, and the process table as columns (pid, name, state, CPU ticks, memory, threads). On anything but Linux, `{"supported" false}` |
| `sys-cpu(prev curr)` | how busy the CPU and each core were between two samples, 0 to 1 |
| `sys-top(prev curr opts)` | the processes with their CPU use between two samples (1.0 is one core), sorted by `cpu`, `mem`, `pid` or `name`, filtered by `find`, the first `n` |

The engine wants native plugins' functions to be pure, and reading `/proc` isn't, so that
part is the source: the app asks for a sample once a second with a `source` effect and gets
it in the next input, the way `http` answers come. Being input, a `run --record` recording
keeps the samples, and `replay` shows what was on screen. `shot` and `test` never read the
machine: a shot is told the source is off and the app plays the feed, and a test hands in
samples itself. The rates need two samples, so the app keeps the last one in its state, and
`sys-cpu` and `sys-top` are pure: the same answer for a recorded sample as for a live one.
The process table is columns, not a map per process, because each ysc vector costs a few
KB.

The plugin is compiled into the engine, from outside it (the engine's docs/plugins.md, "A
plugin of your own"): `native/gay-extra` is the crate that lists it, and the engine's
`scripts/build.sh` builds with it when `GAY_PLUGINS` names it. Nothing in the engine changes.
`native/build-engine.sh` does that for an engine checkout at a pinned revision:

```bash
gaugeloft/native/build-engine.sh                 # clones the engine into .engine/, builds it
.engine/target/release/gay run gaugeloft  # needs this engine: requires: [tui, sysstat, gitstat]
gaugeloft/native/build-engine.sh --web           # also the browser's module
```

The plugin crates name the engine's `gay-plugin` and `gay-ys` by path, so the checkout has to be
`.engine/` (the docs explain why). A stock `gay` stops at the start with *unknown
capability or plugin "sysstat"*.

## The process source

`plugins/gitstat` is a source too, but a program rather than a crate: `plugin.yaml` says to
run `python3 gitstat.py`, which reads one JSON object a line on stdin and answers on stdout
(the engine's docs/plugins.md, "Process sources"). Its one call, `status`, runs `git status`
and `git log -1` in the game's folder and answers the branch, how far it is ahead of and
behind its upstream, the changed and new files, and the last commit. The Repos tab asks with
each poll (and on R). Nothing to compile; it needs `python3` and `git`. It runs only on the
desktop: in the browser the panel says process sources are desktop only, and in a shot that
the source is off.

## The recorded feed

`data/feed.yaml` is 61 samples, a minute of a 4-core Linux container building a crate,
recorded with W and cut down to the 40 busiest and 10 biggest processes. D switches to
it, and the app uses it by itself where the source has nothing (macOS, Windows, the
browser, a shot). The tests, the screenshots and the web build all run on it, so they show the same
thing every time.

## How it is made

- `main.ys`: config, the state, and `update`, which draws the screen first (`tui`) so a
  click is read against what is on screen.
- `src/10-sample.ys`: one sample a second, from the sysstat source or the feed; rates and
  the two-minute history.
- `src/20-repos.ys`: the GitHub requests (three a repository a poll, with no token: 60 an
  hour is GitHub's limit), the answers cut down to what the tab shows, GitHub's ISO
  times as ages, and gitstat's ask.
- `plugins/gitstat`: the process source (`plugin.yaml`, `gitstat.py`).
- `src/30-screen.ys`: the state as tui trees: a chart, a bar chart, line gauges,
  sparklines, tables and a popup.
- `src/40-keys.ys`: keys, clicks (`tui/hit`, `tui/row`), the wheel, the find and token fields.
- `src/50-record.ys`: W, the feed writer (`fs` to `user://`).

## Running and checking

```bash
gaugeloft/native/build-engine.sh                         # once: the engine with sysstat
GE=.engine/target/release/gay
$GE run gaugeloft                                        # this machine, live
$GE run gaugeloft --record out/gl.jsonl                  # live, recorded: the samples are in it
$GE replay gaugeloft out/gl.jsonl                        # the same samples again
$GE test gaugeloft                                       # the app's 53 checks
(cd gaugeloft/native/gay-sysstat && cargo test)          # the plugin's own tests
$GE shot gaugeloft --input gaugeloft/demos/tour.jsonl --out out/gaugeloft.png
gay script tools/gaugeloft_tour.ys                          # make the tour again (gh api for GitHub's answers)
```

The web build, from the engine checkout after `build-engine.sh --web`:

```bash
cd .engine && target/release/gay bundle ../gaugeloft --web --out ../out/gaugeloft-web
gay server static ../out/gaugeloft-web     # your own gay: the engine pinned here is older than the command
```

In the browser it plays the feed (there is no `/proc` in a page), the Repos tab asks
GitHub from the page, and This checkout says process sources are desktop only. The gallery (`tools/gallery.ys`) builds with this engine too: run it with
`GE=.engine/target/release/gay`, as every other example runs on it unchanged.
