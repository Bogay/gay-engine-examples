# Friction

What the engine made hard while this was built.

- The mouse's `x` and `y` are fractions of a pixel in a window, a browser and a recording, and
  `get(rows quot(y 16))` with a fraction finds nothing and says nothing. A test that wrote
  `{"mouse" {"x" 40 "y" 80}}` passed while every real click was lost. The game now rounds the
  position where it reads it. A lint hint on `get` of a vector by a number that may be a fraction,
  or whole pixels from the engine, would have shown it.
- `text-wrap` on the two text panels every frame took the view from 0.9 ms to 2.6 ms a tick (cloud CPU).
  It is fast enough here, but a game with more text would have to keep the wrapped text in its state.
- Lint caught three names that shadow core functions (`sum`, `say`, `key`) before they did harm.
