# Provenance: Hatch mesh

**How it was made:** written from the paper below. No shader code was read or copied.

- E. Praun, H. Hoppe, M. Webb, A. Finkelstein, "Real-Time Hatching", SIGGRAPH 2001: the
  tonal art map, a row of hatching textures from light to dark in which each tone holds all
  the strokes of the lighter ones, read in the surface's own texture space and blended
  between the two tones nearest the shading, six tones packed into two RGB textures.
- The paper builds its maps for every mip level and parametrises the mesh with lapped
  textures. This example does neither: `tools/hatch_tam.py` draws the six tones once (with
  a fixed seed) at 256 x 256, and the strokes follow each primitive shape's own uv.
- Outlines as in the Gooch shader: the shapes again, pushed out along their normals with
  their front faces left out.

The tone images `assets/tam-a.png` and `assets/tam-b.png` are made by
`tools/hatch_tam.py` in this repository.

Licence: the same as this repository.
