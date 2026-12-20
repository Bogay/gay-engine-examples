# Watercolour post-process — clean-room specification

## Source studied

- **Title:** "watercolor" (Shadertoy id ltyGRV; header comment describes it as "trying to resemble watercolors")
- **Author:** Florian Berger (Shadertoy user "flockaroo"), 2016
- **URL:** https://www.shadertoy.com/view/ltyGRV
- **How it was read:** shadertoy.com was not reachable from the research environment, so the source was read from a verbatim, attributed copy in the GitHub repository ruofeidu/DuEngine (file ShaderOfWeek/WaterColor.glsl), whose header carries the original author line and licence line.
- **Licence:** Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Unported (CC BY-NC-SA 3.0). The author states this explicitly in the code header, which matches Shadertoy's default. The source code must not be copied into a project under a different licence; this document describes the technique only.
- **Date read:** 2026-12-20

## What it looks like

The shader turns a live image or video (it was designed for a webcam or video feed, including green-screen footage) into something that looks like a quick watercolour sketch on off-white paper:

- **Ink-like outlines** follow the contours of the image. They are not crisp edge-detector lines. They look like short, slightly smeared pen strokes that run *along* edges, darker where the image has strong contrast and fading where it is flat. Flat areas stay almost white.
- **Washed, bleeding colour** fills the regions. Colour looks pushed and smeared along the brightness slope of the image, so it pools and spills a little past the edges. Every pixel also has a slightly different smear direction, so there are no straight-edged colour regions.
- **Pigment granulation:** fine random speckle in the colour, as if the pigment settled unevenly in the paper.
- **Paper:** the whole image is tinted a warm cream, modulated by a paper texture, and has a faint additive grain.
- **Vignette:** the corners darken gently.
- **Green-screen handling:** pure green areas of the input become neutral grey for the outline pass and blown-out white for the colour pass. A keyed subject therefore sits on blank paper.

## Technique

The effect is a single full-screen pass. For each output pixel it sends out four short "tracers" that walk across the source image for a fixed number of steps, sampling as they go. Two tracers make the outlines. Two make the colour wash. The results are multiplied, then paper and vignette are applied.

### Inputs

1. **Source image or video** (the picture being stylised), sampled with bilinear filtering.
2. **A random-noise texture.** An ordinary tiling RGBA texture of uniformly distributed random values, roughly 256×256, sampled with wrap-around and filtering. It drives the halftone threshold pattern, the per-pixel smear jitter, the granulation and the paper grain. The original addresses it in source-pixel units. A coordinate scaled by some factor therefore makes the noise coarser (factor below one) or finer (factor above one).
3. **A paper texture.** Any greyscale or colour photograph of paper or another fibrous surface, stretched once over the screen.
4. Output resolution and source resolution.

### Stage 0 — Coordinate mapping

Each output pixel is mapped into source-image pixel coordinates. The source is centred and scaled uniformly so that its height fills the output height (an aspect-preserving "fit height"). All later walking and sampling happens in **source pixel units**, so step lengths below are in source pixels.

### Stage 1 — Two keyed views of the source

Every source lookup goes through one of two "keyed" versions of the source colour:

- Compute a **greenness** value: the green channel minus the average of the red and blue channels, clamped to the range zero to one.
- **Outline view:** blend the source colour toward a mid-dark neutral grey (about 0.4 on each channel). The blend weight is about 1.8 times the greenness, which overshoots past full replacement for very green pixels and acts as a strong key.
- **Colour view:** the same blend, but toward an over-bright white (about 1.5 on each channel, deliberately above one).

For footage with no green screen, both views are close to the plain source colour.

### Stage 2 — Gradient estimate

A gradient of brightness can be taken at any point of either keyed view. Brightness here is the plain average of the three channels. The gradient uses central differences: sample at plus and minus a small offset (about 2 source pixels) horizontally and vertically, and divide each difference by the offset. A tiny random vector from the noise texture, around one ten-thousandth in size, is added to the gradient. It only stops the direction from becoming undefined in perfectly flat regions, so that normalising never divides by zero.

The walkers use only the **direction** of this gradient. The outline pass also uses its **magnitude**, as a strength value.

### Stage 3 — Outline pass (contour-following strokes)

This pass integrates a binarised, noisy version of the image along the image's **iso-brightness lines**. It is a form of line integral convolution along edge tangents.

