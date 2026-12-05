# Siftglass: friction log

What building Siftglass showed about GAY Engine as an engine for a data tool rather than a
game, used the way an outside developer would, with one exception: the data work needed a
native plugin, and native plugins can only live in the engine repository (friction 1), so
the `table` plugin went into the engine as
[Bogay/ysengine#483](https://github.com/Bogay/ysengine/pull/483), merged as
[e7f3f39](https://github.com/Bogay/ysengine/commit/e7f3f39) (0.2.0 plus later main). The
app itself changes nothing in the engine. Same kind of machine as the others: a Linux x86_64
cloud container, no GPU (lavapipe).

## Numbers

| What | Measured |
|---|---|
| App size | 1,086 lines of YS (data 124, query 101, grid 153, chart 316, side panels 145, app 200, main 47), 19 checks in `tests/`; the `table` plugin is 2,000 lines of Rust with 9 unit tests, 2 YS tests and a fuzz case; 340 KB of fonts |
| Open `weather.csv` (2,193 rows), headless | 5 updates in 16 ms, 3.2 ms an update, reading the file included |
| Open a 12 MB CSV (200,000 rows, `--big 200000`), headless | 4 updates in 425 ms: `table-csv` is 0.3 s of it, then the index, the column summary and the chart's numbers |
| The plugin on 200,000 rows | filter 12 ms, sort 28 to 40 ms, search 27 ms, stats 28 to 53 ms, group by month 32 ms, histogram 3 ms, a page of 30 rows 0.1 ms, writing 125,000 rows as CSV 72 ms (the whole table in docs/table.md) |
| Scrolling and hovering a 200,000-row table | the same as a 20-row one: the grid asks `table-page` for the rows in sight only |
| Web export (`bundle --web`, from an engine checkout) | 15 MB; ready 0.8 s after load on WebGL2 in headless Chromium; files, columns, sorting, the chart and Ctrl+V paste all work; only the JSON and YAML datasets (friction 3) |

## What worked well

- **A native plugin was the right tool.** YS over a vector of maps was far too slow for tens
  of thousands of rows; in Rust the same work is milliseconds, and because the plugin's
  answers are plain maps and vectors (an index vector of row numbers, a stats map, a
  groups map) the YS side stayed simple: work the query out once per change, keep it in the
  state, draw from the state.
- **Turn-based apps.** `tick-rate: 0` with `wake: [mouse-move]` means the app costs nothing
  while nobody touches it, and hover tooltips still work.
- **The prelude's ui kit** covered nearly everything: `ui-list`, `ui-dropdown`,
  `ui-text-field` (with `ui-submitted?` for Enter), `ui-tabs`, `ui-scroll-begin`/`end` with a
  `content` size for a virtualised table, `ui-status-bar`, `ui-button`.
- **`fs` effects** were enough for a desktop file browser: list two folders, watch the
  player's folder so a file dropped in shows up by itself, read as text, JSON or YAML, write
  exports. `in.paste` gave a second way in.
- **Resizable windows** worked at once: the layout is computed from `in.screen` every update.
- **Tests** drive the whole app without a window: load, filters, search, sort, charts,
  paste, export and the saved session.

## Friction

Severity as in Sprout's log.

1. **Native plugins only come from the engine repository** (high for tools)
   ([#489](https://github.com/Bogay/ysengine/issues/489); #101 built the compiled-in kind, WASM components later). A data
   explorer needs a CSV parser and fast columnar work, which YS can't do at this size. The
   only way was a crate in the engine's workspace, registered in `crates/ysc-host`, behind a
   cargo feature, with an `InputKind` and a fuzz case: an engine PR (#483), not something an
   outside developer can do. It also means the app runs only on an engine built with that
   PR, and the gallery needs such an engine too.
2. **The player can't bring their own file** (high for tools)
   ([#480](https://github.com/Bogay/ysengine/issues/480)). No open dialog and no drag and
   drop. On the desktop the player copies files into `user/` (watched, so they appear); in
   the browser `user://` is the page's private storage, which the player can't put files
   in, so pasting text is the only way in there. **Fixed** (#574): **Open...** is
   `fs-open-file` (a dialog on the desktop, an upload in the browser) for CSV, TSV, JSON and
   YAML; the file joins the list as pasted text does.
3. **Files that ship with the app: only JSON and YAML reach a web export**
   ([#466](https://github.com/Bogay/ysengine/issues/466), and
   [#495](https://github.com/Bogay/ysengine/issues/495)) (medium). `bundle --web` ships
   `data/` as one `data.json`, so `weather.csv` and `trips.csv` aren't there, and
   `ferries.yaml` comes back as `ferries.json`. Siftglass opens the first file it can list
   when the one it wanted is missing.
4. **Exports can't reach the player in the browser** (medium)
   ([#487](https://github.com/Bogay/ysengine/issues/487)). Export writes
   `user://exports/<file>-<n>-rows.csv`: on the desktop the player goes and finds it, in the
   browser it lands in private storage with no download. **Fixed** (#574): Export is
   `fs-save-as`, a save dialog or a download.
5. **JSON and YAML maps lose their key order** (medium for tools)
   ([#494](https://github.com/Bogay/ysengine/issues/494)). Records come in with their keys
   sorted, so `orchard.json`'s columns show as `age grade kg ...` instead of the file's
   `tree variety row ...`. A CSV or a list of lists keeps its order; a player's JSON file
   doesn't.
6. **CSV in `data/` isn't data** (low). `env.data` takes JSON and YAML only, so a game that
   ships a CSV table reads it with an async `fs` read instead (and see 3). Covered by the
   suggestion in #466.
7. **No minimum size for a resizable window** (low, not filed). Below about 900 x 600 the
   panels overlap; the app narrows its side panels and wraps the filter bar, but can't stop
   the window getting smaller.
8. **YS traps** (low, known). `hash-map: "id" ...` with a value starting with a quote is a
   YAML error (`=>: hash-map(...)` works); a bare expression line in a `defn` needs `=>:`;
   infix inside call arguments needs parens; `#"..."` regex literals didn't work
   (`re-pattern`); `": "` inside a string on a code line breaks YAML; naming a function
   `emit` silently shadowed the prelude's; bindings inside `then:` or `cond` branches need a
   helper function. Each cost a run.
