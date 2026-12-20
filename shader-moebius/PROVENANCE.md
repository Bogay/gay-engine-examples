# Provenance: Moebius

**How it was made:** written from the papers and common techniques below. No shader code
was read or copied. The name is the look it is after (the bande-dessinée style of Jean
Giraud, "Mœbius"), not a source.

- T. Saito, T. Takahashi, "Comprehensible Rendering of 3-D Shapes", SIGGRAPH 1990: drawing
  lines from a depth buffer and normals ("G-buffers") - lines where the depth is
  discontinuous and where the normal turns. Here the depth test looks for a bend (the two
  sides' mean against the middle), so a plane seen at a grazing angle stays clean.
- Flat tones by quantizing brightness (cel/toon shading) and diagonal hatching in the shade
  are common illustration techniques; the paper and ink colours are our own.

Licence: the same as this repository.
