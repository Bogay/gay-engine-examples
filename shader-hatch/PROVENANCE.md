# Provenance: Hatch

**How it was made:** written from the papers below. No shader code was read or copied.

- G. Winkenbach, D. H. Salesin, "Computer-Generated Pen-and-Ink Illustration", SIGGRAPH
  1994: tone built from layered sets of strokes ("prioritized stroke textures"), adding sets
  in new directions for darker tones.
- E. Praun, H. Hoppe, M. Webb, A. Finkelstein, "Real-Time Hatching", SIGGRAPH 2001: tones
  that blend smoothly from one stroke set to the next (here each set fades in over a range of
  brightness and its strokes widen, in screen space, rather than textures on the surface;
  the mesh version is a later shader in this gallery).
- Outlines where the depth bends, as in the Moebius shader (Saito and Takahashi 1990).

Licence: the same as this repository.
