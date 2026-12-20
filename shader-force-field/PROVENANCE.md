# Provenance: Force field

**How it was made:** a port of `godot/Shaders/force_field.gdshader` from GDQuest's Godot
shaders demo (https://github.com/gdquest-demos/godot-shaders), whose shader code is under the
MIT licence (its art assets are CC BY-NC-SA 4.0; none of them are used here). Read and
ported on 2026-12-20.

What carried over: the Fresnel edge (`pow(1 - n.v, power) * edge + center`), the vertex
pulse along the normal, the pattern that scrolls over the uvs and cuts the glow, the
scanline band that sweeps down the uvs, the final `smoothstep` to alpha, and additive,
unlit, two-sided drawing. Param names follow the original's uniforms.

What changed:

- The original reads a hexagon pattern **texture** (one of the CC BY-NC-SA assets). Here the
  hexagons are computed in the shader (`hex-edge`, written for this port).
- The original makes the dome glow where it cuts into other objects by reading the **depth
  texture**. GAY Engine mesh shaders can't read depth, so the glow is where the dome meets the
  floor (`world-pos.y` near 0) and objects poking through get no ring.
- Both sides use `abs(n.v)` for the Fresnel, since Godot flips back-face normals itself.
- The colour, pulse and scanline speeds and the scanline width are fixed; the rest are
  sliders.

Licence of the original shader code:

```
MIT License

Copyright (c) 2020-present GDQuest

Permission is hereby granted, free of charge, to any person obtaining a copy of this software
and associated documentation files (the "Software"), to deal in the Software without
restriction, including without limitation the rights to use, copy, modify, merge, publish,
distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or
substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING
BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

This port keeps that notice here; the rest of this repository is MIT too (LICENSE).
