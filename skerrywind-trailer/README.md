# Skerrywind's trailer

Twenty seconds of [Skerrywind](../skerrywind/), made in the engine: the pictures, the lettering, the
wipes and the music are all drawn and played by GAY Engine, and `gay movie` writes the film. No
video editor.

```bash
gay script tools/skerrywind_trailer.ys                       # play it in a window
gay script tools/skerrywind_trailer.ys film                  # out/skerrywind-trailer.mp4, 1920x1080, 60 fps
gay script tools/skerrywind_trailer.ys film out/4k.mp4 6     # the same at 3840x2160
```

`GE=path/to/gay` uses another engine binary. Filming needs `ffmpeg`.

## How it works

1. The tool lays this folder over a copy of the game, so the world, the hero and the lighthouse are
   drawn by the game's own code and change with it.
2. The autopilot plays the course once without a window. Every update's hero (place, pose, face,
   kites) goes on a tape, `data/run.json` in the copy.
3. The trailer reads the tape instead of playing. A shot is a stretch of tape with its own camera and
   speed, so a jump can be filmed again from below at a quarter of the speed.

| File | What is in it |
| --- | --- |
| [`data/shots.yaml`](data/shots.yaml) | the film: every shot's camera, speed, look and word, the lines of type, the wipes and the sound cues |
| [`src/70-tape.ys`](src/70-tape.ys) | the tape |
| [`src/75-shots.ys`](src/75-shots.ys) | cameras, light and sky, the beacon's beams |
| [`src/80-motion.ys`](src/80-motion.ys) | letters standing in the world, lines of type, the title, the kite and stripe wipes |
| [`src/85-music.ys`](src/85-music.ys) | ten bars at 120 beats a minute, from the synth plugin |

What isn't as in the game: the sky is a smooth gradient, the sun casts real shadows, and the dawn and
dusk light are the trailer's. Moves, places and sizes are the game's.

[FRICTION.md](FRICTION.md) lists what the engine lacked for this.

The font is [Dela Gothic One](https://github.com/syakuzen/DelaGothic) (SIL Open Font License,
[`assets/dela-OFL.txt`](assets/dela-OFL.txt)), cut down to Latin letters.
