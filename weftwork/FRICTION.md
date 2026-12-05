# Weftwork: friction log

What building Weftwork showed about GAY Engine as a toolkit for **applications**, used
the way an outside developer would (gay-engine 0.2.0 built from Bogay/ysengine main at
f89daee; nothing changed in the engine). The questions: can the ui prelude carry a real
editor, do parent and child entities work as a document model, and how does a window that
mostly sits still behave? Linux x86_64 cloud container, 4 cores, no GPU (lavapipe).

## The short answer

Yes for the editor, with workarounds for three things an app needs that a game doesn't:
a screen that is current after every click in a turn-based window (#477), files the
player can choose (#480), and widgets on a zoomed canvas (#479). The ui prelude did
almost everything else without a single custom widget: the palette, the inspector, tabs,
split panes, context menus, dialogs, tooltips, toasts and undo are all prelude calls.

## Numbers

| What | Measured |
|---|---|
| Size | 1,660 lines of YS in 6 files, plus the `weft` plugin (429 lines) and 123 lines of tests; two fonts copied from the engine's editor, an icon from `tools/weftwork_icon.py` |
| Load to first frame, headless (`shot`) | 1.1 s, 231 MB peak RSS |
| An update with nothing to evaluate (a mouse move) | 13 ms headless: building the panels and the canvas of 14 nodes |
| Running the graph for the preview, 48 x 48 | Tartan (14 nodes, no noise) 29 ms; Bloom (15 nodes, 3-octave noise) 114 ms, almost all of it `noise-fbm` (about 43 µs a sample, 2,304 samples). 32 x 32: 17 / 56 ms; 64 x 64: 42 / 191 ms |
| The same after a change near the output | about 20 ms (Tartan, changing the last Mix each update; Bloom re-run with nothing changed: 19 ms): `weft-run-cached` reuses every node upstream of the change, so Bloom's noise runs again only when the noise node or what feeds it changes |
| Window under Xvfb, 900 mouse moves | RSS 331 MB after 150 moves, 341-343 MB after 300 to 900: flat |
| Window doing nothing | 2.0-2.3 cores busy (lavapipe draws every frame, #471). The game itself updates only on input. Since #571: 0.1% of a core |
| Web export (`bundle --web` from an engine checkout, #355) | 14 MB. Headless Chromium: WebGL2 ready in 0.90 s, 11.8 ms per update; WebGPU ready in 0.89 s, 11.3 ms per update. Pictures match the desktop. Palette drag, save, export and reopening a saved graph after a reload all work (the player's folder is OPFS) |
| Tests | 40 checks in 2 files (`gay-engine test weftwork`, 1.7 s): wiring by mouse, loops refused, frames moving their nodes, dropping into and out of frames, undo, delete, duplicate, frame, tidy, save, export, open, close asking first, and the export drawing exactly the editor's preview |

## What worked well

- **The ui prelude is enough for a real editor.** `ui-tree` with `"drag" true` onto a
  `ui-drop-zone` is the whole palette; `ui-number`, `ui-color` and `ui-text-field` are the
  inspector; `ui-context-menu` opened from game code (`ui-open-menu` with a point) is the
  canvas menu; `ui-modal` with a `"field"` is Rename and Save as; `ui-shortcuts` with the
  default table plus a few of the app's own is every key. `ui-over?` and `ui-claimed?`
  kept the canvas from reacting to clicks meant for widgets and popups.
- **Parent and child entities as the document model.** The scene prelude's functions
  took a bare `{"entities" {...}}` map (no spawned file, no physics), so frames got
  local positions, nesting, "keep where it is" attach and detach and whole-subtree
  deletes for free. About 15 lines of glue in `src/10-doc.ys`.
- **The undo history** stores only differences, so every drag, every knob turn (merged
  into one step per field with `"merge"`) and every wire is undoable over the whole
  document, and `undo-dirty?` drives the title's `*`, `ask-close` and the "Discard
  changes?" dialog.
- **`fs` and the YAML writer.** Saved graphs and exports are tidy, diffable YAML in the
  engine's one style, on the desktop and in the browser. `data/*.yaml` made the samples
  reach the browser with no code.
- **`group` with `scale` and `clip`** made the zoomable canvas: TTF text on nodes is
  rasterized at the real size, so it is sharp at 160% and readable at 40%.
- **`polyline`** draws the Bézier wires with clean joints, and `rects` with `colors` draws a
  48 x 48 preview in one command.
- **Test helpers.** `test-run` with mouse inputs drove the canvas (press on a port, drag,
  release on another port) the same way the window does, so the interactions are tested,
  not only the data functions.

## Friction

Severity as in Sprout's log: **high** blocks or badly slows an app of this kind,
**medium** costs real time or needs a workaround in every app, **low** is polish.

1. **A turn-based ui is one input behind** (medium)
   ([#477](https://github.com/Bogay/ysengine/issues/477)). The panels are built before
   this update's clicks change the document, and a `tick-rate: 0` game doesn't update
   again until the next input. After a drop, Undo or a right click, the inspector, the
   toolbar and a just-opened context menu were stale until the mouse moved. Weftwork
   switches to `{"tick-rate" 60}` after an update that changed anything and back to 0 on
   the first one that changed nothing (`settle` in `main.ys`). An effect for "one more
   update" (or `ui-end` asking for it) would make this automatic.
   **Fixed** (#571): `{"update-again" true}`, and `ui-end` asks for it after ui events.
   `settle` now asks for one more update instead of switching the tick rate.
2. **No way to hand the player a file or take one from them** (high for apps)
   ([#480](https://github.com/Bogay/ysengine/issues/480)). Exports go to `user://exports/`.
   On the desktop that is a hidden data folder in a bundle; in the browser it is OPFS,
   where the player can't reach it at all. The YAML panel's Copy button is the only way
   out in the browser. Save/open dialogs on the desktop and download/upload in the
   browser would make it a real tool.
   **Fixed** (#574): Export is `fs-save-as` (a dialog, or a download), Open file is
   `fs-open-file` (a dialog, or an upload), and Ctrl+V pastes a graph's YAML.
3. **Widgets can't sit on a zoomed canvas** (medium)
   ([#479](https://github.com/Bogay/ysengine/issues/479)). Scroll views move widgets by
   an offset but have no scale, so a node's settings can't be edited on the node; they
   are text on the node and fields in the inspector panel.
   **Fixed** (#575): the selected node's params are fields on the node, between
   `ui-transform-begin` and `-end`. About 30 lines; dragging a number on the node at 61%
   zoom moves it like the inspector's.
4. **No YAML text in YS** (medium)
   ([#478](https://github.com/Bogay/ysengine/issues/478)). The engine writes YAML files,
   but the YAML panel needs the text, so the app has its own ~60-line YAML writer that
   copies the engine's style. Pasting a graph from the clipboard isn't possible: there is
   no way to parse YAML text.
   **Fixed** (#539): `yaml/dump` replaced the 60-line writer and `yaml/load` reads a paste.
5. **Turn-based windows still draw every frame** (medium, known:
   [#471](https://github.com/Bogay/ysengine/issues/471), filed by another example the
   same day). Weftwork idles at 2.0-2.3 cores under lavapipe while it isn't updating at
   all; `games/delve` (also turn-based) and `games/pong` cost the same.
   **Fixed** (#571): idle, it now uses 0.1% of a core (10 s under Xvfb and lavapipe, engine
   c6fb48e).
6. **Heavy maths stays in YS** (medium, known: #101). The noise node is most of the cost
   of Bloom's preview (43 µs a sample). A native noise or a native "run this graph"
   plugin would be about a hundred times faster, but a game repository can't ship one:
   native plugins are crates inside the engine. The per-node cache brings an edit back
   to about 20 ms, which is fine for this app; a 128 x 128 preview would not be.
7. **A prefilled text field can't be typed over** (low)
   ([#481](https://github.com/Bogay/ysengine/issues/481)). Save as and Rename start with
   the current name, and typing appends to it; there is no select-all or cursor movement
   in `ui-text-field`.
8. **Small vectors cost about 4 KB** (low here, known: #429, #472). Each wire is a 25-point
   `polyline`, so a 16-wire graph builds 400 small vectors a frame. Not a problem at this
   size, but a 200-node graph would feel it.
9. **The web page asks for `game/scenes.json` and logs a 404** (low, not filed) when a
   game has no scenes: one red console error on every load.
10. **YAMLScript traps met again** (low, known: #357, #383, #415, #469). A call form
    whose arguments span several lines can't mix a block `fn [x]:` with plain arguments
    (YAML error), so those became named locals; infix inside call arguments needs its
    own parentheses (`vector(((p.0 - c.0) - k.x) / k.zoom ...)` put the `/` function
    into the vector, which only showed up as "expected a number, got function" two
    files away); `(min(a b))` calls the result; `": "` and a flow `{...}` can't appear on
    a code line; `find-index` and `min-by` take the collection first, unlike Clojure's
    `min-key`; the prelude has `emit` and `graph-path`, so a game's own `emit` warns
    about shadowing. `tools/ys_infix_check.py` caught the remaining infix cases.

## Scored against the readiness audit (v2)

| Audit item | Seen in Weftwork |
|---|---|
| Non-game apps | the ui prelude carries a complete editor; the gaps are about files and window behaviour (#477, #480, #471), not widgets |
| Speed on ysc | panels and canvas in 13 ms an update; evaluation 20-114 ms per change at 48 x 48, dominated by YS noise |
| Saves and files | `user://` and the YAML writer work the same on desktop and web; getting files out does not (#480) |
| Web export | WebGL2 and WebGPU both work, saves survive a reload |
| Tests | 40 checks, including mouse-driven canvas interactions |
| Known limits | no native code from a game repository (#101), no file dialogs (#480) |
