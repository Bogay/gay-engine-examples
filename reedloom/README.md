# Reedloom

An original step sequencer and synth, made with GAY Engine to see how it does as a tool
rather than a game. Eight tracks of sixteen steps: five drums and three synth voices
(bass, lead and chords), each with its own wave, tone, envelope, glide and octave. The
synth makes its instruments itself, from numbers, while it runs. Paint a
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
| Mixer | X (or the Mixer tab) swaps the panel for the mixer: a strip per track with Level, Filter, Echo and Reverb, and the master's Level, Glue and Pump; drag a knob or use the wheel on it |
| Automation | with Rec on and the song playing, turn a track's mixer knob: each step it passes remembers the value, for that pattern (a filter sweep, an echo throw); the knob shows its lane underneath, and a right click on it clears the lane in the pattern you are editing |
| Undo | Ctrl+Z (or Undo), Ctrl+Y (or right click on Undo) |
| Files | Save writes `user://songs/<title>.yaml`; Open reads the songs there one after another |

In the browser, click the page once before you play: browsers start sound only after a
click or a key.

## How it is made

- **The synth** (`src/35-synth.ys`): each synth track's instrument is made in the game
  with `sound-make` (Bogay/ysengine#476), at start and again whenever its Wave or Tone
  changes, and the panel draws one cycle of it under Shape. Saw, square, soft, reed and
  organ are sums of harmonics in one cycle of 256 samples, played at 131 x 256 samples a
  second, so the loop is exactly 131 Hz and never clicks. The pad is a second of three
  such saws at 130, 131 and 132 Hz (a slow chorus that meets itself at the loop), the
  pluck is Karplus-Strong and the bell is FM. Tone takes the upper harmonics away (on a
  pluck it damps the string, on a bell it lowers the FM index). A table takes well under
  a millisecond to make, so it follows a Tone drag; the pad, pluck and bell take about
  100 ms each, so they are made when the drag lets go.
- **Drums** (`src/36-drums.ys`): eight one-shots made in the app with the engine's synth
  plugin (`requires: [synth]`): a kick is a sine gliding from 165 to 46 Hz plus a click
  of noise, a clap three bursts of filtered noise, a cowbell two square waves, each a
  few `synth-tone` and `synth-sfx` parts added up with `synth-mix`. A drum track's
  **Take** (the slider, or *New take of this drum*) plays a variant: take 0 is the kit as
  written, and take n nudges every part a little with `synth-mutate` and a seeded roll,
  the same on every machine. Each drum is made the first time a track needs it. There are no sound files at all.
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
  first step of each pair longer. A step fires on the tick whose span holds it, and its
  sounds carry `"at"`, how far into that tick it falls (Bogay/ysengine#474), so the
  engine starts them on the beat to the sample. A stepped note's later changes (the
  decay, each glide step, the stop, a hat choking the open hat) carry `"at"` too
  (Bogay/ysengine#641), sent on the tick whose span holds their time, so the whole note
  runs on the engine's clock and the app keeps no copy of its 50 ms delay. Notes played
  live and clicks have no `"at"` and act at once.
- **The song** (`src/20-song.ys`): tempo, swing, key, the eight tracks' settings and four
  patterns, each a flat list of numbers. In a file, each track's row is a string of
  sixteen characters (`x` a hit, `X` an accent, `0`-`9` and `a`-`k` a scale degree), so a
  saved song reads like the grid. The save slot, exported files and `data/demos.yaml`
  share the format. Every edit keeps the song before it for undo (64 deep). Ctrl+C / Ctrl+V copy a pattern's
  automation with its steps.
- **The mixer** (`src/38-mix.ys`): every track plays on its own audio bus (`tr0` to `tr7`
  in `config()`'s `buses:`, under the engine's `sound` bus), and the master bus has a
  compressor. A track's Level is its bus's volume, Filter a low-pass from 60 Hz to 18 kHz,
  Echo a dotted-eighth delay at the song's tempo (more feedback and mix as it goes up) and
  Reverb a room's mix. Glue sets the master compressor's threshold (-4 to -22 dB at 4:1)
  and turns the master down by most of the gain the compressor adds back, so the peaks
  stay put. The song keeps the knobs as shares from 0 to 1, and each update `set-bus`
  sends a bus whatever changed (ramped over 60 ms), so a drag, an undo or a new song all
  act on the sound; an effect at its "does nothing" end is taken out of its bus. Each
  track carries its own echo and reverb because a bus can't send part of itself to a
  shared one (Bogay/ysengine#1043), and the strips' meters are the app's own guess at the
  level (Bogay/ysengine#1044).
- **Sidechain pumping** (Pump on the master strip, on in two of the demos): every kick
  also starts `pump`, a 70 ms silent sound made with `make-sound`, on a `pump` bus, timed
  with the kick's `"at"`. The bass and chords buses `duck` by the pump bus (to 0.3 in
  4 ms, back over 300 ms), so they breathe with the beat. A duck's depth and times are
  fixed in `config()`, so Pump turns the triggers on and off rather than the duck.
- **Knob automation** (`src/38-mix.ys`): each pattern keeps a lane of sixteen values per
  automated knob (the song's `auto`, `"5.cut"` for the bass's filter), `null` where a step
  leaves it alone. While the pattern plays, a knob takes the value of its lane's last set
  step (or its own setting before the first), and each step's changes go out with the
  step, timed with its `"at"` and ramped over the step's length with `"fade"`, so rising
  values are a smooth sweep. The stop puts every knob back. Lantern Walk's chords open
  their filter over pattern A and close it over B; Brass Pulse's saw bass sweeps.
- **The UI** (`src/40-ui.ys`, `src/60-view.ys`): the view and the mouse read the same
  lists of controls (top bar, sliders, buttons, piano roll, drum pads), so what is drawn
  is what is clicked. The grid is one `rects` batch.
- **Files** (`src/70-files.ys`): the song goes to the `song` save slot a second after the
  last change, and the app carries on with it next time. Save and Open use `fs` on
  `user://songs/`.

## Running and checking

```bash
gay run reedloom          # play
gay test reedloom         # 83 checks, about 4 seconds
gay shot reedloom --out out/reedloom.png --ticks 30
python3 tools/reedloom_icon.py   # draw the icon again
NODE_PATH=$(npm root -g) node tools/reedloom_timing.mjs out/web --query offscreen   # step timing in a browser (see FRICTION.md)
```

To hear a demo without a sound card, or bounce a song to a file, play it into
`gay movie`, which mixes the sound offline beside the frames:

```bash
# Space after two ticks, then 25 seconds of the first demo (add "2 mouse-left @784,26" "2"
# before "1 space" once per Demo press for the next ones)
gay script tools/make_input.ys out/play.jsonl "2" "1 space" "1500"
gay movie reedloom --input out/play.jsonl --out out/bounce --fps 1   # out/bounce/audio.wav
gay movie reedloom --input out/play.jsonl --out out/lantern-walk.mp4 # video with sound (ffmpeg)
```

The browser can't bounce a song yet (Bogay/ysengine#1045).

For the web, `bundle --web` from an engine checkout (see the repository README).
`assets/outfit.ttf` is the Outfit font (SIL Open Font License, `assets/outfit-OFL.txt`),
copied from Thornwake.
