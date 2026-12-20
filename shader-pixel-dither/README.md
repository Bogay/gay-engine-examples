# Pixel dither

A post shader that draws the frame in big pixels and few colours, with Bayer ordered
dithering. Part of the shader gallery (`shader-*` folders, `tools/gallery.ys --kind shader`).

```bash
gay run shader-pixel-dither
```

The shader is `pixel-dither` in `main.ys`; `plugins/shader-stage` is the gallery's shared
test scene and slider panel. Where the technique comes from: [PROVENANCE.md](PROVENANCE.md).
