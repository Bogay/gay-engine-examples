# Provenance: Watercolor

**How it was made:** a clean-room port. The technique is after flockaroo's (Florian
Berger's) Shadertoy "watercolor" (https://www.shadertoy.com/view/ltyGRV, 2016), whose code
is under CC BY-NC-SA 3.0 and so can't be copied here.

1. One agent read that shader's source (from a verbatim, attributed copy in the GitHub
   repository ruofeidu/DuEngine, `ShaderOfWeek/WaterColor.glsl`, since shadertoy.com wasn't
   reachable) and wrote [SPEC.md](SPEC.md): what the effect looks like and how it works, in
   prose and plain formulas, with no code.
2. A different agent, which never saw the source, wrote `main.ys` from SPEC.md alone.

SPEC.md is kept here as the record of what the second agent was given. Differences from
the original that SPEC.md left open or this port chose: noise is computed (value noise from
a hash) instead of read from a noise texture, the paper is noise instead of a photograph, the
green-screen handling is left out (the scene has no green screen), and the step counts and
strengths are sliders.

Related literature on watercolour rendering, for the ideas the effect is built on:

- C. J. Curtis, S. E. Anderson, J. E. Seims, K. W. Fleischer, D. H. Salesin,
  "Computer-Generated Watercolor", SIGGRAPH 1997: edge darkening, pigment granulation,
  backruns and paper texture.
- A. Bousseau, M. Kaplan, J. Thollot, F. X. Sillion, "Interactive Watercolor Rendering with
  Temporal Coherence and Abstraction", NPAR 2006: watercolour as image-space post effects
  (pigment density from noise and paper, edge darkening, wobbling) over a rendered frame.

Licence of this code: the same as this repository. Credit for the technique: flockaroo.
