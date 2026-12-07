# Quillmoot: friction log

What building Quillmoot showed about GAY Engine, used the way an outside developer would
(`gay-engine` and `gay-server` from `cargo install --git https://github.com/Bogay/ysengine --rev
f89daee ... --locked`, 0.2.0; nothing changed in the engine). It is the first app here that
isn't a game: a whiteboard for several people at once, on a shared board server (gay-server)
or in a live room (rollback netcode). Same machine as the others: Linux x86_64 cloud
container, 4 cores, no GPU (lavapipe), no sound card.

## Update, 2026-12-07: spectators, and the board as one picture

On Bogay/ysengine main at 8cdb7e4 (after 0.3.0):

- **Spectators** (#485 part 2, PRs #656 and #662): the home screen has **Watch**, which opens
  the lobby with rooms to watch and turns choosing one into `lobby-watch`; `--watch` works from
  the command line. Two small things came up. A room with open seats and a free one is listed
  only to join, even with `watch: true`, so Quillmoot's Watch lobby rewrites the screen's join
  into a watch (a `"watch"` choice on the ready-made screen for open rooms would make it
  simpler: Bogay/ysengine#689). And code that picks "my" desk with `net-me` gets 0 on a spectator, which would
  have made it act for player 0 (export on their Ctrl+E, `lobby-leave` on their Home);
  Quillmoot now asks `net-watching?` first. Checked with a relay and two desktops under Xvfb,
  joining through the lobby and through `--net ... --watch`: the spectator catches up, its
  state hash matches the player's, and it follows their strokes and pointer.
- **Canvases** (#409, PR #652): friction 7 is fixed. The paper, dots and finished items are
  one canvas the size of the window, shown as a sprite. A still board of 500 strokes: 8.7 ms
  of GPU a frame against 19.3 ms (11 frames of `shot --at ... --profile` on an idle tail of
  `quillmoot_demo.py --strokes 500`, the first of them redrawing the canvas); the YS side is
  the same, since `view` still lists every item for the canvas's hash. The canvas needs the
  paper colour as its background: on a clear canvas the marker's see-through ink came out
  greyer than when drawn straight on the paper. With it the shot is identical to main's to
  the pixel. PNG export is still out of reach: a canvas can't be read back or saved (Bogay/ysengine#688).

## Numbers

| What | Measured |
|---|---|
| Size | about 1,170 lines of YS for the app, 100 of tests; the server 144 lines of YS and 24 of SQL; 2.7 MB of assets (all but 1 KB is the CJK font) |
| Load to first frame, headless | 0.72 s, 250 MB peak RSS |
| Time per update | 0.8 ms headless drawing the gallery sketch (view included); 1.2 ms with 500 strokes on the board, 1.5 ms with 2,000 (`shot` of a recording that draws them, 489 MB peak) |
| Drawing a big board | 20 ms a frame for 500 strokes and 35 ms for 2,000 on lavapipe (`shot --profile`'s GPU line): every stroke is a polyline drawn again every frame, with nothing cached (friction 7) |
| Browser, home screen | loads in 0.82 s (WebGL2) and 0.74 s (WebGPU), 0.32 and 0.37 ms per update |
| Shared board, change to other client | 55 ms median, 71 ms worst, from one client's POST to the other's long poll answering, on one machine (30 tries); the server naps 150 ms between looks |
| Shared board, three windows under Xvfb | two drawing at once, a third joining late reads the whole log and shows the same board; pointers with names; undo of one person's stroke reaches all three |
| Shared board, browser | two headless Chromium pages on one board: strokes, a note and pointers on both |
| Rollback of 8 ticks | 2.2 ms (load 0.01, 8 x (advance 0.16 + snap 0.01), render 0.09) from `bench --rollback` on `bench.jsonl`, two players drawing at once; 11 ms on a recording where one player's pointer rests on the toolbar (friction 8) |
| Live room, two desktops through `serve --lag 60 --jitter 20` | both drawing, notes typed, no desync; same with a desktop and a browser page in one room |

## What worked well

- **An app is just a game with `resizable: true`.** `input.screen` drove the layout, the
  board fills any window, and nothing about the engine felt game-shaped once the canvas could
  resize. The ui kit's buttons and text fields made the toolbar and home screen quickly.
- **`polyline` with round joints and caps** draws pen strokes, marker strokes and shape
  outlines that look right, and a 32 px repeating sprite in the zoomed group makes the
  paper's dots for free (the first version built them as `rects` every frame: 0.65 ms of a
  1 ms update).
- **gay-server was a good fit for "a log everyone shares".** A long poll is one handler
  that asks for SQL, then `sleep(150)`, then asks again; `INSERT OR IGNORE` with a client's
  own change number makes resends harmless; `--db` tests even script the naps. 144 lines.
- **Rollback for an app.** Putting every player's desk in the state and stepping all of them
  was the whole live mode: a desktop and a browser player stayed in sync under lag, with
  undo, notes and in-progress strokes. `det-sin` built the oval ring once at load.
- **One board code path for all three modes.** The board is ops folded in order, which is
  what both the server's log and lockstep inputs give you.
- **Text**: Cubic 11 (CJK) worked for notes and the ui, `text-wrap` broke Chinese lines, and
  pasting Chinese into a note works (typing it doesn't, friction 5).
- **Recordings**: a Python script writes inputs that draw the gallery sketch, a crowded
  board for timing, and a two-player live room for `bench --rollback`.

## Friction

Severity as in Sprout's log.

1. **Rooms have fixed seats** (high for this app)
   ([#485](https://github.com/Bogay/ysengine/issues/485)). A live room starts when it is full,
   takes nobody after that, and ends for everyone when one person leaves. A whiteboard is
   people coming and going. Workaround: the shared board mode (gay-server) is the main way to
   collaborate, and the live room is "2 to 4 people, together, for a while".
   **Fixed** by open seats (#620): the live room is now `seats: open` with up to 8 people.
   Who sits down or stands up arrives in the input (`joined`/`left`), Home takes only you
   out (`lobby-leave`), and the room goes on. It took about 60 lines: a fresh desk per
   newcomer, an empty one per leaver, and a seated list instead of "every desk".
2. **Online saves never reach the disk** (high)
   ([#484](https://github.com/Bogay/ysengine/issues/484)). The live room meant to keep its
   board in a save slot when it ends: the effect is accepted and dropped (the online game's
   slots are in memory). `fs` and `http` are off online too
   ([#373](https://github.com/Bogay/ysengine/issues/373)), so nothing an online session makes
   can be kept. Workaround: the board goes to the clipboard as JSON, and Ctrl+V on any board
   adds it. Gloamwell's "save the online run, send it later" has the same problem.
   **Fixed** (#566): a `save` in an online game reaches each machine's own slots. Every
   machine keeps the board in its "live" slot a moment after a change and as someone leaves,
   and "Last live" on the home screen opens it as a board on this computer.
3. **No push from a server to a game** (medium)
   ([#248](https://github.com/Bogay/ysengine/issues/248)). gay-server can stream server-sent
   events, but the engine has only request and answer. Workaround: one long poll always out.
   It works (55 ms locally), but costs a request per change per client and a nap loop on the
   server, and a WebSocket or SSE effect would make it one line.
4. **A file the game wrote can't be handed to the player** (medium)
   ([#487](https://github.com/Bogay/ysengine/issues/487)). Export writes
   `user://exports/<board>.svg`, which in the browser is the page's private storage. It also
   copies the SVG to the clipboard (https pages only), which is the only way out there.
   **Fixed** (#574): Export is `fs-save-as`, a save dialog on the desktop and a download in
   the browser. A live room still only copies (no files online, #373).
5. **No IME** (high for notes in Chinese or Japanese)
   ([#413](https://github.com/Bogay/ysengine/issues/413)). Notes take typed Latin text and
   pasted text of any script; typing Chinese doesn't work on the desktop or in the browser.
6. **Names in rooms** (low) ([#486](https://github.com/Bogay/ysengine/issues/486)). The home
   screen asks for your name and the shared board shows it on your pointer, but in a live
   room without accounts everyone is "Player N".
   **Fixed** (#565): the name goes in the hello's meta (`--name`, or the lobby's `meta`
   option from the home screen's name), and `net-name` reads it. One catch, item 11.
7. **No cached drawing** (medium, [#409](https://github.com/Bogay/ysengine/issues/409)). Every
   stroke is sent and drawn every frame: 35 ms a frame for 2,000 strokes on lavapipe. A
   canvas texture that keeps finished strokes (redrawn from state when they change) would
   make a big board cost one sprite. The same gap means no PNG export from inside the app
   (SVG is written by hand instead).
8. **ui widgets add up under rollback** (low). Each button costs about 20 µs a tick, and the
   toolbar has about 30, so a desk that runs it costs 0.6 ms, and a rollback runs every
   player's desk up to 8 times. Workaround: a desk runs its toolbar only while its pointer is
   on a bar or a button goes down or up (2.2 ms per 8-tick rollback instead of 11).
9. **YS traps** (medium) ([#357](https://github.com/Bogay/ysengine/issues/357)), new ones:
   - `(wheel != 0)` is true for the `0.0` a real window sends, so the board zoomed out every
     frame in a window, while `shot` on a recording with integer zeros was fine. `zero?` it
     is. The same check on a drag's offset made every click a move.
   - `x =: cond:` (a block as a binding's value) is a parse error; a helper defn it is.
   - `KINDS =: ['add' 'del']` is YAML, not YS: it needs `=::` and commas.
   - `clojure.string/trim` is "unknown symbol: clojure"; it is `clojure::string/trim`.
     `split-lines` needs the prefix too, `ceil` doesn't exist (`clojure::math/ceil`).
   - `(x1 - x0 + 1)` mixes operators and calls `x1`.
   - A string with `": "` in it (`"Typing a note: Esc..."`) breaks the line.
10. **Small things** (low): the web export's console shows a 404 for `game/scenes.json` in a
    game with no scenes; a whole board read at once could pass the 1 MB answer limit, so the
    server pages its log (200 ops at a time).
11. **Fixed by #635.** **A mid-game sit-down could lose its `joined`** (medium)
    ([#638](https://github.com/Bogay/ysengine/issues/638)). In a rollback open room, the
    machine already in the room saw the newcomer's `joined` once, and then a resim ran that
    tick without it; the newcomer's catch-up never saw it at all. Both machines agreed, so
    the desync check stayed quiet, but the newcomer's name was lost. The workaround (a seat
    that shows up in `players` got a desk without its `joined`) is gone: with the fix, Ann
    and Bo both give Bo's seat the desk `p1t354` named "Bo" on the tick he sits down, and
    neither reverts it.

## Scored against the readiness audit (v2)

| Audit item | Seen in Quillmoot |
|---|---|
| 3 Memory limit | not hit; 489 MB peak with 2,000 strokes |
| 7 Relay limits | not hit (local relay with lag) |
| 9 CJK text | wraps and draws; typing it needs an IME (#413) |
| Known limits | rollback of 8 ticks at 2.2 ms, inside the 9 ms the docs give, as long as the ui only runs when needed |
