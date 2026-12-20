# Watercolor

A watercolour sketch as one post shader: ink strokes along contours, colour washed along the
brightness slope, paper and grain. Part of the shader gallery (`shader-*` folders,
`tools/gallery.ys --kind shader`).

```bash
gay run shader-watercolor
```

The shader is in `main.ys`; `plugins/shader-stage` is the gallery's shared test scene and
slider panel. It is a clean-room port: [SPEC.md](SPEC.md) is the description it was written
from, and [PROVENANCE.md](PROVENANCE.md) says how.
