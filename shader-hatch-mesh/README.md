# Hatch mesh

Hatching on the surfaces with a tonal art map (Praun et al. 2001): six nested stroke images,
blended by the light, with outlines. Part of the shader gallery (`shader-*` folders,
`tools/gallery.ys --kind shader`).

```bash
gay run shader-hatch-mesh
python3 tools/hatch_tam.py shader-hatch-mesh   # redraw assets/tam-*.png
```

The shader is in `main.ys`; `plugins/shader-stage` is the gallery's shared test scene and
slider panel. Where the technique comes from: [PROVENANCE.md](PROVENANCE.md).
