# Hollowpane: friction log

What building a portal puzzle game showed about GAY Engine's renderer, used the way an
outside developer would (the engine built from ysengine main at 49d53ca, which has the one
engine fix the game needed, #748). Same machine as the other examples: Linux x86_64 cloud
container, 4 cores, no GPU (lavapipe on the desktop, SwiftShader in Chromium).

The question the game answers: can a game draw views into other places (portals) with
the engine's parts today, after the render pipeline work (#738), without a scriptable
render pipeline? **Yes.** One fix was needed (1 below), and the rest are costs and
workarounds (2 to 6).

## Numbers

| What | Measured |
|---|---|
| Game size | 864 lines of YS in `main.ys` and `src/` (630 without comments and blank lines), 60 more in tests; 4 PNGs drawn by `tools/hollowpane_art.py` (16 KB); 10 sounds from the synth plugin |
| The autopilot's climb (all four floors, 3,600 updates) | 0.6 ms per update headless (release), view included, nearly all of it YS. With both panes in view two deep, the view holds the world's commands five times over |
| GPU, `shot` at 640 x 360 (lavapipe), the Loft with both panes in view | 16 ms a frame with views off (`T` to 0), 18 ms one deep, 21 ms two deep, 23 ms three deep |
| GPU, `shot --scale 2` (1280 x 720) | 60 ms a frame with views off, 146 ms two deep (179 ms before the game skipped views of panes the camera can't see and drew the deeper views at half size) |
| Browser, headless Chromium (offscreen, `tools/web_check.mjs --press v --ticks 300`) | ready 1.6 s on WebGL2, 1.5 s on WebGPU; 0.7 ms per update on both; WebGL2 and WebGPU draw identical pixels, and the frame matches the desktop's (the same view, a tick apart) |
| Web export (`bundle --web`) | 19 MB, 26 files |
| Tests | 11 checks in `tests/hollowpane.ys`: the pane mapping, setting panes on pale stone only, walking through, the counterweight on its plate, a fall flung out of a wall pane, and the autopilot climbing every floor |

## What worked well

- **A group drawn `into` an image is the right tool for a view.** It is the frame's size
  at the window's real resolution, drawn every frame, takes its own `camera3d` (with an
  `up`, so a view through a floor pane rolls the way it should) and its own lights, and
  a mesh can wear it as a `texture`. Two deep is two groups in a row, the second's
  pane wearing the first's image. `into: {size: 0.5}` made the deeper views cheaper
  with no visible loss.
- **`sample(xy / size)` on a mesh** lays the view over the screen exactly where the pane
  stands, so the room behind a pane lines up with the room in front of it at any angle
  (after #748).
- **Everything about going through is plain YS.** Mapping a point and a speed through a
  pair of panes is a handful of dot products; momentum through a floor pane, carrying the
  counterweight through, and the camera turning the way the pane leads needed nothing
  from the engine.
- WebGL2 and WebGPU draw the same pixels, views through panes included.

## Gaps

1. **Mesh shaders' `xy` bent on slanted surfaces** (fixed, ysengine #748). `xy` was
   worked out at each vertex and blended across the triangle, so a pane seen at a slant
   showed its view bent along the triangles' diagonal. Now it is the pixel's own place.

2. **No clip plane on `camera3d`** (an oblique near plane). The camera of a view through a
   pane stands behind the sister pane's wall, so anything between it and that wall must
   be left out of the view or it covers the opening. Hollowpane gets away with leaving
   out whole cells, because its walls are cell faces, and leaves the counterweight and
   the glasswright out of a view while their middles are behind the wall (so one
   half-way through the sister pane pops). A level with slopes, round rooms or props near
   a pane needs the engine to cut at a plane: `clip: [nx ny nz d]` on `camera3d` (or on
   the group), discarding pixels behind it, would do. Worth a small engine PR if a
   second game wants freer level shapes.

3. **A view through a pane costs a whole-frame scene pass, however small the pane.**
   At 1280 x 720 on lavapipe, two panes two deep take the frame from 60 ms to 146 ms. A
   group's `clip` can't be used to draw only the pane's part of the screen: with 3D
   inside, a clipped group gets its own viewport and aspect (a thumbnail), not a
   scissor. A `scissor: [x y w h]` on a group drawn `into` an image (or culling to the
   pane's part of the frustum) would cut the cost to the pane's share of the screen. On
   a real GPU this matters much less; on software renderers it decides the frame rate.

4. **An image drawn `into` is drawn even when nothing shows it.** The game has to decide
   itself which views are worth drawing (`pane-seen?` in `src/50-view.ys`: the pane
   faces the camera and a point of it is in a cone around the view). Fair enough for an
   engine that draws what it is told; noted because it is easy to miss.

5. **A shader that reads images by name can't draw meshes.** `image("name" uv)` works on
   2D shapes and posts only, so a pane wears its view as its `texture` and reads it with
   `sample`. That is enough for a plain window; a pane that mixes two images (its view
   and, say, a frost mask) would need it on meshes.

6. **A `canvas` was the first try, and the wrong one.** A canvas has a size in pixels,
   so a screen-sized view must guess the window's zoom (and a resizable window or a
   browser's device pixel ratio changes it). `into` replaced it; the docs could say,
   under Canvases, that a view of the scene the size of the screen is a group drawn
   `into` an image.

Not needed after all: a full scriptable render pipeline (option C of the render
pipeline scope), stencil buffers, or render-to-texture beyond what #738 added.
