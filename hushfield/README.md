# Hushfield (靜野)

A small prototype, made to answer two questions: is the moment when the picture comes together worth
it, and is putting dishes right still fun by the fourth one? A field of six radio telescopes at
night, each out of order in its own way, and a picture that nobody can see for the noise. Then the
motors take over, and two pulsars are found by their beat.

The title offers a second version, made after the first felt short of things to do: one dish 82 m
across, walked on, where one button tightens bolts, blows leaves away and lays panels, 90 panels in
each of the two sections that are built. Leaves lie near the middle, ice farther out, and at the rim the wind has
stood panels up. Every bolt is placed from its panel's pose (`src/83-pose.ys`). Tools get wider, crabs come to help, six notes tell what happened to
the station, and the same silence ends it. It asks whether a simple act repeated on something huge
carries by itself (`src/81-dish.ys` to `src/85-dish-bot.ys`).

The second section opens where the first ends, or straight from the title's third card. Nobody has
walked there for years: moss is washed off, vines are torn off in one piece, and swallows' nests are
carried to the racks at the rim. It has its own notes and its own end (`src/86-garden.ys`,
`src/87-garden-view.ys`).

```bash
gay run hushfield      # W A S D, the mouse, the left button; F9: it plays itself
gay test hushfield     # plays it from start to end
```

The picture is clean from the start (`assets/nebula.png`, made with Gemini's image model). Each fault
dirties it in its own way in the `plate` shader (`src/60-picture.ys`) by its `err`, 1 to 0. All sounds are
made from numbers in `src/75-sound.ys`. The letters are Huninn's (OFL), cut down to those the game uses.
Its texts are Chinese only.
