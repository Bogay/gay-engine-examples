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
  none, within GitHub's 60 asks an hour.

There is no terminal. The screen is the engine's `tui` plugin (ratatui's widgets described
as data and drawn with ordinary draw commands), the numbers come from a native plugin of
this app's own, `sysstat`, and GitHub answers through the engine's `http` effect.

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
wraps the [procfs](https://crates.io/crates/procfs) crate. It gives YS three functions:

| Function | Gives |
|---|---|
| `sys-sample()` | this machine's counters now: CPU ticks (total and per core), memory, load, tasks, bytes in and out, and the process table as columns (pid, name, state, CPU ticks, memory, threads). On anything but Linux, `{"supported" false}` |
| `sys-cpu(prev curr)` | how busy the CPU and each core were between two samples, 0 to 1 |
| `sys-top(prev curr opts)` | the processes with their CPU use between two samples (1.0 is one core), sorted by `cpu`, `mem`, `pid` or `name`, filtered by `find`, the first `n` |

The engine wants native plugins to be pure, and a system monitor can't be, so the impure
part is one function: `sys-sample` reads the kernel's running totals and keeps nothing.
The rates need two samples, so the app keeps the last one in its state, and `sys-cpu` and
`sys-top` are pure: they give the same answer for a recorded sample as for a live one.
The process table is columns, not a map per process, because each ysc vector costs a few
KB.

Native plugins are compiled into the engine, and there is no way to add one from outside
its repository (FRICTION.md 1), so `native/build-engine.sh` makes an engine checkout at a
pinned revision, copies the crate in and makes the three edits the engine's docs describe:

```bash
gaugeloft/native/build-engine.sh                 # clones the engine into .engine/, builds it
.engine/target/release/gay-engine run gaugeloft  # needs this engine: requires: [tui, sysstat]
gaugeloft/native/build-engine.sh .engine --web   # also the browser's module
```

A stock `gay-engine` stops at the start with *unknown capability or package "sysstat"*.

## The recorded feed

`data/feed.yaml` is 61 samples, a minute of a 4-core Linux container building a crate,
recorded with W and cut down to the 40 busiest and 10 biggest processes. D switches to
it, and the app uses it by itself where `sys-sample` has nothing (macOS, Windows, the
browser). The tests, the screenshots and the web build all run on it, so they show the same
thing every time.

## How it is made

- `main.ys`: config, the state, and `update`, which draws the screen first (`tui`) so a
  click is read against what is on screen.
- `src/10-sample.ys`: one sample a second, from `sys-sample` or the feed; rates and the
  two-minute history.
- `src/20-repos.ys`: the GitHub requests (three a repository a poll, with no token: 60 an
  hour is GitHub's limit), the answers cut down to what the tab shows, and GitHub's ISO
  times as ages.
- `src/30-screen.ys`: the state as tui trees: a chart, a bar chart, line gauges,
  sparklines, tables and a popup.
- `src/40-keys.ys`: keys, clicks (`tui-hit`, `tui-row`), the wheel, the find and token fields.
- `src/50-record.ys`: W, the feed writer (`fs` to `user://`).

## Running and checking

```bash
gaugeloft/native/build-engine.sh                         # once: the engine with sysstat
GE=.engine/target/release/gay-engine
$GE run gaugeloft                                        # this machine, live
$GE test gaugeloft                                       # the app's 44 checks, on the feed
(cd .engine && cargo test -p gay-sysstat)                # the plugin's own tests
$GE shot gaugeloft --input gaugeloft/demos/tour.jsonl --out out/gaugeloft.png
python3 tools/gaugeloft_tour.py                          # make the tour again (gh api for GitHub's answers)
```

The web build, from the engine checkout after `build-engine.sh --web`:

```bash
cd .engine && target/release/gay-engine bundle ../gaugeloft --web --out ../out/gaugeloft-web
python3 -m http.server -d ../out/gaugeloft-web 8000
```

In the browser it plays the feed (there is no `/proc` in a page), and the Repos tab asks
GitHub from the page. The gallery (`tools/gallery.py`) builds with this engine too: run it with
`GE=.engine/target/release/gay-engine`, as every other example runs on it unchanged.