- **Binarised value with halftone noise.** At any point, define a "value" as the Euclidean length of the outline-view RGB vector, so it ranges roughly from zero to about 1.7. The original also adds a negligible amount that grows with distance from the image centre. Scale the value by about 0.9 and add a **halftone noise term**. That term is a noise sample at a fairly coarse scale, shifted up by about 0.3, squared, lowered by about 0.45, and clamped to zero to one. Pass the sum through a smooth step centred on one, with a soft transition from about 0.9 to 1.1. The result is a nearly black-or-white value: white where the image is bright, black where it is dark, and a ragged noisy boundary between them.
- **Two tracers.** Both start at the pixel. At each step, find the gradient direction at the tracer's current position, rotate it by 90 degrees to get the edge-tangent direction, normalise it, and move about 0.8 source pixels along it. One tracer goes forward along the tangent and the other goes backward, so together they trace a stroke centred on the pixel that bends to follow the contour.
- **Edge strength.** At each step and for each tracer, take the gradient magnitude at the tracer's position *before* the move. Multiply it by about 10 and clamp it to zero to one. Near zero means a flat region. One means a clear edge.
- **Accumulate.** After each move, form a sample by blending from a constant slightly-above-white value (about 1.2) toward twice the binarised value at the new position. The edge strength is the blend weight. Flat regions therefore add near-white whatever their darkness, and edges add the black/white halftone pattern sampled along the contour. Each sample is weighted by a linearly falling weight: one at the first step, decreasing to almost zero at the last step. The stroke is strongest near the pixel and tapers along its length.
- **Normalise.** Divide the sum by the total weight times about 2.5. Two tracers each contribute, and the samples peak around 2, so the result is roughly one in calm areas and darker where a stroke passes through dark halftone cells. Then lift it: multiply by about 0.9, add about 0.1, and clamp to zero to one. Outlines therefore never go fully black.
- **Step count:** 24 steps per tracer in the original.

### Stage 4 — Colour wash pass (pigment pushed along the brightness slope)

This pass averages the **colour view** of the source along paths that run *with* and *against* the brightness gradient. Colour is smeared across edges, not along them. This produces the bleeding, washed look.

- **Per-pixel drift.** At the start, read one random two-component offset from the noise texture at a *very coarse* scale: the pixel position multiplied by about 0.07, so the offset changes smoothly over tens of pixels. Centre it on zero and scale it so that each component lies within about plus or minus a quarter pixel. The same drift is added at every step. Each region therefore smears in its own slightly different, smoothly varying direction, which breaks up uniformity.
- **Uphill tracer.** Each step moves about 0.25 source pixels in the direction of increasing brightness, plus the drift. The original's comment describes this as colour "getting lost from dark areas".
- **Downhill tracer.** Each step moves about 0.5 source pixels in the direction of decreasing brightness, minus the drift. In the original's words, colour goes "to bright areas".
- **Sample.** At each tracer position, take the colour-view RGB, add a constant of about 0.25 (which brightens and desaturates, like diluted pigment), and add about 0.4 times a *full-resolution* noise RGB sample at that position. That noise is the **pigment granulation**.
- **Weights.** Let the falling weight run from one to nearly zero over the steps, as in the outline pass.
  - Uphill samples get **three times** the falling weight, so they count most near the start.
  - Downhill samples get **four times (0.7 minus the falling weight)**. This is **negative** for roughly the first third of the steps and positive afterwards. The early downhill samples, close to the pixel on the darker side, are therefore *subtracted*, and the later, farther ones are added. The result sharpens and "pushes" colour, a little like an unsharp mask oriented along the gradient. It also creates the faint darker pooling and lighter halo at region edges that resembles watercolour edge darkening.
- **Normalise.** Divide the weighted sum by the total weight (the sum of all weights, which stays positive overall) times about 1.65.
- **Step count:** the same 24 steps, in the same loop as the outline pass.

### Stage 5 — Combine

Multiply the outline factor from Stage 3 by the wash colour from Stage 4, and clamp to zero to one. The outlines work like an ink layer that darkens the colour beneath them.

### Stage 6 — Paper

- Multiply by a warm paper tint: about 0.93 for red and green, about 0.85 for blue.
- Multiply by the paper texture, reduced in strength: blend about 30% of the texture value with 70% of a constant of about 1.2. The paper's fibres then slightly modulate the image and brighten it a little overall.
- **Add** grain: about 0.15 times one channel of the noise texture, sampled at a moderately fine scale (the starting position times about 2.5). The grain is additive, so it lifts the dark areas slightly, like paper showing through.

### Stage 7 — Vignette

Measure the distance of the output pixel from the screen centre, divided by the screen *width*. Multiply the final colour by one minus the fourth power of that distance. The centre is untouched and darkening only becomes noticeable near the corners. Alpha is one.

### Performance notes

There are 24 iterations, and each one takes 4 gradient estimates (each of which is 4 source samples), plus about 2 binarised samples, 2 colour samples and several noise samples. That is roughly 500 texture reads per pixel. It can run in real time on desktop GPUs but is heavy on mobile. Reducing the step count (to about 12–16) while raising the step lengths in proportion keeps the stroke length the same.

## Parameters

Names are invented for this specification.

