# Weftwork

An original node editor for woven patterns, made with GAY Engine to see how it does as an
application rather than a game. Each node makes or changes a field of numbers or colours
over a square: UV coordinates, stripes, checks, rings, noise, sine waves, gradients,
mixes. Wires carry the fields from node to node, every node shows a small picture of what
it makes, and the Output node's colour is the pattern in the big preview. Frames group
nodes and move them together. Graphs are saved as YAML, and Export writes the pattern
alone, in the order it runs, for any game that carries the `weft` plugin.

| | |
|---|---|
| Add a node | drag it from the palette onto the canvas, double click it, or right click the canvas |
| Wire | drag from an output port (right) to an input port (left); drag a wired input away to unplug it |
| Select | click, shift or ctrl click, or drag a box on the empty canvas |
| Move | drag a node, or a frame by its title bar (what is in it comes along) |
| Frames | drop nodes on a frame to put them in it, drag them out to take them out; Ctrl+G frames the selection; drag the corner to resize |
| View | wheel zooms at the mouse, middle drag or Space + drag pans, F fits the graph |
| Edit | the Inspector on the right edits the selected node's settings and unwired inputs |
| Undo | Ctrl+Z, Ctrl+Shift+Z or Ctrl+Y, and the toolbar |
| Other keys | Ctrl+D duplicate, Delete, F2 rename, L tidy (the selected frame, or everything), Esc clears the selection |
| Files | Ctrl+N new, Ctrl+S save, Ctrl+Shift+S save as, Ctrl+O open a graph file of yours, Ctrl+V paste one (the YAML panel's Copy gives one), Ctrl+E export, and the Files tab |
| Params on the node | select a node: its params are fields on the node itself, at the canvas's zoom; the inspector has the same fields |

Two samples open from the Files tab: **Tartan** (two frames, the warp and the weft, under
a twill) and **Bloom** (noise bends a set of rings; a frame inside a frame makes a petal
mask from polar coordinates). Saving a sample makes your own copy.

## Sharing

**Share** in the toolbar saves the graph as a `.gay` file that you can send to anyone, with its name, the
name you want to be known by and what others may do with it. You choose that last one yourself the
first time. **Open a file** in the same dialog shows somebody else's graph before it opens: its
pattern, who it says it is by, what they allow and what it was made from. A graph that you opened and
didn't change goes on as the file it came in; once you change it, your file says whose it was made from.

When Weftwork is started with a server for links, Share also has **Get a link**. The graph goes to that
server, and whoever has the link can open it, by pasting it with Ctrl+V or from the button on its page.
There is no account to make. Share keeps the links you made, where you copy one again or delete it.

```bash
# in the engine's repository: the server, on this computer
ADMIN_KEY=choose-a-long-one gay-server run examples/server/creation-links
gay run weftwork --server creation-links=http://127.0.0.1:7882
```

## How it is made

- **The weft plugin** (`plugins/weft/05-weft.ys`, with a `plugin.yaml`): the node types,
  their ports and settings, a topological sort that finds loops, and the evaluator. A
  node works on a whole field at once (a number, or a vector with one number per sample;
  a colour is three of them), so a constant costs nothing and a node costs at most one
  call per sample. `weft-run-cached` reuses the outputs of nodes that haven't changed:
  each node's key is its type, settings and the keys of what feeds it, so turning a knob
  near the output doesn't run the noise again. `weft-pixels` and `weft-draw` turn the
  output into one `rects` command.
- **The document** (`src/10-doc.ys`): nodes and frames are **scene entities**, so the
  scene prelude's parent and child functions do the frame work: a node's `pos` is local
  to its frame, `scene-world-all` places everything, `scene-attach`/`scene-detach` move a
  node in or out of a frame without it jumping, `scene-descendants` gives what a frame
  takes along when it is deleted or duplicated. Frames nest. Wires are a list of
  `{"from" "n1.u" "to" "n3.a"}`; connecting a wire that would make a loop is refused.
- **The canvas** (`src/20-canvas.ys`): a camera (pan, zoom at the mouse), hit tests for
  ports, nodes and frame title bars, and the drags: move (snapped to 8 px, one undo step
  per drag), wire, box select, resize, pan. Wires are cubic Béziers drawn as `polyline`s,
  coloured by what they carry. The canvas is a `group` with `scale` and `clip`, so text
  (Outfit, a TTF) stays sharp at any zoom.
- **The panels** (`src/30-panels.ys`): the ui prelude end to end: `ui-split` panes,
  `ui-tabs`, a `ui-tree` palette that drags onto a `ui-drop-zone`, a `ui-list` of files,
  an inspector of `ui-number`, `ui-color` and `ui-text-field`, a `ui-dropdown`,
  `ui-toggle`s, a read-only `ui-text-area` with the YAML (JetBrains Mono), a context
  menu, modal dialogs, tooltips, toasts and a status bar. Undo is the prelude's
  `undo-` history over the whole document.
- **Editing** (`src/40-edit.ys`): add, duplicate (with the wires between the copies),
  delete, frame the selection, remove a frame and keep its nodes, fit a frame, and
  **Tidy**: a layered layout where each frame is laid out inside first and then moves as
  one block, so frames never overlap.
- **Files** (`src/50-files.ys`): the samples are `data/sample-*.yaml`, so they reach `init`
  in `env.data` on the desktop and in the browser alike. Graphs go to `user://graphs/`
  (`fs-write-yaml`). Export saves the pattern where the player chooses (`fs-save-as`: a save
  dialog on the desktop, a download in the browser), and Open file takes any graph file
  of theirs (`fs-open-file`: an open dialog, or an upload). Unsaved changes ask before
  New, Open, Paste and closing the window (`ask-close`).
- **A shared graph is a creation** (`src/60-share.ys`), the engine's `creation` plugin with the graph's YAML
  in it. A stranger's graph is checked node by node (`sound-doc`) before the editor sees it, and one with
  more noise than the app can draw is refused (`too-noisy?`).
- **Links** (`src/70-link.ys`) are the engine's `creation-links` plugin: the same file, sent to a server. The
  key that deletes a link is made and kept by the engine, and the app never sees it.
- **Widgets on the canvas.** The selected node's params are `ui-number`s and `ui-color`s
  between `ui-transform-begin` and `-end` with the canvas's pan, zoom and clip, so they
  are laid out in graph space, draw with the zoom and take the mouse mapped back.
- **A turn-based window.** `tick-rate: 0` with `wake: [mouse-move]`: the app updates only
  on input, and draws nothing while idle. Because the panels are built before the clicks
  change the document, an update that changed something asks for one more
  (`{"update-again" true}`, `settle` in `main.ys`; the ui prelude does the same after its
  own events).
- **The YAML panel** is `yaml/dump`, so it shows exactly what Save and Export write, and
  `yaml/load` reads a pasted graph back.

## Using an exported pattern in a game

Copy `plugins/weft/` into the game's `plugins/` and the exported file into its `data/`:

```yaml
# main.ys
defn init(env):
  pat =: get(env.data "tartan")                 # data/tartan.yaml, from Export
  =>: hash-map("tile" weft-draw(weft-pixels(pat 32) 32 [0 0 64 64]))

defn view(s):
  =>: vector(hash-map("group" vector(s.tile) "x" 100 "y" 80))
```

`tests/weftwork.ys` checks that the exported pattern, run by the plugin, draws exactly the
editor's preview.

## Running and checking

```bash
gay run weftwork          # the app (saves go to weftwork/user/)
gay test weftwork         # its tests
gay shot weftwork --out out/weftwork.png --ticks 2
# the web export, from an engine checkout after scripts/build-web.sh (#355)
gay bundle ../gay-engine-examples/weftwork --web --out ../gay-engine-examples/out/web
```

Assets: the Outfit font (`assets/outfit.ttf`, SIL Open Font License, `outfit-OFL.txt`) and
JetBrains Mono (`assets/mono.ttf`, SIL Open Font License, `mono-LICENSE.txt`), both copied from the
engine's editor; the icon is drawn by `python3 tools/weftwork_icon.py weftwork`. The node
set, the samples and the name are this app's own.
