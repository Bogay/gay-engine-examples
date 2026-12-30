# Friction

What the engine made hard while this was built.

- The prelude's `ik` is 2D only. A leg in 3D needs the same two-bone answer with a direction for the
  knee, so `src/40-body.ys` has its own `knee-of`, and `along` in `src/60-view.ys` makes the matrix that
  lays a mesh along a bone.
- The sliders, buttons and lint needed no workaround, and the `shape` plugin made every part without a
  model file.
