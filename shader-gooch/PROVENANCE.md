# Provenance: Gooch shading

**How it was made:** written from the paper below. No shader code was read or copied.

- A. Gooch, B. Gooch, P. Shirley, E. Cohen, "A Non-Photorealistic Lighting Model for
  Automatic Technical Illustration", SIGGRAPH 1998. The cool and warm tones
  (`b`, `y`, `alpha`, `beta`) and the blend by (1 + n.l) / 2 follow its section 4;
  the highlight is Phong's, as in the paper.
- The outline is an inverted hull (the mesh pushed out along its normals, front
  faces culled), a common real-time stand-in for the paper's silhouette lines.

Licence: the same as this repository.
