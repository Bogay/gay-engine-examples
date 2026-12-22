# Hollowpane

A first-person puzzle game made with GAY Engine. A glasswright's tower: two sister panes,
**rose** and **jade**, take to pale stone, and whatever goes into one comes out of the other,
turned the way the panes are turned. Climb twelve floors to the lantern room.

| | |
|---|---|
| Walk | W A S D, left stick |
| Look | the mouse (click the game to lock the pointer), arrows, right stick |
| Set the rose pane | left click, J, pad LT |
| Set the jade pane | right click, K, pad RT |
| Jump | space, pad A |
| Pick up, put down, turn a mirror, pull a lever | E or F, pad X |
| Start the floor again | R |
| How deep the views through panes go (0 to 3) | T |
| The autopilot solves this floor | V |
| Back to the title | Esc |

On the title, up and down pick any floor you have reached (kept in the save slot), Enter or a
click starts it, and **V watches the autopilot** climb all twelve by itself, through the same
controls a player uses. The demo, the tests and the numbers in [FRICTION.md](FRICTION.md) all
use it.

| Floor | What is new on it |
|---|---|
| 1 The Sill, 2 Sister Panes, 3 Pale Stone | walking, the panes, setting them yourself |
| 4 The Plunge | fall into a floor pane and fly out of a wall pane at the same speed |
| 5 The Counterweight, 6 Through the Wall | a weight on a plate holds a shutter open; what you carry goes through too |
| 7 The Gantry | a moving platform over molten glass |
| 8 The Wardens | lamp wardens that burn whoever they see ahead |
| 9 Daylight | a beam, a mirror you turn, and light through panes |
| 10 The Relay | a lever moves the lamp cord from one shutter to another |
| 11 The Patrol | a warden riding a gantry, turning at each end |
| 12 The Lantern Room | light and weight together |

## How it is made

- **A floor is a scene file** (`scenes/floor01.yaml` and on) made to be edited in the scene
  editor: `gay edit hollowpane` opens the floor and Play starts on it. Everything in a floor is
  one of the 17 prefabs in `prefabs/`: walls, plates, shutters, wardens and so on.
- **What things do is scripts** (`src/20-scripts.ys`, `defscript`). Who hears whom is in the
  scene file: a shutter `listens` to a plate, a catcher or a relay lamp, and none of those know
  about it. The last floor's relay hears two things under other names (`{from: plate1, as:
  feed}`), and the lever's relay calls `listen` and `unlisten` while the game runs. A gantry
  tells what rides on it when it turns (`to: "*"`), and a warden kicks what carries it
  (`to: ".."`).
- **One tick is a pipeline** (`src/40-play.ys`, `tick-run`): look, scripts, events, tweens (a
  shutter's easing), light, hands, loose weights, walking. Bodies are the engine's 3D physics.
- **Going through** maps a point's and a speed's parts along one pane's right, up and normal to
  the sister's -right, up and -normal (`src/30-panes.ys`). In a pane's frame the game moves the
  glasswright itself, since the slab behind is solid to the engine, and crosses a hand's breadth
  before the glass, so nothing jumps on the screen. After a floor pane the eyes ease upright.
- **The view through a pane** (`src/50-view.ys`) is a `group` drawn `into` an image: the same
  world commands from the camera carried through the pair. `clip` on that camera cuts off what
  is behind the sister pane, and `scissor` on the group draws only the pane's part of the
  screen. The pane is a mesh whose shader reads the image at `xy / size`. A pane inside a view
  shows a view one deeper, two deep by default.
- **Beams** (`src/35-light.ys`) run to the first solid thing, bend off mirrors and go through
  panes. Each mirror keeps some of the light, so the strength is handed along what the beam
  meets with `scene-scan`.
- The bursts are effect files (`vfx/`, `particles/`), the images come from
  `tools/hollowpane_art.py`, the sounds from the synth plugin at start, and the font is Outfit
  (OFL, `assets/outfit-OFL.txt`).

The floors with gantries, wardens and beams grew out of ssstand's portals sample for the
engine (ysengine #917).

## Checking it

```bash
gay test hollowpane          # panes, weights, light, wardens, the save, the climb of all twelve
gay script tools/make_input.ys /tmp/demo.jsonl "1 v" "8500"
gay shot hollowpane --input /tmp/demo.jsonl --at 240,1232,3570 --out /tmp/h.png
```

The game needs an engine from ysengine main at #1100 or later: `clip` on `camera3d` and `scissor` on groups.
