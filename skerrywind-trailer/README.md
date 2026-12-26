# Skerrywind's trailer

Twenty seconds of [Skerrywind](../skerrywind/), made in the engine: the pictures, the lettering, the
wipes and the music are all drawn and played by GAY Engine, and `gay movie` writes the film. No
video editor. It is a film of the engine's `film` plugin, which plays a recording of the unchanged
game and points its own cameras at it.

Run these from the repository's top folder:

```bash
gay run skerrywind-trailer      # preview: space pauses, drag the bar, arrows step a frame
gay movie skerrywind-trailer --from 0.1 --to 20.1 --scale 3 --out out/skerrywind-trailer.mp4  # 1920x1080
```

`--scale 6` makes 3840x2160. Filming needs `ffmpeg`.

The `film` plugin is newer than GAY Engine 0.7.0: until the next release, build the engine from its
main branch.

## How it works

`run.jsonl` is a recording: four seconds of the title screen, then `V`, which starts the game's own
autopilot. A shot is a stretch of that run with its own camera and speed, so a jump is filmed again
from below at a quarter of the speed. When the game's course or autopilot changes, record it again:

```bash
gay script tools/make_input.ys skerrywind-trailer/run.jsonl "239" "1 v" "3250"
```

The one here is the same with its empty inputs written as `{}`.

| File | What is in it |
| --- | --- |
| [`data/trailer.yaml`](data/trailer.yaml) | the film: every shot's camera, speed, light and word, the lines of type and the sounds |
| [`main.ys`](main.ys) | the film plugin's three calls, and what lies over the picture |
| [`src/10-motion.ys`](src/10-motion.ys) | letters standing in the world, the beacon's light, the title's kite, the wipes |
| [`src/20-music.ys`](src/20-music.ys) | ten bars at 120 beats a minute, from the synth plugin |

What isn't as in the game: the sky is a smooth gradient, the sun casts real shadows, and the dawn and
dusk light are the trailer's. Moves, places and sizes are the game's.

The first version (December 2026) copied the game's code and drew the shots from a tape of the hero's
moves. [FRICTION.md](FRICTION.md) lists what the engine lacked then, and what the film plugin made
of it.

The font is [Dela Gothic One](https://github.com/syakuzen/DelaGothic) (SIL Open Font License,
[`assets/dela-OFL.txt`](assets/dela-OFL.txt)), cut down to Latin letters.
