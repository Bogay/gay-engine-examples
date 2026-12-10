# Quillmoot

A whiteboard for several people at once, made with GAY Engine as a readiness test for apps
that aren't games. Draw with a pen or a marker, add boxes, ovals, arrows and sticky notes,
select and move things, pan and zoom, undo and redo, and export the board as SVG. Every
person's pointer shows on everyone else's screen with their name.

There are three ways to open a board:

| | Where it lives | Who can join |
|---|---|---|
| **On this computer** | `user://boards/<name>.json`, saved a moment after each change | you |
| **Shared board** | the board server, `../quillmoot-server` (a gay-server app) | anyone who opens the same name, whenever they like; it stays there |
| **Live room** | a room on a relay (`gay-engine serve`), by rollback netcode | up to 8 people, coming and going while it runs; every stroke shows as it is drawn; up to 32 more can **watch** without drawing |

## Controls

| | |
|---|---|
| Pen, Marker, Eraser | P, M, E |
| Box, Oval, Arrow | R, O, A |
| Note | N, then click and type (Esc or Ctrl+Enter finishes it; double-click a note to edit it) |
| Select | V: click or drag a box around things, drag them to move, Delete removes, Ctrl+A selects all |
| Pan | H, or hold Space, the middle or the right button with any tool |
| Zoom | the wheel, around the pointer; 0 goes back to the start |
| Ink and size | 1 to 8, `[` and `]`, or the swatches on the left |
| Undo, redo | Ctrl+Z, Ctrl+Y (or Ctrl+Shift+Z) |
| Export | Ctrl+E or the Export button: an SVG, saved where you choose (downloaded in the browser), and on the clipboard; in a live room only the clipboard |
| Copy and paste a board | Ctrl+C copies the board as JSON; Ctrl+V on another board adds it |

Undo is your own: it takes back the last thing you did, even if someone else drew since.

## Running it

```bash
cargo install --git https://github.com/Bogay/ysengine --rev c455c85 gay-engine gay-server --locked

gay-engine run quillmoot                       # boards on this computer
gay-server run quillmoot-server                # shared boards: http://127.0.0.1:8790
gay-engine run quillmoot                       # ...then "Open shared board", in as many windows as you like

gay-engine serve                               # a relay on port 7878, for live rooms
gay-engine run quillmoot --relay ws://HOST:7878           # "Live room", then a room in the lobby
gay-engine run quillmoot --net ws://HOST:7878/my-room --name Ann  # or straight into a room
gay-engine run quillmoot --net ws://HOST:7878/my-room --watch     # watch a room without a seat

gay-engine test quillmoot                      # 35 checks
gay-server test quillmoot-server --db          # the server's 16 checks
```

The window can be resized; the board fills it. The web export works the same way (WebGL2 or
WebGPU): shared boards reach the server from the page (the server allows any origin), and
`play.html?net=ws://HOST:7878/room` joins a live room, with desktop and browser players in
the same room.

## How it works

- **A board is a list of ops** (`src/10-board.ys`): add an item, delete items, move items,
  edit a note's text. Each item gets its box and its draw command once, when it goes on the
  board, so `view` only collects them. Each op knows how to undo itself (`undo-ops`).
- **A desk is one person** (`src/20-desk.ys`): their tool, ink, view, what they are dragging,
  their selection and their undo history. `desk-step` turns an input into ops.
- **Shared boards** (`src/40-sync.ys`, `../quillmoot-server`): the server keeps every op in
  one order and never looks inside them. A client shows the ops the server has confirmed plus
  its own that it hasn't heard back yet, so drawing never waits for the network; when the
  server's order comes back, every client folds the same ops and gets the same board. One
  long poll is always out (the server answers as soon as there is a change or someone else's
  pointer moved), ops go up in batches, and the pointer at most 10 times a second. A new or
  late client reads the whole log, 200 ops a page.
- **Live rooms**: every player's desk is in the state and every machine steps all of them on
  that player's input, so the rooms need nothing else: rollback, the desync check and
  recordings come with it. Ovals use `det-sin`/`det-cos` so desktop and browser players
  compute the same numbers. The room has open seats (`seats: open`, `max-players: 8`): it
  starts with whoever is there, and `joined`/`left` in the input give a newcomer a fresh desk
  under their name (`net-roster`, `net-name`) and clear the desk of someone who leaves.
  Home takes only you out (`lobby-leave`). Every machine keeps the board in its own "live"
  save slot a moment after a change and as someone leaves, and the home screen's
  "Last live" button opens that board on this computer.
- **Watching a live room**: the home screen's **Watch** opens the same lobby, listing every
  room, and choosing one watches it as a spectator (`lobby-watch`; `--watch` from the command
  line). A spectator runs the room's game like the players, catching up from the start, but
  has no seat: no desk of its own, no exports, nothing it presses reaches anyone. Its view
  follows whoever drew last, with their pointer, and Esc goes back to the lobby. The players
  never hear of spectators.
- **The board is one picture** (`src/60-view.ys`): the paper, its dots and every finished
  item are drawn into a `canvas` the size of the window, through the desk's camera, and shown
  as one sprite; what is being drawn, moved or typed right now, the selection and the
  pointers go over it. The engine draws the canvas again only when its commands change (an
  item comes or goes, the view pans or zooms), so a still board of 500 strokes takes 8.7 ms
  of GPU a frame instead of 19 (lavapipe), and drawing a stroke over it doesn't redraw the
  rest.

## Files

- `main.ys`: config and the three scenes
- `src/10-board.ys` the board and its ops, `20-desk.ys` the tools and toolbar,
  `40-sync.ys` the shared board's client, `50-files.ys` saving and SVG, `60-view.ys` drawing,
  `70-home.ys` the home screen, the lobby and the three modes
- `tests/quillmoot.ys`: the ops, the tools, two clients of a shared board, two machines of
  a live room
- `demo.jsonl`: the gallery's sketch, `bench.jsonl`: two players drawing at once (for
  `bench --rollback`); both from `gay-engine script tools/quillmoot_demo.ys`
- `assets/cubic.ttf`: [Cubic 11](https://github.com/ACh-K/Cubic-11), an OFL pixel font with
  Chinese characters (`assets/cubic-OFL.txt`), for the toolbar and the notes. `dot.png` and
  `icon.png` come from `python3 tools/quillmoot_art.py quillmoot`.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
