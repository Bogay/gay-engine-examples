# Squab

A post pigeon that lives on your desktop. It walks along the bottom of the screen, pecks, preens,
flies up onto your windows and, when nothing happens for four minutes, sleeps. When a command of
yours tells it something, it flies out to the window you are using with a letter.

```bash
gay run squab --mute &
make; gay send squab build=$?          # "build ok", or "build failed (2)"
gay send squab tests=failed            # words do too
gay send squab say="Tea is ready"      # a line of its own
```

`gay send` comes with the engine. 0 and words such as `ok`, `done` and `passed` are good news, other numbers and words
such as `failed` and `error` are bad news, and anything else is a message. Good news leaves after
14 seconds; bad news stays until you click it, or until the next news with the same name.
Below a fullscreen window nobody sees the bird, so the news comes as a system notification.

To hear of every long command in bash, put this in `~/.bashrc`:

```bash
squab() { "$@"; local r=$?; gay send ~/games/squab "$1=$r"; return $r; }   # squab cargo test
```

- **Click** the bird and it coos, or puts the letter on top away.
- **Drag** it somewhere. It flutters down to the first window edge or the ground.
- **Right click** sends it away (it quits).

## Where it works

| Desktop | |
|---|---|
| Hyprland, Sway | All of it. `plugins/desk/desk.py` (Python 3, nothing to install) asks the compositor three times a second where the windows are. |
| Others with `wlr-layer-shell` (COSMIC, KDE Plasma), X11, Windows, macOS | It walks along the bottom of the screen and brings letters, but knows no windows. |
| GNOME on Wayland | It runs through XWayland, as above. |
| A web page | No: it has no desktop to walk on. It is left out of the gallery. |

It stays on the first screen. On Hyprland, Sway, COSMIC and KDE Plasma only the bird and its letter
take the mouse. Elsewhere it is a clear window of 280 x 194 pixels that takes it everywhere.

It needs an engine with `window: {floating: true}`, `gay send` and the `inbox` plugin, which came after 0.8.0.

## Files

- `src/10-places.ys`: where a bird can stand, from the windows; `20-bird.ys`: how it moves;
  `30-letters.ys`: what the news is; `40-look.ys`: how it is shown, with its letter.
- `plugins/desk/`: the process source that reads the windows. Its test is
  `python3 squab/plugins/desk/test_desk.py`.
- `plugins/pigeon/`: the bird's picture, drawn from shapes. [Pecking Order](../pecking-order) has a copy.
- `assets/outfit.ttf` is the Outfit font (SIL Open Font License, `assets/outfit-OFL.txt`).
