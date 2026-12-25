# Croftway

The first step of an online exhibition: a path between plots, each one developer's own. A
plot is a folder of data, `assets/plots/<id>/`, and nothing in it is code. There is no server
yet; the four plots are files in this game.

| | |
|---|---|
| Walk, run | W A S D, Shift |
| Look | the mouse (click to hold the pointer), or the left and right arrows |
| See it from above, and back | V: a figure walks (W A S D, or hold the mouse button), the left and right arrows turn the camera, the wheel brings it nearer |
| Look at a picture | E |
| The first page again, change language | H, L (it starts in Traditional Chinese) |
| Change how moods show | M: on each plot, or over the whole picture |
| Spend less on the moods | P: full, near only (what is far off stays plain, in haze), or off |
| Arrange the plot you stand on | Tab, then `[` `]` pick a model, R turns it, `-` `=` size it, Space sets it down, X takes the nearest away |

Run it with `gay run croftway`. What you arrange is written to `user://plots/<id>/plot.yaml`,
which is read instead of the plot's own file from then on.

## A plot

`plot.yaml` holds whole numbers only: centimetres from the plot's middle (+z is the side at
the path) and degrees. A plot is 32 m square.

```yaml
kind: plot
format: 1
title: The Clockhouse
by: Bogay
licence: CC-BY-4.0
ink: '#c0584a'                 # the sign's colour
ground: grass                  # grass, meadow, sand, cobble or moor
mood: {style: watercolour, strength: 90, light: day}
place:
- {model: clock-tower, at: [-700, 0, -800], turn: 20, size: 100}
exhibits:
- {title: Gearyard, text: 'Bring six gears back', picture: gearyard.png, at: [-700, 0, 420], turn: 35}
lamps:                         # up to 4, lit when the plot is dark
- {at: [-120, 255, 480], reach: 900}
words:                         # the plot's texts in other languages, by the text above
  zh-TW:
    'The Clockhouse': '鐘樓工坊'
```

- `models/<name>.yaml` are models as the editor's Model tool writes them. A material's
  `texture` names a pattern of the street's (`PATTERNS` in `src/20-made.ys`): boards, stone,
  tiles, plaster, brick, leaf, water, or `glow` for what gives its own light.
- A style (`none`, `watercolour`, `woodblock`, `comic`, `storybook`) is a place on the dials of
  one post shader (`src/30-mood.ys`), so moods blend and several show in one picture.
- `plot-problems` and `model-refused` (`src/40-plot.ys`) hold the limits.

## How it is made

- The models come when the player is within 30 m of a plot and go when it is 36 m behind. They
  are made from their source as the game runs, some solids a tick (`job-step`).
- The street's own texts are in `lang/`. `tools/font.py` cuts Noto Sans TC (OFL) down to the
  Chinese letters in use; run it again when a text changes.
- `src/60-above.ys` is the view from above: a camera with a fixed slant behind a figure. What
  stands between the two has a round hole (`croft/open` in `src/20-made.ys`).
- `tools/plots.py` writes the models. The pictures are the games' gallery shots at 640 by 360.
- `plugins/town/` is Stallrow's copy of Eaveline's.
