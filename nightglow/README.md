# Nightglow

A bullet heaven made with GAY Engine as a readiness test. A lantern wisp holds out
until dawn in a field full of gloom. The wisp fires motes of light at the nearest gloom
by itself; the player only moves it, picks up the shards the gloom leaves, and at each
level picks one of three upgrades. Survive five minutes.

| | |
|---|---|
| Move | arrows, WASD, d-pad, left stick |
| Pick an upgrade | arrows and Enter, or the mouse |
| Pause | Esc, P, pad Start |

The title menu also has **Watch the wisp** (an autopilot plays a normal night) and
**Stress test** (the autopilot plays late in the night with upgrades and can't lose, to
measure the engine with thousands of gloom on screen).

Gloom: the plain gloom from the start, quick mites after a minute, big brutes after two,
and a surge (a whole ring at once) every minute. Upgrades: more motes a volley, faster
fire, piercing, harder hits, embers that circle the wisp, a pulse, speed, shard reach, and
Rekindle (all your light back).

## What it uses

- **The spatial plugin** (`requires: [spatial]`): one `spatial-grid` of the gloom an update;
  each mote, ember and the pulse ask `grid-near` who they hit, and the wisp asks who
  touches it (`src/30-fire.ys`).
- **Batching**: the gloom, motes, shards and embers are one `sprites` command each; the
  ground is one repeating sprite.
- **VFX**: `vfx/pop.yaml` (a burst of `particles/motes.yaml`, coloured per kind) when gloom
  dies, `vfx/pulse.yaml` (a burst of sparks) for the pulse.
- **Signed distance fields** (`requires: [sdf]`, `src/45-light.ys`): the night is a veil
  over the field with holes cut where the wisp and its embers shine, melted together
  (`smooth-union`) and softened by a glow; it thins towards dawn. The pulse is a glowing
  ring that grows out, and the lance a glowing capsule. The lance's hit test asks the same
  capsule the shader draws (`sdf-inside?` with the foe's radius; the bright core is drawn
  at half that width and the glow fills out to it).
- **juice**: screen shake and a red flash when the wisp is hit.
- **rng**: seeded spawns, kinds by weight, shuffled upgrade choices.
- **ui kit** menus, the scene stack (the upgrade choice and pause are pushed over the
  run), and a save of the best night.

## Running it

```bash
gay-engine run nightglow                 # play
gay-engine test nightglow                # the tests in tests/
```

`assets/` is made by `python3 tools/nightglow_art.py nightglow`.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
