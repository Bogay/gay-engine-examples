# Thrumwood: friction log

What building a rhythm game showed about GAY Engine's timing, used the way an outside
developer would (the engine built from ysengine main at 5d95b21, nothing changed in the
engine for the game). Same machine as the other examples: Linux x86_64 cloud container, 4
cores, no GPU (lavapipe on the desktop, SwiftShader in Chromium), no sound card.

The question the game answers: can a rhythm game judge presses against music the game makes
itself, on the desktop and in the browser? **Yes, with its own clock.** The synth plugin makes
every sound, `"at"` puts each bar on the exact time the game's clock says, and a calibrated
offset covers the rest. Three gaps remain (2 to 4 below, ysengine #750, #751, #752); none
stops the game, but all three cost a rhythm game accuracy it would like to have.

## Numbers

| What | Measured |
|---|---|
| Game size | 871 lines of YS in `main.ys`, `src/` and tests (594 without comments and blank lines; 84 in tests), 3 songs in `data/songs.yaml` (130 lines of notes and synth parameters), no images or sound files |
| Rendering a bar | about 80 ms per pattern (drums, bass, lead and a pad chord, 2.4 s of 32 kHz samples): 400 ms for Mossgate Reel's five patterns. The title screen renders the chosen song one bar a tick, so starting a song has nothing left to wait for |
| The autopilot's song (2,200 updates) | 0.9 ms per update headless (release), view included; 150 notes, every one perfect |
| Browser, headless Chromium (offscreen, `tools/web_check.mjs --press p --ticks 800`) | ready 1.4 s on WebGL2, 1.2 s on WebGPU; 1.5 ms per update on WebGL2, 1.8 ms on WebGPU; the two renderers draw the same pixels, and they match the desktop's frame (mean difference 0.004 of a level) |
| Browser timing (sound on, `AudioBufferSourceNode.start` hooked) | the count-in's clicks 0.536 s apart and the bars 2.1429 s apart, as 112 bpm says, each started 0.19 s ahead of its time; one bar 77 ms late after a hitch (2 below) |
| Web export (`bundle --web`) | 19 MB, 26 files |
| Tests | 20 checks in `tests/thrumwood.ys`: the songs' lines, the chart worked out from them, Easy, a press on the note, a late press, a missed note, a hold kept and one let go, calibration from taps 80 ms late, the autopilot finishing a song |

## What worked well

- **`"at"` makes music from one-shots.** Each bar of the song is one sound started with
  `"at"` set to where its first step falls on the game's clock, a bar ahead of time. The
  bars meet exactly (2.1429 s apart in the browser, to the sample), so the soundtrack can be
  made of bars like a tracker's patterns instead of one long sound, and the game always
  knows which bar is playing.
- **The synth plugin is a whole band.** Square leads with unison, a resonant saw bass, an FM
  bell, a choir pad with `formant`, drums from a falling sine and filtered noise: three songs
  in three styles from a page of numbers, with no sound files to ship. Because the chart is
  worked out from the same notes, the music and the chart can't drift apart while editing.
- **Determinism pays off.** The clock is the sum of `dt`, so tests can play a song press by
  press (`test-step`), and the gallery's screenshot and `gay-engine movie` show the autopilot
  exactly as it plays. `movie` mixes the sound in step with the frames, which is how the bar
  timing was checked on the desktop without a sound card.
- **Input actions with pads and touch.** `input.yaml` names the four lanes once, with keys,
  a pad's d-pad and face buttons, and touch buttons over the lanes; `input-actions` with
  the last result gives exact releases for holds.

## Gaps

1. **(Not a gap, a choice.) The game keeps its own clock.** `input.music` exists for timing
   to music, but see 2. The game's clock is the nominal tick time, the same time `"at"`
   counts from, and a press is judged at the time of the tick it arrives in.

2. **`music` can't play a sound made with `sound-make`** (ysengine #750). The music effect
   only looks in `assets/`, so a soundtrack the synth renders can't be the music, and the
   game gets no `input.music.pos`: no clock that follows the audio itself. With it, the
   game could render the whole song once and judge against the real playing position.

3. **After a stall the `"at"` timeline moves later for good, and the game can't tell**
   (ysengine #751). The engine maps tick time onto the audio clock 50 ms ahead; a tick that
   arrives too late sets the mapping again from there. In the browser one bar came 77 ms
   late after a hitch, and every bar after it kept that delay, so for the rest of the song
   "perfect" was 77 ms off. A sequencer doesn't mind; a rhythm game judges on its own clock
   and does. Either an `input` field with the shift, or 2, would fix it.

4. **Presses have no time within their tick** (ysengine #752). A press is known only to the
   tick, 16.7 ms at 60 ticks a second, and on the desktop ticks of one frame run in a burst,
   so to the frame. Perfect is ±45 ms here, so the rounding is a third of the window.
   Calibration takes the average lateness out; the spread stays.

5. **A sound playing as a voice can't simply be restarted.** The same id with the same sound
   steers the voice instead of starting it again, so bar after bar of the same pattern can't
   be one voice id. Bars are one-shots instead, which nothing can stop: Esc during a song
   leaves the bar already started playing to its end (at most a bar). An `"restart" true`
   on a voice, or stopping one-shots by name, would do. Small; not filed.

6. **Rendering music costs YS time.** A bar is about 40 parts, each a vector of samples that
   comes back to YS from `synth-tone` and goes out again to `synth-mix` and `sound-make`:
   about 80 ms a bar. Spreading it over the title screen's ticks hides it. A synth call that
   renders a whole sequence (notes and times in, samples out) would skip the round trips.
   Not filed: fine for now.

7. **YAMLScript traps hit, all caught at load or by `gay-engine lint`**: `x =: loop [...]:`
   and `for [...]:` with a block body (a YAML mapping inside a value: make a `defn` and call
   it, or use `for([...] expr)`), `hash-map:` with `"key" value` lines (not YAML: use a
   multi-line `hash-map(...)` call), `else` as the last test of a `cond(...)` call (`true`
   works), `: ` inside a string on a code line, and `words("")` giving `[""]`. Also a slip of
   my own: a TTF font's `size` is pixels, while the bitmap font's is multiples of 8, so the
   first screenshot's text was tiny.

## Next steps

- If #750 lands, render each song as one sound, play it as the music and judge against
  `input.music.pos`; that also takes care of #751. With #752, judge each press at its own time.
