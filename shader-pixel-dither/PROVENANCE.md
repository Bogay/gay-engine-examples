# Provenance: Pixel dither

**How it was made:** written from the published techniques below. No shader code
was read or copied.

- Ordered dithering with a Bayer threshold matrix: B. E. Bayer, "An optimum method
  for two-level rendition of continuous-tone pictures", IEEE International
  Conference on Communications, 1973. The 8x8 matrix is built with the usual
  recursion, M(2n) = 4 M(n) + M(2) in each quadrant.
- Pixelation (one sample per block) and quantizing to levels or to the nearest
  palette colour are textbook image processing.
- The palette is our own.

Licence: the same as this repository.
