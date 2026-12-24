# Glimmerward

A 3D spell sandbox made with GAY Engine to test its 3D effects. An apprentice's practice
yard sits on a cliff at dusk, with straw dummies to aim at and nine spells to try on them.
Every effect is built from the engine's own parts, with no effect editor and no art pack.
The parts are additive meshes and billboards, `ribbon` strips, 3D particle files played by
effect files (`vfx-play-3d`), `defshader` shaders on meshes and on ground decals
(`mesh-decal`), point lights and the built-in `post: bloom`. The sounds come from the synth
plugin. A mossy mound under one dummy shows the spells and their marks following the
ground. Crates and clay urns stand round the yard, and the spells break them. An old
watchtower of welded bricks stands at the back, a real physics body: the spells' blasts,
tornado and black hole push its bricks with force fields, and it comes down. The game runs
at 1920 x 1080.

| | |
|---|---|
| Pick a spell | 1-9, Tab, pad shoulders |
| Aim (the dashed ring on the floor) | the mouse, W A S D, left stick |
| Cast | click, Space, pad A |
| Turn the camera | Q and E, right stick, drag with the right button |
| Demo | V: the yard casts each spell in turn at the dummies |

## The spells

| Spell | What it is made of |
|---|---|
| **Cinder Seed** | A finishing move (`src/36-cinder.ys`). Rings of flame wind round the apprentice while the hand flares, with the camera close on them. The seed of fire flies in a high arc: a white core, an orange sphere with a rim shader, a soft glow, a point light and a trail of cel flame. Where it lands a pillar erupts, three great tongues of cel flame one inside the other (the `flame` shader on billboards), far taller than the dummies, with a dome of flame, tongues round the burnt patch and a shock ring over the flagstones, and the camera is flung back and up. At the peak the picture holds for a moment in two inks. Then the pillar sinks and a column of toon smoke (`smoke-cloud`, lit orange from below at first) climbs from the scorched patch, whose embers cool. |
| **Rime Crown** | A finishing move (`src/37-rime.ys`). A ring spins round the hand, and a stream of mist (a ribbon with the `mist` shader) and glinting chips of ice jets to the target, the camera low behind it. A ring of spikes races out over the floor, which rimes over (the `frost` shader on the cast's decal). Then a crown of great crystals bursts up: a giant in the middle and two rings leaning out, each the same six-sided mesh made at the start with `mesh-make` and shaded flat, so the `ice` shader gives every facet one tone, a glint and an ink edge. At the peak the picture holds for a moment in two inks. Then the crown shatters into spinning shards and a ring of toon mist rolls out over the yard. |
| **Gale Coil** | A finishing move in four beats (`src/35-gale.ys`). The dusk dims and streaks of wind are drawn in over the floor to a circle of runes (a `gale-mark` shader on the cast's decal) while a gust runs from the hand. A cel-shaded funnel then shoots up: one mesh made at the start with `mesh-make` (a lathe of its outline), painted by the `gale-wall` shader in flat tones with ink lines, and an inside-out copy for the wall seen down its mouth; toon clouds (`gale-cloud` on billboards) crowd its rim and ribbons wind up it. The camera pushes in, is flung back and up, and circles. At the peak the picture holds for a moment in two inks, with everything it lifted held too. Then the funnel tears open, a ring of wind sweeps the yard and a blast throws what it held, leaving a scar of streaks. |
| **Hush Star** | A finishing move (`src/38-hush.ys`). The dusk goes dark and a black star far bigger than the dummies swells over a violet circle of runes: an unlit black sphere with a crisp white ring (`cel-rim`), a tipped disk in hard bands (`accretion-cel`), arms of light winding in and streaks dragged in from all round, bent by the `lens` post, while the camera creeps round it with its lens narrowing. The dummies lean in and props are drawn up to it. At the peak the picture holds for a moment in two inks. Then the star folds to a point and bursts in a spiked flash (`burst-star`) and a wide shock ring, and the screen's edges darken for a moment. |
| **Dawnlance** | A finishing move (`src/39-dawn.ys`). A circle of runes opens on the floor (`dawn-mark`) and four more open above it, one over the other and turning against each other (planes with the `rune` shader), while the camera drops low and looks up the stack. A lance with a head of gold facets (`gold-facet` on the crystal mesh) falls through them, each circle flaring as it passes. The screen goes white, and a pillar of light (cylinders with the `beam` shader and a white core) stands on the spot under a dome of veined light (`light-dome`); shards of light fly low over the floor, shock rings run out and the floor cracks with gold. The camera is flung back and round the pillar. At the peak the picture holds for a moment in two inks. Then the pillar thins away and the cracks cool. |
| **Thornward** | A finishing move (`src/34-ward.ys`). A green circle of runes flares, the floor cracks (`ward-mark`) and fourteen thorned vines burst out of it, twisting as they climb over each other into a dome: each is a tube with thorns made at the start (`mesh-make`), painted in flat greens with an ink edge (`vine-cel`). Leaves fly, panes of emerald light fill the gaps (`ward-hex` on a sphere) and the camera pulls back and round. A rose of light opens on the top (`rose` on a billboard) and the picture holds for a moment in two inks. When the ward ends the panes shatter into shards, each on its own path, and the vines fall open and sink while the camera is thrown back. |
| **Still Hour** | A wave of gold light spreads from where it is cast, and the world's clock stops: casts, broken props and the dummies hold still, and colour drains from the world (a `still` post shader). A clock face of runes (a plane with the `clock` shader) hangs over the yard. Then its hands spin backward and the world's clock turns back for 1.8 s while the screen's edges split into red and blue: casts made after the clock's new time are undone (effects stopped, marks freed), props broken after it are whole again, and casts still running play out again from there. Every cast and prop is drawn from its age on the world's clock, so this costs almost nothing. The hour runs on the real clock (`src/22-hour.ys`). Particles hold still while it lasts, and so does the physics world: it stops with the clock (`phys-time 0`) and plays back the same 1.8 s with it (`phys-rewind`), so a slab Sever cut off the mound slides back up into place and the mound is whole again. |
| **Sever** | A line of gold light is drawn across the yard through the aim (a ribbon, with a glint at its tip), square to the camera. When it is done the frame flashes for a moment to two inks, cream and deep indigo (an `impact` post shader), with a turning rune circle and speed lines over it (2D). Then a blade of light (a plane stood up along the cut with the `slash` shader) sweeps along the line, and props on it come apart, their pieces thrown away from the cut to either side (the props' own pieces). A cut across the mound really cuts it (the slice plugin's `slice-terrain`): the mound is a solid that is fixed ground in a physics world, and the slab on the camera's side, under a gentle sloping cut with a soil-coloured face, slides off it as a body (`src/24-ground.ys`). The mound mends 9 s after its last cut. |
| **Sunfall** | A dark sun gathers over the aim on a thin beam of light, with a ring of runes on the ground under it. Light streams round its rim: a `sunrays` post gathers what is bright on the way to the sun's place on screen (`screen-pos`). It kindles into a boiling sun (`sun-face`: cel fire bands over noise), falls, and the screen flashes. A dome of magma (`magma`: Voronoi crust cells with veins of fire that dim as it cools) swells over the spot while a ring of flame tongues burns round it, sparks fly, smoke rises (`sun-smoke`) and the ground is scorched. |

A cast in the state is only `{spell at t0 seed}`, plus an instance of its effect file
(`vfx/<id>.yaml`: when each particle system starts, where, and the sounds). Each spell's
view draws the rest from its age alone (`src/40-spells-view.ys`), so a replay or `shot` draws
the same frame every time. When a spell strikes (each has a strike time and a reach), the
dummies in reach rock back and glow in its colour, the camera shakes and its effect file
plays its sound. A spell with a mark makes it when cast: `mesh-decal` lays a grid on the
ground's heights (the floor, or the mound's heightfield), and the mark's shader draws on
it; the mesh is freed when the cast ends.

## Things that break

The engine can't cut a mesh, so each crate and urn is built from its pieces from the start.
A crate is six boards and three splinters, and an urn is ten shards. While a prop is whole,
it is drawn as one shape. When a spell breaks it, the view draws the pieces instead. Like a
cast, a broken prop in the state is only what broke it and when. Every piece's place is
worked out from its age: thrown pieces fall, bounce a few times on `ground` and slide to a
stop, then turn to lie flat. So a replay or `shot` draws the same frame every time.

| Spell | What it does to props in reach |
|---|---|
| Cinder Seed, Dawnlance, Sunfall | Blast them apart, away from the strike. |
| Rime Crown | Freezes them (ice tint and a rim-shader shell) and shatters them with the crown. |
| Gale Coil | Tears them apart and carries the pieces up the funnel, then flings them out. |
| Hush Star | Takes hold of everything within 3.4 m. The props shake and crack, and the pieces circle into the star, crushed smaller and darker. When it folds, it throws them out. |
| Thornward | Breaks nothing. A prop inside a standing ward can't be broken. |
| Sever | Cuts the props on its line: their pieces part to either side of the cut. Across the mound, it cuts the mound and the slab slides off. |

The watchtower at the back is 192 bricks, each welded to its neighbours (the structure
plugin), in the physics world. The spells push real bodies with force fields
(`phys-field`): Cinder Seed, Dawnlance and Sunfall blast where they land, Gale Coil is a
tornado that turns, draws in and lifts, and Hush Star pulls toward the star and blasts
when it folds. Welds the push overloads snap, and the tower comes down; its bricks and any
slab Sever cut are pushed the same way. The fields run on the physics world's clock, so
Still Hour holds them and winds them back with the rest. The tower stands again 12 s after
a weld last broke. In the demo, Gale Coil and Hush Star are cast in front of the tower and
Sunfall on it.

Each break plays an effect file (`vfx/crack-crate.yaml` or `vfx/crack-urn.yaml`): a synth
crack, a puff of dust and splinters or clay chips. After about six seconds the pieces sink
away and the prop grows back. The props are in `src/25-props.ys`.

## How it is made

- `src/10-yard.ys`: the yard, the ground's height (`ground`: the mound is a
  `mesh-heightfield` patch read back with `heightfield-height`), the camera (`cam3-orbit`)
  and aiming. `cam3-ray` from the mouse meets the floor plane, and the point is pulled in to
  the yard's edge.
