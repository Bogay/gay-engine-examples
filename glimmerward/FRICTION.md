# Glimmerward: friction log

What building Glimmerward showed about GAY Engine's 3D effects, used the way an outside
developer would (the engine from `cargo install --git https://github.com/Bogay/ysengine
--rev 426f15c gay-engine --locked`, nothing changed in the engine for the game). The game came
with the five engine PRs that filled the gaps the "spell effects" gap report found: 3D
`blend: add` (#721), 3D ribbons (#722), 3D particle files (#723), `defshader` on meshes
(#724) and `formant` vowels in the synth plugin (#725). Same machine as the other examples:
Linux x86_64 cloud container, 4 cores, no GPU (lavapipe on the desktop, SwiftShader in
Chromium).

The game's job is to show that original, readable spell effects can be made from those
parts alone. There is no effect editor, art pack or bloom, only YS, eight particle files and
five small PNGs.

## Numbers

| What | Measured |
|---|---|
| Game size | 664 lines of YS (478 without comments and blank lines; 62 more in tests), 8 particle files (137 lines), 36 KB of images; sounds are rendered at start by the synth plugin (7 sounds) |
| The demo (2,400 updates, a cast every 1.15 s, up to 3 spells at once) | 1.2 ms per update headless (release), view included, nearly all of it YS; state 7.6 KB, YS heap 44 MB at peak |
| Where the YS time goes | `det-sin`/`det-cos` for ring and helix points (about 0.35 ms), parsing hex colours in `color-alpha`/`color-mix` (0.25 ms), ribbon loops (0.45 ms in total, with the above) |
| GPU, headless `shot` (lavapipe, 640 x 360) | 16 ms a frame with spells going (13 frames over the demo). The first frame drawn takes about 400 ms, but that is `shot` starting up, not the shaders (see 4) |
| Browser, headless Chromium (offscreen, `tools/web_check.mjs --press v --ticks 600`) | ready 1.6 s on WebGL2, 1.5 s on WebGPU; 1.3 ms per update on WebGL2, 1.2 ms on WebGPU; the two renderers draw the same pixels, and they match the desktop's frame except on 2% of pixels (edges and the small text) |
| Web export (`bundle --web`, from an engine checkout at the same rev) | 19 MB, 56 files |
| Tests | 19 checks in `tests/glimmerward.ys`: picking, aiming (keys and the mouse ray), casting, strikes, the cast cap, the demo, and every spell drawing at several ages |

## What worked well

- **Additive meshes and billboards** (`blend: add`). The glows look right on the first try:
  a glow never hides another, and an opaque dummy in front still hides it. Because the
  additive pipeline tests depth but doesn't write it, a sphere centred on the floor is
  a dome with no extra work (Thornward).
- **Ribbons** cover most of the "magic" look: a fire trail with `widths` and `colors`
  tapering to nothing, three helix strands for the wind funnel, tilted rings around the
  dark star, and shock rings lying on the floor with `facing: [0 1 0]`. Building the
  points from the cast's age every frame keeps the state tiny.
- **3D particle files** read like the 2D ones. `shell` with a negative `radial` speed
  pulls motes into the star. `orbit` plus `trail` gives whirling dust, `ring` plus
  `rect` gives ice chips, and `sprite` with `blend: add` and a soft PNG gives flames.
  `burst: {at}` lines a burst up with the strike.
- **Shaders on meshes**. `world-normal` and `view-dir` make a rim light in one line, and it
  was reused on four spells. The floor marks are plain `uv` shaders on a `plane`. Spell
  age goes in through a `fade` param, so `time` stays free for motion.
- **Point lights** sell every strike: the orange of a Cinder Seed on the dummies near it,
  the beam's flash on the floor.
- **The synth plugin**: seven sounds from a few numbers each, with no sound files. Thornward's
  strike is a sung choir chord made with the new `formant` vowels.
- **Lint** caught every YS slip before the first run (mixed operators, `: ` inside a
  string on a code line, unknown names), with the line and the fix.

## Friction

All six gaps below were fixed in the engine on 2026-12-08, after the engine rev this game
pins (ysengine #726 to #731, in 0.4.0). The game still works around them; moving it to the
new features is a follow-up once it pins 0.4.0.

1. **Effects (`vfx/` files) can't play 3D particle systems yet.** Each spell's timeline is
   hand-written in YS: `ramp`, eases and "when does this part start" for every part. This
   is about 200 lines of `src/40-spells-view.ys`. A 3D cue track (play a system, spawn a
   mesh, ramp a param) would cut most of that. Already a known follow-up of the particle
   file work. *Fixed: `vfx-play-3d` plays effect files in 3D (ysengine #735).*
2. **The prelude's eases stop at sine, quad, circ and expo.** The shards and the beam
   wanted an ease-out-cubic and an overshooting ease-out-back, so the game writes both.
   *Fixed: `cubic` and `back` eases (ysengine #733).*
3. **No bloom.** Glows come from adding colour, so a bright core clips to white instead of
   bleeding light around it. Stacking a billboard glow under each bright part makes up
   for it (gap 5 in the report: HDR and bloom). *Fixed: the built-in `post: bloom`
   (ysengine #737).*
4. **A small hitch the first time each shader draws.** The pipelines for `defshader`
   shaders on meshes were built the first frame that used them, on the first cast of each
   spell. Measured later with Mesa's shader cache off, that costs about 10 ms a shader on
   lavapipe, not the 400 ms this note first said: the 400 ms is `shot`'s first frame as a
   whole. *Fixed: every mesh shader's pipelines are built on the first 3D frame
   (ysengine #732).*
5. **Floor marks are flat planes.** They work on this flat yard. On a hill they would
   need decals that follow the ground (gap 9 in the report). *Fixed: `mesh-decal` lays a
   mark on terrain heights (ysengine #736).*
6. **Colour helpers parse strings each call.** `color-alpha` and `color-mix` take hex and
   give hex, so a fading ribbon with 24 points parses 24 colours a frame. That is
   0.25 ms of the 1.2 ms update. Not a problem at this size, but a `[r g b a]` (0 to 1)
   form of `color-alpha` would skip it. *Fixed: the colour helpers are about twice as fast
   (ysengine #734).*
7. Small: the constants in `main.ys` aren't visible to `src/` files at load time (they
   load first), so `W` and `H` live in `src/10-yard.ys`. There is no built-in cone mesh,
   so the thorns are thin cubes.
