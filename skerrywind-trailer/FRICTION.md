# Skerrywind's trailer: friction log

What was missing for making a trailer in the engine, to decide what a motion graphics plugin should
hold. Made with ysengine aff0ade.

The engine's `film` plugin came out of this list, and the trailer is now made with it: numbers 1, 2
and 3 below and the glyph bug are solved, and its code went from 638 lines to 375: the copying, the
tape and the shots are the plugin's.
Numbers 4 to 7 are still open.

## Worked as it is

- `gay movie --scale 3` gives a sharp 1080p from a 640 x 360 game, with the sound mixed in step.
  1,201 frames took 142 s on 4 cores without a GPU.
- Timeline tracks (`tl-sample`) hold a shot's camera and speed. They sample any path, not only an
  entity's.
- `canvas`, `mesh-make` and depth together give letters that stand in the world with the hero
  running in front of them.
- The synth plugin was enough for the whole music track.
- `rich-text` already moves and colours text letter by letter.

## Missing, most useful first

1. **Re-shooting a run.** A recording plays back only through the game's own camera. The tape
   (47 lines here) had to be written for this game: what to keep of each update, how to go between
   two updates for slow motion, and how to draw from it. This made the biggest difference to the film.
2. **A shot list.** Nothing puts shots one after another on one clock: which shot is on, its own
   time, its tracks, its cues. Scene cameras have priorities, not times. Here it is
   `data/shots.yaml` and about 60 lines, with no way to scrub it or see it in the editor's timeline.
3. **Letters that turn and grow.** A `rich-text` effect can change a letter's `x`, `y`, `color` and
   `char`, but not its scale or rotation, so the title is laid out by hand from `text-width`.
   Staggered starts (letter by letter, word by word) are written by hand too.
4. **Text in the 3D world.** No command draws it. Here every letter is a canvas on a card, with nine
   more cards behind it for thickness.
5. **Wipes.** The two shapes are polygons that cover the screen. A picture cut by a shape, or two
   shots at once (a crossfade, a wipe with both moving), needs both drawn `into` images and a
   shader; there is no ready-made transition.
6. **Beats.** Every time in `shots.yaml` is a beat worked out by hand (120 a minute, so 0.5 s). Cues
   in beats and bars, and markers for a music file, would let the film follow a change of tempo.
7. **Drawing a line along its path.** `polyline` can't draw part of itself, so the kite's string is
   worked out point by point.

## A bug

**Text that grows shows wrong letters.** A `text` in a group whose `scale` changes is a new font size
every frame, and each size is drawn into the engine's glyph atlas anew. When the atlas fills up it
starts over in the middle of a frame, and what that frame had already drawn shows other glyphs. In a
1080p film the title's first version flashed pieces of other lines on several frames (the engine
prints "glyph atlas full; starting over", crates/gay-render/src/gpu/mod.rs, `GlyphAtlas::place`).
`shot` and `movie` could draw such a frame again. Here every large letter is a canvas, drawn once and
scaled as a picture.

## Small things

- A game folder made of links to another game's files half works: `src/*.ys` links load, `gay lint`
  doesn't see them (every name in them is "unknown"), and asset links are refused ("asset path
  leaves assets/"), which is right for safety. So the tool copies the game instead.
