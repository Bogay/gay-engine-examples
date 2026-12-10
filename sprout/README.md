# Sprout

A short platformer in three levels, made with GAY Engine as a readiness test. A seed
sprout runs and jumps through a meadow, a quarry and a dark tower, picking up seeds and
hopping on slugs, to reach the flag at the end of each level.

| | |
|---|---|
| Move | arrows, WASD, d-pad, left stick |
| Jump | space, Z, up, pad A (hold for a higher jump) |
| Pause | Esc, P, pad Start |

Options (from the title or the pause menu) set the master, music and sound volumes and
rebind the keys; both are saved for the player.

## What it uses

- **Physics**: the hero is a Rapier `character` body moved with `phys-move`; crates are
  dynamic bodies it pushes; lifts are kinematic bodies driven by velocity. Ground tiles
  become fixed boxes, one per run of solid cells in a row (`src/10-level.ys`).
- **Tilemaps and scene files**: `scenes/level*.yaml`, each with a `back`, a `ground` and a
  hidden `things` layer (markers for seeds, slugs, checkpoints and the flag), parallax
  image layers, the scene camera, and lights in the tower (`ambient` plus a light look on
  the hero).
- **Aseprite**: `aseprite/hero.json` is an Aseprite sheet export (tags and a pivot slice);
  the editor's `aseprite-import` made `assets/hero.atlas.json` and `animations/hero-*.yaml`.
- **Scene stack**: title, level select, play, pause and options pushed over play, the
  level-clear card, the ending; fades between them.
- **Saves**: `progress` (levels unlocked, best time and seeds per level) and `settings`
  (volumes); rebinds go to the input prelude's own slot.
- **Audio**: sound effects and a music loop, the player's volume groups.
- **Input**: `input.yaml` actions with keyboard and gamepad bindings, jump buffering and
  coyote time, the ui kit's rebinding list.

## Running it

```bash
gay-engine run sprout              # play
gay-engine test sprout             # the tests in tests/
gay-engine bundle sprout --out sprout.zip
```

The art and sounds come from `tools/sprout_art.py` and the levels were first drawn in
`tools/sprout_levels.ys` (see their headers). [FRICTION.md](FRICTION.md) is what building
it taught us about the engine.

`tools/sprout_bot.py` searches for a playthrough of a level by running `gay-engine shot`
on short input steps; it writes the best recording it found (try `replay` on it).
