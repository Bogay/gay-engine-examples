# Thrumwood

An original rhythm game made with GAY Engine. Notes fall down four lanes in a night wood,
and you play each one as it reaches the line, on the beat of the music. Three short songs,
Easy and Normal for each, long notes to hold, and a grade from D to S. Everything you hear
is made by the game itself from a page of notes (`data/songs.yaml`) with the engine's synth
plugin: there are no sound files.

| | |
|---|---|
| Play the lanes | D F J K, or the arrows, a gamepad's d-pad or face buttons, or touch the lanes |
| Hold | keep a long note's key down to its end |
| Pick a song | up and down (or click it), left and right for Easy or Normal, Enter plays it |
| Calibrate | C, then tap space (or a lane key) on each of the metronome's clicks |
| Offset by hand | `[` and `]` move it 5 ms; `-` and `=` change how fast the notes fall |
| Autopilot | P plays the chosen song by itself |
| After a song | R plays it again, Enter goes back; Esc leaves a song |

In a browser, click the page once first: browsers start sound only after a click or a key.

## How it is made

- **The songs** (`data/songs.yaml`) are bars of sixteen steps: drum lines (`x...x...`),
  bass and lead lines of note names (`A2 - C3 ~`, where `~` holds a note one more step)
  and a pad chord, each song with its own instruments as synth parameters. `order` plays
  the patterns one bar after another.
- **The sound** (`src/10-songs.ys`): each pattern is rendered to one bar of samples with
  `synth-tone`, `synth-sfx` and `synth-mix`, then made into a sound with `make-sound`. The
  title screen renders the chosen song's bars one a tick while you look at the list (a
  bar takes about 80 ms).
- **The chart** is worked out from the same bars, so it always matches the music: kicks in
  the first lane (where no snare lands), snares in the second, and the lead's notes in the
  third and fourth by pitch, with a long note as a hold. A pattern can give its own
  `chart` instead (the intros do). Easy keeps the notes on the beat and the holds.
- **The clock** (`src/20-play.ys`) is the game's own: `clock` is the nominal time of the
  tick, the sum of every update's `dt`. Each bar starts as a one-shot sound with `"at"`
  set to the exact time its first step falls on that clock, so the music and the judging
  share one clock however the frames fall. A press is judged at the time of the tick it
  arrives in.
- **The offset** is how much later the player hears (and answers) the music than the
  clock says: the engine's fixed 50 ms of headroom for `"at"`, the sound device, the
  speakers and the player's own habit. It moves both the judging and the falling notes.
  Calibration (`src/30-calib.ys`) plays sixteen clicks and takes the median of how far the
  taps land from them; the results screen also says how early or late you played on
  average.
- Grades: perfect within 45 ms, great 90 ms, good 135 ms. Best scores and the settings are
  save slots (`best`, `settings`); the autopilot's scores are not kept.
- `input.yaml` names the lanes as actions, with a pad's buttons and on-screen touch
  buttons over the lanes.

`assets/outfit.ttf` is the Outfit font (SIL Open Font License, `assets/outfit-OFL.txt`),
copied from Thornwake.

## Checks

```bash
gay-engine test thrumwood        # the songs' data, the chart, judging, holds, calibration, the autopilot
gay-engine lint thrumwood
gay-engine script tools/make_input.ys out/auto.jsonl "2" "1 p" "2200"
gay-engine movie thrumwood --input out/auto.jsonl --out out/thrumwood.mp4   # the autopilot, with sound
```

The friction log is in [FRICTION.md](FRICTION.md).
