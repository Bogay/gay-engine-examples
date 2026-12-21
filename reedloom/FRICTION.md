# Reedloom: friction log

What building Reedloom showed about GAY Engine, used the way an outside developer would
(gay-engine 0.2.0 built from Bogay/ysengine main at f89daee; nothing changed in the
engine). Reedloom is the first example here that is an application rather than a game:
a step sequencer and synth, so the questions are whether the engine can be an
instrument (sound made and shaped live, in time) and whether its UI and file pieces are
enough for a tool people edit work in. Same machine as the other examples: Linux x86_64
cloud container, 4 cores, no GPU (lavapipe), no sound card.

## Update, 2026-12-21: a mixer on audio buses

On Bogay/ysengine main at 80697a3 (audio buses, #910: #1034 and #1039), Reedloom has a
mixer: a bus per track with a fader, a low-pass, an echo and a reverb, and a compressor
on the master (`src/38-mix.ys`). Before it, the three demos clipped when bounced with
`gay movie` (3,534 samples at full scale in Brass Pulse's first 12 seconds); with the
master's glue on, none do, about 2-4 dB quieter on average. Adding the mixer took no
engine workaround: `config()` names eight buses, every `sound` gets `"bus"`, and the app
diffs the song's knobs against what it last sent and `set-bus`es only the changes. What
it showed:

- **No sends** (#1043): a bus has one parent, so there is no shared reverb or echo with a
  send knob per track. Each track bus carries its own effects, up to eight reverbs at once.
- **No meters** (#1044): the game can't read a bus's level, so the strips' meters are the
  app's guess from the volumes it sent, blind to filters, tails and the compressor.
- **No bounce in the browser** (#1045): `gay movie` mixes the buses offline into
  `audio.wav` on the desktop (it was how the levels above were measured), but a song
  played on the website can't be exported.
- **Sidechain pumping works, through a trick**: `duck` listens to "anything playing on
  bus X", so the kick can't be the trigger directly (its 0.4 s tail would hold the duck
  far too long, and the length would change with the drum's Take). Each kick also plays
  a 70 ms silent sound on a `pump` bus, and the bass and chords duck by that. Bounced, the
  duck starts within 5 ms of each kick. A duck can't be changed while the game runs
  (`set-bus` covers volume and effects only), so the amount is fixed and Pump is an
  on/off switch; a `duck` key in `set-bus`, or a duck that follows a bus's level rather
  than whether anything plays, would make a Pump knob possible.
- **Knob automation needed nothing new**: a step's bus changes go out as the step fires,
  with the step's `"at"` and a `"fade"` of the step's length, so they land on the same
  sample clock as its notes and a lane of rising values sweeps smoothly. The app keeps
  what it last sent per bus and sends only differences, so a lane that holds costs
  nothing.
- Small: the compressor adds back 0.6 of the gain it takes at full level (as Web Audio's
  does), so a deep threshold makes a mix louder, not calmer. Glue turns the master down
  by 0.7 of that to keep the peaks under full scale; a `makeup` setting would make this
  the game's choice.

## Update, 2026-12-07: one clock, a drum kit from numbers, and a bounce

On Bogay/ysengine main at 8cdb7e4 (after 0.3.0), three more items here are answered:

- **`"at"` on voice changes and stops** (#641, PR #678): a steer, a `sound-stop` and a
  voice replaced under its id take `"at"` on the same delayed clock as a sound's start.
  Reedloom dropped its copy of the engine's 50 ms (`LATENCY`): a stepped note's decay,
  glide steps and stop are sent on the tick whose span holds their time, with `"at"`, and
  the hat's choke stop is timed with the hat. The tests now check the decay lands at
  the end of the attack and the stop at the end of the gate on the note's own clock
  (tick time plus `"at"`), where before they allowed a tick either way.
- **The synth plugin** (#673): the eight drums are made in the app with `synth-tone`,
  `synth-sfx` and `synth-mix` (`src/36-drums.ys`), and a drum track's new Take control
  plays a variant made with `synth-mutate`. The drum WAV files (and the numpy that made
  them) are gone; Reedloom ships no sound files. The first update, which makes the five
  drums of the default kit beside the synth waves, took 380 ms of YS in headless Chromium
  against 250 ms before; later takes are made one at a time when played.
- **`movie` mixes sound** (#671): friction 4 is fixed. `gay-engine movie` with a
  recording writes the song to `audio.wav` beside the frames (or into an MP4), so
  `tools/reedloom_render.py`, which ran the app in `gay-engine test` and re-implemented
  the mixer in numpy, is gone. A 25 second demo bounces in about 5 seconds.

Checked in headless Chromium (web export, WebGL2): kicks on every sixteenth at 120 bpm are
scheduled 125 ms apart (one 50 ms late step in 65, as before); while Lantern Walk plays,
the gain ramps the engine schedules for voice changes and stops are a median 70 ms ahead
of the audio clock (16 of 246 at once, against 199 of 362 on main, where they ran at once),
and the console has no errors.

What is left: the synth tracks still shape notes with volume ramps on looping waves
(the plugin renders whole notes, which can't follow a live gate or glide), and a
browser bounce still needs a recording tool (`movie` is desktop only).

## Update, 2026-12-05: the engine answered both questions

Reedloom now runs on Bogay/ysengine main at c6fb48e, which added three things this log
asked for, and uses all of them:

- **`sound-make`** (#476, PR #573): the synth tracks' instruments are made in the game
  (`src/35-synth.ys`), at start and whenever a track's Wave or the new Tone slider
  changes. Five waves are one cycle of 256 samples at 131 x 256 samples a second (an
  exact 131 Hz loop); the pad, the Karplus-Strong pluck and the FM bell are longer. The
  eight tone files (1.2 MB) and their numpy code are gone; only the drums are files.
  Making a table costs well under a millisecond, so it follows a drag; the pad, pluck
  and bell take about 100 ms each (headless) and are made when the drag lets go. The first
  update makes three instruments: 120 ms against 2 ms before.
- **`"at"`** (#474, PR #572): steps fire on the tick whose span holds them, and their
  sounds carry how far into it they fall. The tests check the second kick of Lantern
  Walk lands exactly on its swung time (it was up to a tick late). The catch: sounds
  with `"at"` play 50 ms behind, while voice changes and `sound-stop` act at once, so the
  app runs a stepped note's envelope, glide and release 50 ms behind as well and lets
  the old note go when the new one starts. A `sound-stop` with `"at"` would make that
  bookkeeping unnecessary.
- **The browser catches up** (#475, PR #568), so a slow page no longer slows the song.

Checked in headless Chromium (web export, WebGL2) on review: about 59 updates a second
at 30-38 frames a second, so the song keeps its tempo (0.99-1.01, against 0.73-0.80
before). Kicks on every sixteenth at 120 bpm are scheduled 125 ms apart to the
millisecond, apart from an odd step 50 ms late when a frame took longer than the
50 ms `at` window. Tone moves and the Shape preview follow a drag, with no console errors.

The sections below are the original log, kept as it was measured.

## The first question: can a game make its own sound?

**No.** Every sound is a file in `assets/`, and a playing voice can change only its
volume (ramped over `fade`), its pitch and its pan, both at once (Bogay/ysengine#476).
Native plugins can't help: they are crates inside the engine repository (an app from
elsewhere can't bring one), and their functions return values, not audio. So Reedloom
does what a sampler does:

| Piece | How | What it costs |
|---|---|---|
| Waves | `tools/reedloom_sounds.py` (numpy) renders six tones as one-second loops at 131 Hz, a whole number of cycles of every partial so the loop point never clicks | a Python step outside the engine; 1.2 MB of WAV files |
| Notes | the voice's `pitch` is `2^(semitones/12)` | one file covers about three octaves: the engine clamps pitch at 8, and partials above Nyquist alias, so the tones keep 26 partials and the lead defaults an octave lower than planned |
| Envelopes | start with `fade` (attack), send the same voice again at the sustain volume with `fade` (decay), `sound-stop` with `fade` (release) | three effects a note; works on desktop and web alike |
| Glide | send the voice every tick with the next pitch (pitch has no ramp) | 4 to 5 effects for a 70 ms glide, and steps of 16.7 ms |
| Chords | three voices | fine |
| Choke (a hat cuts the open hat) | one voice id for the group, stopped and restarted | fine, once you know a voice with the same sound doesn't restart (it is steered) |
| Filter sweeps, pulse width, FM, reverb, delay, a wave the player draws | not possible | the "synth" is a set of fixed timbres |

So the engine can play music written in it, and the result sounds like a simple sampler
(`tools/reedloom_render.py` renders the demos to MP3 to hear them). It can't be a synth.

## The second question: can it keep time?

**Roughly.** The game times steps in game seconds and fires each one on the first tick at
or after its time. Three things decide how close that is to the beat:

1. **A sound starts when its tick's effects are carried out**, and there is no way to say
   "4 ms into this tick" (Bogay/ysengine#474). At 60 ticks a second each step lands 0 to
   16.7 ms late, a different amount each time (a check in the tests holds it to less
   than a tick).
2. **More ticks don't help.** The desktop runs up to 5 ticks in one frame and their sounds
   start together, so a 120-tick game on a 60 Hz display still starts sounds on 60 Hz
   frames. In the browser a higher rate only means more renders. Reedloom started at 120
   ticks a second and went back to 60.
3. **The browser slows down instead of catching up** (Bogay/ysengine#475): it runs one
   update per loop iteration, so a page that can't keep up plays the song slower.
   Measured with `tools/reedloom_timing.mjs`, which plays a kick on every sixteenth at
   120 BPM and logs every `AudioBufferSourceNode.start`:

| Page (headless Chromium in the container) | tick-rate | updates a second | tempo heard | gap between kicks (want 125 ms) |
|---|---|---|---|---|
| `?offscreen` | 60 | 43-48 | 0.73-0.80 | mean 167-172 ms, from 107 to 261 |
| canvas shown | 60 | 23-24 | 0.39-0.40 | mean 314-318 ms |
| `?offscreen` | 120 | 42 | about 0.35 | |
| canvas shown | 120 | 25 | about 0.21 | |

An update takes 2.3 ms in that page (`game.stats.lastMs`), so most of each iteration is
the container's slow rendering and the loop's waits; a real browser will do far better.
But a slow machine or a busy tab changes the tempo, and the game can't tell, because
`input.dt` is always `1 / tick-rate`. On the desktop under Xvfb the run kept its rate
(1,203 ticks in 10 s at 120 ticks a second).

No audio device here, so desktop timing at the speaker couldn't be measured: ALSA's file
plugin writes as fast as it can, so it can't show timing.

## Numbers

| What | Measured |
|---|---|
| App size | 913 lines of YS (1,201 with comments) in 8 files; 16 sounds and an icon made by `tools/reedloom_sounds.py`; the Outfit font |
| Load to first frame, headless | 0.72 s |
| An update while playing, headless (`shot`, 512 updates) | 1.9 ms |
| In an Xvfb window (`run --profile`, playing, 1,203 ticks) | 2.38 ms of YS a tick, most of it the view: `draw-grid` 1.48 ms (128 cells, their colours and note names) |
| Sound effects | Lantern Walk, 13.5 s: 384 effects (28 a second); Brass Pulse, 8.9 s: 474 (53 a second) |
| Web export (`bundle --web` from an engine checkout) | 15 MB. Headless Chromium, `tools/web_check.mjs`: WebGL2 ready in 0.80 s, 2.43 ms per update; WebGPU ready in 0.76 s, 2.41 ms per update; the picture matches the desktop's |
| First sound in the browser | the first kick starts 15 ms after the key (its file is fetched and decoded on first play; from localhost) |
| Tests | 42 checks in `tests/reedloom.ys`, about 0.6 s |
| Saved song | 1.7 KB of YAML; the save slot holds the same map |

## What worked well

- **Voices.** An id, `loop`, `fade` and `sound-stop` with `fade` are enough for real
  attack, decay, sustain and release, and the same rules run on the desktop (rodio) and
  in the browser (Web Audio). Re-sending a voice to steer it is a good design for a
  sequencer: nothing to keep in sync.
- **Effects are data**, so `test-update` sees every sound with its volume, pitch and fade.
  The envelope, glide, choke, mute and solo checks are plain comparisons, and the same
  data drives the offline render.
- **`data/*.yaml` and `fs`.** The demo songs are a hand-written YAML file the app reads at
  start (`env.data`), and Save and Open are a few lines of `fs` on `user://songs/`. The
  YAML writer keeps a song readable (each pattern comes out as one line of row strings).
- **Save slots** for autosave: one effect, and `init` carries on with the song.
- **Batch drawing.** The 128 cells of the grid are one `rects` command with `colors`.
- **Shadowing warnings.** Defining `emit`, `say` or `cycle` in the app gave a clear
  warning at load, before it broke the prelude.
- **Shared UI lists.** Keeping the controls as data that both `view` and the mouse read
  made a UI with about 40 controls easy to keep right; no layout engine was needed.

## Friction

Severity as in Sprout's log.

1. **No sound from data** (high for any audio tool)
   ([#476](https://github.com/Bogay/ysengine/issues/476)). See the first section. A sound
   made from samples would let the app render its instruments at start, and a pitch ramp
   and a filter would make the voices a synth.
2. **Sounds can't be timed inside a tick** (high for music, medium for rhythm games)
   ([#474](https://github.com/Bogay/ysengine/issues/474)). Steps land up to a tick late, and
   ticks run in bursts per frame. An `at` offset from the tick's own time, played with a
   fixed latency, would fix both.
3. **The browser loop doesn't catch up** (high for music)
   ([#475](https://github.com/Bogay/ysengine/issues/475)). A slow page plays the song
   slower; the desktop catches up.
4. **Nothing can export sound** (medium, known: `movie` says "No sound yet"). To hear the
   demos without a sound card, `tools/reedloom_render.py` runs the app inside
   `gay-engine test`, gets the effects out through a failing check (a test can't print:
   `println` output is swallowed), and mixes them in numpy the way the engine's mixer
   does. An app that makes music should be able to bounce it to a WAV.
5. **The muted log is thin** (low, not filed). `shot` and a run without a device print
   `[sound] kick` and `[sound] square id=v5-1-0 loop`, without the tick, volume, pitch or
   the steering of a voice, so a recording can't show what was played. The tests had to
   do it instead.
6. **The pitch clamp of 8** (low, documented). With one sample per wave the lead can't go
   past about C6; a second sample an octave or two up per wave would work around it.
7. **YAMLScript traps** (low, mostly known). `NS =: 16` defines `*ns*` (YS maps `NS` to
   the namespace var; the warning says `*ns* replaces clojure.core's *ns*`, which is hard to
   connect to `NS`). Again: a string containing `": "` on a code line breaks the YAML;
   `x =: cond:` with a block isn't allowed (each became a small function); a block
   `fn([a b]):` destructures. Each cost a run to find.
8. **A 404 in the browser console** (low, not filed): the web export asks for
   `game/scenes.json`, which an app without scenes doesn't have. Harmless, but it looks like
   an error in every check.

## Scored against the readiness audit (v2)

| Audit item | Seen in Reedloom |
|---|---|
| Speed on ysc | an app UI of 128 cells and 40 controls redrawn every tick costs about 2.4 ms; no speed problems |
| Sound | was the weakest part (fixed timbres from files, timing to the tick, a browser tempo that followed its frame rate); since 2026-12-05 the instruments are made in the game, steps are on time to the sample, and the browser catches up. Still missing: a filter or pitch ramp on a playing voice, and audio export |
| Saves and files | good: autosave in a slot, YAML files in `user://`, demo data in `data/` |
| Web export | runs on WebGL2 and WebGPU with the same picture; sound after the first click, as browsers require |
| Tests | 42 checks: the file format, the clock, envelopes, glide, choke, mute and solo, mouse and keys, undo, recording, saving, export and open |
| Known limits | a sequencer is possible and usable; a synth, sample-accurate timing and audio export are not |