- `src/20-spells.ys`: the nine spells as data, casting (`vfx-play-3d` and the mark's
  `mesh-decal`), and strikes on the dummies.
- `src/30-shaders.ys`: the shaders, with value noise (`vnoise`) and flat fire bands (`fire-bands`) as `defshader-fn` helpers. The ground marks (`rune`, `frost`, `scorch`) work from
  `uv`, which a decal lays out as a `plane` does. The rest use the mesh-only inputs `world-normal`, `view-dir` and
  `world-pos` for rims and the beam's bright middle.
- `src/25-props.ys`: the crates and urns, what each spell does to them, and their pieces' paths.
- `src/40-spells-view.ys`: each spell's view.
- `src/50-play.ys`: one update, and the demo.
- `src/60-view.ys`: the sky, the yard, the dummies, the props, the apprentice, the effect
  files' particles (`vfx-view(s "3d")`), the spell bar, the lens and bloom (in a group with
  the world, so they leave the HUD alone). The sky and HUD are laid out on 640 x 360 and scaled by `U` (3), and the text uses the Outfit font.
- `vfx/`: nine effect files, one a spell, and two for props breaking.
- `src/22-hour.ys`: Still Hour, which holds and turns back the world's clock.
- `src/23-sever.ys`: Sever's cut line, and which props are on it.
- `src/24-ground.ys`: the mound as solid ground in a physics world, cut by Sever, its slabs
  as bodies, and undone when Still Hour winds the physics world back past the cut.