| Parameter | Meaning | Sensible range | Default (matches original) |
|---|---|---|---|
| Steps | Iterations per tracer. More steps make longer, smoother strokes and washes at higher cost. | 8 – 32 | 24 |
| Gradient offset | Distance in source pixels for the central-difference gradient. Larger values give smoother, broader structure. | 1 – 4 | 2 |
| Outline step length | Pixels moved per step along the edge tangent. With Steps, it sets stroke length. | 0.3 – 1.5 | 0.8 |
| Edge sensitivity | Multiplier on gradient magnitude before clamping. Higher values make more areas count as edges and draw more lines. | 3 – 30 | 10 |
| Outline threshold | Centre of the soft black/white threshold on the value. | 0.8 – 1.2 | 1.0 (soft width ±0.1) |
| Value scale | Multiplier on the brightness value before thresholding. Lower values give more dark ink. | 0.6 – 1.2 | 0.9 |
| Halftone scale | Spatial scale of the noise used in the threshold pattern. | 0.2 – 1.0 | about 0.4 (coarse) |
| Outline floor | Lightest-to-darkest lift applied to the outline factor. A higher floor gives lighter ink. | 0 – 0.3 | 0.1 |
| Wash uphill step | Pixels moved per step toward brighter regions. | 0.1 – 1.0 | 0.25 |
| Wash downhill step | Pixels moved per step toward darker regions. | 0.2 – 1.5 | 0.5 |
| Wash drift | Amplitude of the per-region random drift, in pixels per step. | 0 – 1 | 0.5 peak-to-peak (±0.25) |
| Drift scale | Spatial frequency of the drift noise. Lower values give larger coherent regions. | 0.02 – 0.2 | 0.07 |
| Pigment dilution | Constant added to wash samples. Higher values give paler, more washed-out colour. | 0 – 0.5 | 0.25 |
| Granulation | Amount of fine noise added to wash samples. | 0 – 0.8 | 0.4 |
| Wash brightness | Divisor applied after the wash average. Higher values give a darker result. | 1.2 – 2.2 | 1.65 |
| Paper tint | Multiplicative RGB tint. | near-white warm tones | (0.93, 0.93, 0.85) |
| Paper texture strength | How much of the paper texture shows through. | 0 – 0.6 | 0.3 (blended against a constant of 1.2) |
| Paper grain | Amount of additive noise grain. | 0 – 0.3 | 0.15 |
| Vignette | Strength of the corner darkening (multiplier on the fourth-power falloff). | 0 – 2 | 1 |
| Key strength | Multiplier on greenness for green-screen keying. 0 disables keying. | 0 – 2 | 1.8 |

## Related literature

- Curtis, Anderson, Seims, Fleischer, Salesin. "Computer-Generated Watercolor." SIGGRAPH 1997. Physically based pigment and water simulation: edge darkening, backruns, granulation and glazing. Project page: https://grail.cs.washington.edu/projects/watercolor/ — DOI 10.1145/258734.258896
- Bousseau, Kaplan, Thollot, Sillion. "Interactive Watercolor Rendering with Temporal Coherence and Abstraction." NPAR 2006, pp. 141–149. Image-space pigment density model with paper texture, edge darkening and turbulence. This is the standard reference for post-process watercolour. https://artis.inrialpes.fr/Publications/2006/BKTS06 — HAL: https://hal-univ-tlse3.archives-ouvertes.fr/IMAG/inria-00510223 — DOI 10.1145/1124728.1124751
- Luft, Deussen. "Real-Time Watercolor Illustrations of Plants Using a Blurred Depth Test." NPAR 2006, pp. 11–20. https://graphics.uni-konstanz.de/publikationen/Luft2006RealtimeWatercolor/index.html — DOI 10.1145/1124728.1124732
- Luft, Deussen. "Real-Time Watercolor for Animation." Journal of Computer Science and Technology 21(2), 2006, pp. 159–165. DOI 10.1007/s11390-006-0159-9
- Montesdeoca, Seah, Rall, Benvenuti. "Art-directed watercolor stylization of 3D animations in real-time." Computers & Graphics, 2017. DOI 10.1016/j.cag.2017.03.002
- Cabral, Leedom. "Imaging Vector Fields Using Line Integral Convolution." SIGGRAPH 1993. This is the general technique behind Stage 3: integrating samples along a vector field, here the edge-tangent field. DOI 10.1145/166117.166151
- Keijiro Takahashi, "KinoAqua" (Unity, Unlicense). An independent watercolour post-effect that names this Shadertoy work as its inspiration. https://github.com/keijiro/KinoAqua

## Clean-room note

This specification was written by reading the source listed above and describing its behaviour in plain English. It contains no code from the source: no GLSL, no pseudo-code, and no variable, function or macro names from the original. Numeric constants appear only as descriptions of the visual tuning ("about 0.8 pixels per step"). An implementer should treat them as starting points and is free to choose different values and structure. The original is licensed CC BY-NC-SA 3.0. An implementation written only from this document is an independent work. Crediting the original author as the inspiration ("technique after flockaroo's Shadertoy 'watercolor', ltyGRV") is still good practice.
