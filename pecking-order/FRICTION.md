# Friction log

What was missing, broken or unclear in the engine while making Pecking Order.

## Gaps

- A game can't tell that the mouse left its window: `input.mouse` keeps the last place. The panel
  takes a pointer that has rested for 8 seconds as gone, so a card stays that long.
- `gay run` has no way to start a game when you log in, which a panel wants. The desktop's own
  autostart does it.