- `src/26-tower.ys`: the watchtower (`structure-tower`), the force fields each spell
  starts, and where the mound's dummy stands once the mound is cut (a `phys-ray` down onto
  the ground that is left, not the uncut mound's height).
- `particles/`: thirteen 3D particle files (`3d: true`).
- `assets/` (a glow, a four-point spark, flagstones, straw, a crate face, planks, the icon) is
  made by `python3 tools/glimmerward_art.py glimmerward`, except the Outfit font
  (`assets/outfit.ttf`, SIL Open Font License, `assets/outfit-OFL.txt`), copied from the
  engine's samples.

## Running it

It needs the engine at rev a76e337 or later: 3D `blend: add` (ysengine #721),
ribbons (#722), 3D particle files (#723), shaders on meshes (#724), the synth's `formant`
vowels (#725), and from the friction below `cubic` and `back` eases (#733), `vfx-play-3d`
(#735), `mesh-decal` (#736), `post: bloom` (#737), and a post inside a group (#739) and
`depth`/`screen-pos` in post shaders (#741). Since 2026-12-11 it needs rev 77afa6c or later
for real physics in Still Hour and Sever: physics time and rewind (#799, #805) and the
slice plugin with `slice-terrain` (#808, #811).

```bash
gay run glimmerward      # play
gay test glimmerward     # the tests in tests/

# The demo, headless: casts every spell in turn.
gay script tools/make_input.ys out/gw.jsonl "1 v" "2400"
gay shot glimmerward --input out/gw.jsonl --out out/gw.png --at 250,600,900
```

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
