# Hushfield (靜野)

A small prototype, made to answer two questions: is the moment when the picture comes together worth
it, and is putting dishes right still fun by the fourth one? A field of six radio telescopes at
night, each out of order in its own way, and a picture that nobody can see for the noise. Then the
motors take over, and two pulsars are found by their beat.

```bash
gay run hushfield      # W A S D, the mouse, the left button; F9: it plays itself
gay test hushfield     # plays it from start to end
```

The picture is clean from the start (`assets/nebula.png`, made with Gemini's image model). Each fault
dirties it in its own way in the `plate` shader (`src/60-picture.ys`) by its `err`, 1 to 0. All sounds are
made from numbers in `src/75-sound.ys`. The letters are Huninn's (OFL), cut down to those the game uses.
Its texts are Chinese only.
