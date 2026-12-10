# Shoalglass

An original desktop puzzle made with GAY Engine, played across several windows. Glowing fish
hatch in a spring and swim for the moonwell, but a fish can only swim in water, and the water
is in windows. Drag the see-through pond windows into a path from the spring to the well: a
fish crosses from one pond to the next only where their windows overlap. Ponds slowly dry up
and shrink, so stir them to fill them again. In later levels, herons in windows of their own
walk across the desktop and eat any fish under their beak.

| | |
|---|---|
| Drag a pond | left button |
| Stir the pond under the mouse | right button, or S |
| Start the level again | R |
| Pick a level | 1, 2, 3 |
| The next level, once the shoal is home | Enter or N |
| Quit | Escape |

Get enough fish home (the dots on the panel: gold are home, red were lost) to win a level.

## Where it plays

- **On a desktop** (Windows, macOS, Linux on X11 or XWayland): every pond, the spring, the
  well and each heron is a window of its own, see-through and without a frame. The main window
  is a small panel at the top of the play area, which is the middle of the primary monitor. The
  config's `window-moves: true` makes the game run through XWayland on a Wayland desktop, so
  it can place its windows.
- **In a browser** the windows are popups when the browser allows them, and otherwise frames
  on the page that drag the same way (`?windows=desk` or `?windows=popup` picks one).
- **Where windows can't be placed** (`gay-engine shot`, a Wayland session without XWayland,
  Steam Deck game mode) the main window draws the whole desk, and the ponds are dragged inside
  it. The levels, the fish and the herons are the same.

## How it is made

- **Boxes on a desktop** (`src/10-desk.ys`). Every window is a box `x y w h` in desktop
  pixels. With windows, the ponds, spring and well take their places from `input.windows`
  each update (the player drags them; the engine's `window-drag` effect starts the drag), the
  herons are where the game puts them, and a window the player closes opens again. Without
  windows, the game moves the boxes itself. Everything else only sees boxes, so both ways
  play the same.
- **The way to the well.** The water in a box is its inside, less a rim. Each update the game
  counts crossings from every wet box to the moonwell (boxes whose water overlaps are one
  crossing apart), and a fish heads for the middle of the water its box shares with the next
  box on the way. A fish never moves out of water: it slides along the edge or turns back.
  With no way on, it idles in its pond.
- **Drying.** A pond loses water at the level's rate and shrinks with it, from a third of its
  size to all of it, and the game resizes its window. A fish left outside water as a pond
  shrinks goes back into it, unless the pond has dried up. Stirring a pond fills it a third
  of the way.
- **Herons** walk their paths at a steady pace in always-on-top, click-through windows, so
  ponds under them can still be dragged. One eats a fish within reach of its beak, then rests.
- **Drawing** (`src/50-view.ys`). Each window shows a canvas of its own size, with the desk
  drawn in a group moved so the window's corner is at 0 0, so a fish in the overlap of two
  windows shows in both. Without windows, the same drawing is cut to each box.

## Running it

```bash
gay-engine run shoalglass
gay-engine test shoalglass
```

The tests play the first level along a line of ponds to a win, dry and stir ponds, let a heron
eat, and fake the windows in the input as the engine reports them (opening, dragging, a
closed window opening again, a press on a pond starting a drag).

Built with the engine from ysengine main at 1a23b71 plus the browser fixes in ysengine #762
(see [FRICTION.md](FRICTION.md)). The font is Outfit (SIL Open Font License, `assets/outfit-OFL.txt`).
