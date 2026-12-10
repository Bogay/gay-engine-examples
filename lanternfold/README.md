# Lanternfold

A short first-person walk in curved space, made with GAY Engine to find what a
non-Euclidean game needs from it. A lamplighter does the round of a town square paved with
pentagons, four meeting at every corner. Flat ground can't hold that (four pentagon corners
add up to 432 degrees), but a hyperbolic floor can, so the square is hyperbolic. Walk ahead
and the paving spreads out round you faster than it could on flat ground. Walk a loop of
equal sides and right-angle turns and you don't come back where you started. Rise over the
square and all of it, endless as it is, fits in a disc below you. Light the nine lanterns.

| | |
|---|---|
| Walk | W A S D, the arrows, left stick |
| Turn | Q and E, left and right, right stick, or drag with the mouse |
| Look over the square | V or pad Y (again to come back down) |

The map in the corner is the floor round you in the Poincare disk, facing up. Straight
paths are arcs there, and the tiles shrink towards the rim though each is the same size.

## How it is drawn

The engine's camera is an ordinary perspective camera, and its meshes live in flat space.
Two things bend them into hyperbolic space:

- **The meshes don't hold world positions.** Each tile is made once with `mesh-make` in its
  own frame: x and z are a point's Klein coordinates on the floor, and y is a height above
  the floor (`src/30-meshes.ys`). Each tile also has a Lorentz matrix that places it in the
  town (`src/20-town.ys`).
- **A mesh shader with a vertex part** (`defshader-vertex`, new in ysengine #749) moves every
  vertex: it lifts the point onto the hyperboloid, applies the tile's matrix and then the
  camera's, and returns its Klein coordinates (`src/40-shaders.ys`). The camera sits at the
  middle of the Klein ball. Every straight path from there is a straight line in Klein
  coordinates, so the engine's flat perspective then shows the space as it looks from inside.
  The walls' feet are straight in Klein coordinates, but their tops (a fixed height over a
  straight line) curve, so walls are cut into 8 pieces along their length.

The fragment part does the light: the walker's own soft lamp, pools of warm light round the
lit lanterns (hyperbolic distance from the hyperboloid points), and a fog that hides how fast
the far tiles shrink. The engine's own light and fog work in flat distances, so the tiles are
drawn `unlit`. Paving and bricks are drawn in the shader too. The brick rows follow each
pixel's true height over the floor, which the shader gets by moving the pixel back into its
tile's frame.

The town is every tile within 4 of the well (101 tiles), found by crossing edges out from
it. A random tree of open edges joins every tile, 60% of the other edges open too (so there
are loops to walk round), and the rim is walled. Walking composes small straight walks in
the walker's own frame, and `renorm` puts the walker's matrix back on the hyperboloid after
each step. Walls are tile-edge segments. Every edge here lies on a full straight line and
every corner is square, so "beside the wall or past its end" is a sign test against the
two neighbouring edges' lines (`src/50-walk.ys`). All the math is plain YS on the prelude's
`det-*` functions, so the desktop and the browser walk the same path.

## Running it

```bash
gay-engine run lanternfold
gay-engine test lanternfold          # the tiling, walls, walking and lighting
gay-engine script tools/make_input.ys /tmp/rise.jsonl "2" "60 q" "1 v" "35"
gay-engine shot lanternfold --input /tmp/rise.jsonl --out shot.png
```

It needs `defshader-vertex` (ysengine #749, merged as `5d95b21`): build `gay-engine` from main at or after that. Without it the shader
is reported as broken and nothing in the town is drawn.

The font is Outfit (SIL Open Font License, `assets/outfit-OFL.txt`).
