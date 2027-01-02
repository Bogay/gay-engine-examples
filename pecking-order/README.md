# Pecking Order

A merge queue on your desktop, as pigeons that wait in a row. Each pull request in
[GAYtekeeper](https://github.com/Bogay/ysengine/tree/main/apps/gaytekeeper)'s queue is one. The one at
the front, by the lamp, is being tested, and the ring over its head fills up in the time a test
usually takes. When it is merged it flies away and the others move up. One that failed stands apart
and hangs its head.

```bash
gay run pecking-order --mute &
```

- **Point at** a pigeon to read what it is called, how it is doing and why it failed.
- **Click** it to open its pull request. A failed one leaves once you opened it, or after 12 hours.
- **Click** a plank to open the queue's own page.
- **Drag** the panel anywhere. It remembers where (`saves/main.json`).
- **Right click** quits.

The lamp is amber while a pull request is tested, red while a failed one stands there, and green for
a moment after a merge. `+4` means that four more wait than the plank holds.

## Another queue

It asks `/queue.json` of Bogay's GAYtekeeper every 30 seconds. For your own:

```bash
gay run pecking-order --mute --server queue=https://gaytekeeper.example.workers.dev
```

It shows the first three repositories of it. "Out of touch" on a plank means that the last two
questions got no answer; one from before `/queue.json` was added gives none at all.

## Where it works

It is a [floating window](https://github.com/Bogay/ysengine/blob/main/docs/game-api.md): on Hyprland,
Sway, COSMIC and KDE Plasma it stays above the others and only the part with pigeons takes the mouse.
Elsewhere (X11, Windows, macOS, GNOME) it is a clear window of 460 x 424 pixels that takes it
everywhere. It was tried on Sway only. It needs an engine with `window: {floating: true}`, which came after 0.8.0.

## Files

- `src/10-queue.ys`: what the queue says, as pigeons; `20-flock.ys`: how they move; `30-look.ys`: how
  it is drawn.
- `plugins/pigeon/` is a copy of [Squab](../squab)'s, made by `gay pkg add`. Change it there, then run
  `gay pkg update pecking-order`.
- `assets/outfit.ttf` is the Outfit font (SIL Open Font License, `assets/outfit-OFL.txt`).
