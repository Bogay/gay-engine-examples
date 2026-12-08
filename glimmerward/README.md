# Glimmerward

A 3D spell sandbox made with GAY Engine to test its 3D effects. An apprentice's practice
yard sits on a cliff at dusk, with straw dummies to aim at and six spells to try on them.
Every effect is built from the engine's own parts, with no effect editor and no art pack.
The parts are additive meshes and billboards, `ribbon` strips, 3D particle files played by
effect files (`vfx-play-3d`), `defshader` shaders on meshes and on ground decals
(`mesh-decal`), point lights and the built-in `post: bloom`. The sounds come from the synth
plugin. A mossy mound under one dummy shows the spells and their marks following the
ground.

| | |
|---|---|
| Pick a spell | 1-6, Tab, pad shoulders |
| Aim (the ring on the floor) | the mouse, W A S D, left stick |
| Cast | click, Space, pad A |
| Turn the camera | Q and E, right stick, drag with the right button |
| Demo | V: the yard casts each spell in turn at the dummies |

## The spells

| Spell | What it is made of |
|---|---|
| **Cinder Seed** | A seed of fire flies in an arc. It is a white core, an orange sphere with a rim shader, a soft billboard glow, a tapering ribbon trail and a point light. It bursts into an expanding additive sphere and a ground shock ring (a ribbon lying on the floor). Particles throw sparks (`cinder-burst`: lines and glows) and flames (`cinder-flame`). A `scorch` shader on a ground decal leaves a burnt patch whose embers cool. |
| **Rime Crown** | A `frost` shader on a ground decal grows six spikes. A ring of ice shards (lit cubes with an additive rim copy) springs up with an overshoot. Snow falls (`rime-snow`), then the shards burst into chips (`rime-shatter`). |
| **Gale Coil** | Three ribbons wind up into a funnel, rebuilt from the cast's age every frame. Dust whirls round it (`gale-dust`: `orbit` plus `trail`), and a ground ring wobbles. |
| **Hush Star** | A black unlit sphere sits inside a violet rim-shader shell. Two tilted ribbon rings spin around it. Motes are pulled in from a shell around it (`hush-pull`: negative `radial` speed). It folds up into a flash and a shock ring. |
| **Dawnlance** | A turning `rune` circle opens on the floor. A beam (a cylinder with the `beam` shader, plus a white core) drives down into it with an overshoot. Sparks splash up (`dawn-sparks`). |
| **Thornward** | A dome rises from a ring of thorns: a sphere with the `ward` shader (a lattice, a bright rim and a band that climbs it). Its lower half is hidden by the floor's depth. A green rune circle sits under it, and motes rise inside (`ward-motes`). Its strike is sung: a choir chord from detuned saws through the synth's `formant` vowels. |

A cast in the state is only `{spell at t0 seed}`, plus an instance of its effect file
(`vfx/<id>.yaml`: when each particle system starts, where, and the sounds). Each spell's
view draws the rest from its age alone (`src/40-spells-view.ys`), so a replay or `shot` draws
the same frame every time. When a spell strikes (each has a strike time and a reach), the
dummies in reach rock back and glow in its colour, the camera shakes and its effect file
plays its sound. A spell with a mark makes it when cast: `mesh-decal` lays a grid on the
ground's heights (the floor, or the mound's heightfield), and the mark's shader draws on
it; the mesh is freed when the cast ends.

## How it is made

- `src/10-yard.ys`: the yard, the ground's height (`ground`: the mound is a
  `mesh-heightfield` patch read back with `heightfield-height`), the camera (`cam3-orbit`)
  and aiming. `cam3-ray` from the mouse meets the floor plane, and the point is pulled in to
  the yard's edge.
- `src/20-spells.ys`: the six spells as data, casting (`vfx-play-3d` and the mark's
  `mesh-decal`), and strikes on the dummies.
- `src/30-shaders.ys`: the shaders. The ground marks (`rune`, `frost`, `scorch`) work from
  `uv`, which a decal lays out as a `plane` does. The rest use the mesh-only inputs `world-normal`, `view-dir` and
  `world-pos` for rims and the beam's bright middle.
- `src/40-spells-view.ys`: each spell's view.
- `src/50-play.ys`: one update, and the demo.
- `src/60-view.ys`: the sky, the yard, the dummies, the apprentice, the effect files'
  particles (`vfx-view(s "3d")`), the spell bar and bloom.
- `vfx/`: six effect files, one a spell.
- `particles/`: eight 3D particle files (`3d: true`).
- `assets/` (a glow, a four-point spark, flagstones, straw, the icon) is made by
  `python3 tools/glimmerward_art.py glimmerward`.

## Running it

It needs the engine at rev 7d2afc8 or later (0.4.0): 3D `blend: add` (ysengine #721),
ribbons (#722), 3D particle files (#723), shaders on meshes (#724), the synth's `formant`
vowels (#725), and from the friction below `cubic` and `back` eases (#733), `vfx-play-3d`
(#735), `mesh-decal` (#736) and `post: bloom` (#737).

```bash
gay-engine run glimmerward      # play
gay-engine test glimmerward     # the tests in tests/

# The demo, headless: casts every spell in turn.
python3 tools/make_input.py out/gw.jsonl "1 v" "2400"
gay-engine shot glimmerward --input out/gw.jsonl --out out/gw.png --at 250,600,900
```

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
