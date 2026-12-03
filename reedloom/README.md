# Reedloom

An original step sequencer and synth, made with GAY Engine to see how it does as a tool
rather than a game. Eight tracks of sixteen steps: five drums and three synth voices
(bass, lead and chords), each with its own wave, envelope, glide and octave. Paint a
beat on the grid, write the melody in the piano roll, chain four patterns into a song,
play along on the computer keyboard and record what you play. The song is saved as you
work, and Save writes it out as a YAML file you can read and edit by hand.

It opens on the first of three demo songs (Demo goes through them).

| | |
|---|---|
| Play / stop | Space, the Play button (Esc stops) |
| Steps | click turns a step on or off, drag paints the row; right click toggles an accent on a drum and clears a synth step |
| Notes | the wheel on a synth step moves its note up or down the scale; the piano roll below edits the selected synth track |
| Tracks | 1-8 or up / down picks one, or click its name; its M and S buttons mute and solo it, and the M key mutes the selected track |
| Play live | A S D F G H J K L play the selected track (the scale from its lowest note, or the drum) |
| Record | R (or Rec), then play live while the song runs: notes land on the nearest step |
| Patterns | A B C D, Tab for the next one; Ctrl+C / Ctrl+V copy one into another |
| Song | Song plays the chain instead of one pattern; click the chain to add the pattern you are editing, right click to drop the last one |
| Ideas | E spreads one more drum hit evenly over the bar (a Euclidean rhythm); N writes a new melody or chord line for a synth |
| Tempo | the BPM and swing boxes (click, right click or the wheel), the - and + buttons, `[` and `]` |
| Key | KEY picks the root, the box beside it the scale (minor, major, dorian, phrygian, mixolydian, pentatonic, blues) |
| Undo | Ctrl+Z (or Undo), Ctrl+Y (or right click on Undo) |
| Files | Save writes `user://songs/<title>.yaml`; Open reads the songs there one after another |

In the browser, click the page once before you play: browsers start sound only after a
click or a key.

## How it is made

- **Instruments** (`tools/reedloom_sounds.py`): GAY Engine plays sounds from files and can
  change a playing voice's volume, pitch and pan, nothing else (Bogay/ysengine#476). So
  every instrument is rendered ahead of time with numpy: six tones (saw, square, soft,
  reed, a chorused pad, organ) as seamless one-second loops at 131 Hz, two one-shots
  (pluck, bell) and eight drums. A loop of exactly one second holds a whole number of
  cycles of every partial, so it never clicks at the seam, even the pad's three detuned
  saws. Nothing comes from outside files.
- **Notes** (`src/10-music.ys`): a step holds a scale degree; the song's root and scale
  turn it into semitones, and `2^(semitones/12)` is the pitch the voice plays at.
- **Voices and envelopes** (`src/30-voices.ys`): a synth note is a looping voice under
  its own id. Its envelope is three effects: the start fades in over the attack, the same
  voice sent again ramps down to the sustain level over the decay, and `sound-stop` fades
  it out over the release at the end of the gate. Each synth track takes turns between
  two sets of ids so a note's release rings on under the next one. Glide re-sends the
  voice every tick with a new pitch. Chords are three voices. The hats share a choke
  group: a closed hat cuts the open one off.
- **The clock**: steps are timed in game seconds (the sum of `dt`), with swing making the
  first step of each pair longer. A step fires on the first tick at or after its time,
  which is the best a game can do today (Bogay/ysengine#474).
- **The song** (`src/20-song.ys`): tempo, swing, key, the eight tracks' settings and four
  patterns, each a flat list of numbers. In a file, each track's row is a string of
  sixteen characters (`x` a hit, `X` an accent, `0`-`9` and `a`-`k` a scale degree), so a
  saved song reads like the grid. The save slot, exported files and `data/demos.yaml`
  share the format. Every edit keeps the song before it for undo (64 deep).
- **The UI** (`src/40-ui.ys`, `src/60-view.ys`): the view and the mouse read the same
  lists of controls (top bar, sliders, buttons, piano roll, drum pads), so what is drawn
  is what is clicked. The grid is one `rects` batch.
- **Files** (`src/70-files.ys`): the song goes to the `song` save slot a second after the
  last change, and the app carries on with it next time. Save and Open use `fs` on
  `user://songs/`.

## Running and checking

```bash
gay-engine run reedloom          # play
gay-engine test reedloom         # 42 checks, about half a second
gay-engine shot reedloom --out out/reedloom.png --ticks 30
python3 tools/reedloom_sounds.py # make the instruments and the icon again
GE=gay-engine python3 tools/reedloom_render.py --demo 0 --out out/lantern-walk.mp3   # hear a demo without a sound card
NODE_PATH=$(npm root -g) node tools/reedloom_timing.mjs out/web --query offscreen   # step timing in a browser (see FRICTION.md)
```

`tools/reedloom_render.py` exists because the engine can't export sound: it lets the
game play a demo inside `gay-engine test`, collects every sound effect with its tick, and
mixes them the way the engine's mixer does.

For the web, `bundle --web` from an engine checkout (see the repository README).
`assets/outfit.ttf` is the Outfit font (SIL Open Font License, `assets/outfit-OFL.txt`),
copied from Thornwake.
