# Hollowpane

A first-person puzzle game made with GAY Engine to find out what views into other places
(portals) need from its renderer. A glasswright's tower: two sister panes, **rose** and
**jade**, take to pale stone, and whatever goes into one comes out of the other, turned
the way the panes are turned. Climb four floors.

| | |
|---|---|
| Walk | W A S D, left stick |
| Look | the mouse (click the game to lock the pointer), arrows, right stick |
| Set the rose pane | left click, J, pad LT |
| Set the jade pane | right click, K, pad RT |
| Jump | space, pad A |
| Pick up / put down the counterweight | E or F, pad X |
| Start the floor again | R |
| How deep the views through panes go (0 to 3) | T |
| The autopilot solves this floor | V |
| Back to the title | Esc |

On the title, Enter (or a click) starts the first floor, 1 to 4 start a later one, and
**V watches the autopilot** climb every floor by itself, through the same controls a
player uses. The demo, the tests and the numbers in [FRICTION.md](FRICTION.md) all use it.

The floors: **The Sill** (one pane is set for you across a gap; set the other and walk
through), **The Loft** (one pane up high, one down low), **The Counterweight** (bring the
counterweight down from the loft to the plate that opens the shutter) and **The Plunge**
(fall into a floor pane and fly out of a wall pane at the same speed, over a gap no one
could jump).

## How it is made

- **Floors are text** (`src/10-levels.ys`): layers of rows of cells, every cell 2 x 2 x 2
  world units. `#` is dark iron, `o` pale stone (panes take to it), `D` a shutter.
  The exposed cells are drawn as a few `meshes` batches of `cube`, one per kind.
- **A pane** sits on one face of a solid cell: the cell, `n` (the way the face looks)
  and `up`. Going through it maps a point's and a speed's parts along the pane's right,
  up and normal to the sister's -right, up and -normal (`src/30-panes.ys`). A body walks
  into a pane's cell only while it fits the face, so the wall stays solid around it.
- **The view through a pane** is a `group` drawn `into` an image (`src/50-view.ys`): the
  whole world again, from the camera carried through the pair, leaving out every cell
  behind the sister's wall (they line up with cell faces, so this is exact for the
  level; the counterweight and the glasswright are left out by their middles). The pane
  is a `plane` mesh with a `defshader` that reads the image at the pixel's own place on
  the screen, `sample(xy / size)`, so the view lines up with the room behind the pane.
  Inside a view, the pane shows a view one step deeper (at half size), two deep by
  default; the deepest shows the pane's colour. Views are only drawn for panes the
  camera could see.
- Everything is plain YS: walking, falling and landing against the grid, grid rays for
  setting panes, carrying, plates and shutters. Images come from
  `tools/hollowpane_art.py`, the sounds from the synth plugin at start, the font is
  Outfit (OFL, `assets/outfit-OFL.txt`).

## Checking it

```bash
gay-engine test hollowpane          # panes, going through, plates, the autopilot's climb
gay-engine script tools/make_input.ys /tmp/demo.jsonl "1 v" "3600"
gay-engine shot hollowpane --input /tmp/demo.jsonl --at 88,300,1500 --out /tmp/h.png
```

The game needs the engine from ysengine #748 on (mesh shaders' `xy` is the pixel's own
place; before it, a pane seen at a slant shows its view bent along the triangles).
