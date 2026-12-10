# Shoalglass: friction log

What building a game across several windows showed about GAY Engine, used the way an outside
developer would: the engine is ysengine main at 1a23b71, which has the multi-window work in
#758 to #761. Same machine as the other examples: a Linux x86_64 cloud container with 4 cores,
no GPU (lavapipe on the desktop, SwiftShader in Chromium), and Xvfb with openbox and xcompmgr
for real windows.

The question the game answers: can a game treat the desktop as its board, with windows that the
player drags, windows that the game moves and resizes, see-through and borderless windows, and
the same game in a browser and in one window? **Yes.** It needs the window effects, the
`windows` package and about 100 lines of the game's own. Building it found three browser bugs,
all fixed in ysengine #762 (1 to 3 below).

## Numbers

| What | Measured |
|---|---|
| Game size | 691 lines of YS in `main.ys` and `src/` (484 without comments and blank lines), 88 in tests; no images or sound files (synth sounds, the Outfit font) |
| Windows | level 1: 6 (panel, spring, well, 3 ponds); level 3: 10 (5 ponds, 2 herons) |
| Headless, all in one window (1,200 updates of level 1) | 0.8 ms per update, view included |
| Desktop under Xvfb + openbox + xcompmgr | all windows open see-through and borderless; a pond dragged with xdotool by (200, 80) moved by exactly that, and the game read the new place; herons move every frame |
| Browser, headless Chromium (`tools/web_check.mjs --ticks 1200`) | ready 1.4 s on WebGL2, 1.2 s on WebGPU; 1.5 ms per update on WebGL2, 1.7 ms on WebGPU |
| Browser desk (`?windows=desk`) | five frames; a frame dragged by (100, 50) moved by exactly that, in the game's state too |
| Web export (`bundle --web`) | 19 MB, 43 files |
| Tests | 17 checks in `tests/shoalglass.ys`: laying out a level, the way to the well, a line of ponds leading the shoal home (with stirring), drying and stirring, herons walking and eating, and faked window input (opening, looks, dragging, a closed pond opening again, a press starting a drag) |

## What worked well

- **Windows are only data.** `input.windows` says where each window is, and `window` effects
  say where it should be. With that, the game is boxes on a desktop. The same boxes come from
  the input (real windows) or from the game's own drag code (one window), so every rule of the
  game (water, crossings, drying, herons) is written once and tested without a window
  manager.
- **The `windows` package** has the box helpers the game needs: `window-overlap` finds the
  crossings, `window-contains?` finds the water, `window-mouse` and `window-under-mouse` find
  the mouse, and `window-open` / `window-set` / `window-place` / `window-shut` make the
  effects.
- **`window-drag`** makes a borderless window draggable in one effect, on the desktop and on
  the browser desk.
- **A canvas per window** is the right model. Each window draws its canvas, and that canvas is
  the whole desk in a group moved by the window's corner. A fish in the overlap of two windows
  shows in both, and there is nothing to stitch together.
- **Faking windows in tests.** `test-step(s {"windows" ... "window-moves" true})` drives the
  windowed mode, so the tests cover what the game asks of the windows.

## Friction

1. **Faint see-through colours turned white** (ysengine #762). A 10% cyan glow around each
   pond read back as `255,255,255,28`: unpremultiply divided the sRGB-encoded bytes by alpha.
   It made a white haze around every frame on the browser desk, and in see-through shots. It
   now divides in linear light.
2. **A still canvas lost its text in the browser** (#762). The moonwell's label never showed,
   while the spring's did. The well's canvas was drawn once, before the Outfit font arrived,
   and a canvas whose commands don't change is never drawn again. The spring's canvas is
   redrawn every frame as fish swim in it. The renderer now redraws canvases when a file
   arrives.
3. **Dark bands where frames overlap** (#762). The engine pages' CSS makes every `canvas`
   black, so a see-through frame showed black through its clear parts. The desk now styles its
   own canvases.
4. **The browser's main window can't be placed.** In the browser, `window` with `id: main`
   only sets the page's title, by design: the page lays out its canvas. The game can't tell
   it is in a browser, so it still asks for the panel's place and size, and the page logs
   once that it can't. That is harmless, so not filed.
5. **Places come back a frame later.** A window the game moves or resizes shows its new box
   in the next update's input. So the game keeps the herons' places and the ponds' sizes in
   its own state, and takes only the ponds' places from the input, since the player moves
   those. That is the documented model (docs/packages/windows.md), but it took a moment to
   see which side owns what.
6. **YS: `[110 110]` in a `=::` data block is one string.** YAML flow lists need commas there.
   The error, "expected a number, got nil", came from far away in `place-at`. Also, a game
   function named `emit` shadows the prelude's (lint caught it). `vec(map ...)` → `mapv` and
   `': '` inside strings were caught by lint as well.
7. **Testing real windows needs a window manager.** Under bare Xvfb there are no frames and
   no compositor, so see-through windows can't be checked. openbox plus xcompmgr makes the
   check real. That is a container note, not an engine gap.

## Workarounds in the game

- Stirring is on the right button (or S). The left button starts a `window-drag`, which hands
  the drag to the window manager, so a press can't also be a stir.
- `src/10-desk.ys` `sync-boxes` opens a closed pond, spring or well again (the player can
  close a borderless window with the keyboard).
