# Gearyard: friction log

What building Gearyard showed about animated glTF characters in GAY Engine, used the way an
outside developer would (an engine built from ysengine main at 25959a6, which merged
[ysengine#669](https://github.com/Bogay/ysengine/pull/669), which added `anim` to `mesh`
draws; checked first on the PR branch 14d18dd). The point of this game is a rigged character from a real
asset file: clips, crossfades, emotes and several characters at once. Same machine as the
other examples: Linux x86_64 cloud container, 4 cores, no GPU (lavapipe on the desktop,
SwiftShader in Chromium).

## Numbers

| What | Measured |
|---|---|
| Game size | 527 lines of YS (382 without comments and blank lines; 69 more in tests); 460 KB of assets, all the robot |
| The autopilot's whole run (title to the win, about 950 updates) | 0.8 ms per update headless with the view, 0.68 ms of it YS; most of the YS is reading input actions |
| Posing one robot (7,214 vertices, the engine, release build) | 0.09 ms; five robots in view are five poses a frame unless they share clip, time and weight |
| Browser, headless Chromium, WebGL2 (`bundle --web`) | the same picture as the desktop; WebGPU can't render headless in this container |
| Web export | 18 MB, 26 files |
| Tests | 24 checks in `tests/gearyard.ys`, the autopilot's whole run included |

## What worked

- **Importing the character was nothing**: the `.glb` went into `assets/`, `mesh: robot`
  drew it in its bind pose, `anim: Walking` animated it. No conversion, no import step, no
  per-bone code.
- **Crossfading is just data**: a two-item `anim` list with weights. The clip player is 60
  lines of YS, and the state stays small (names and numbers), so replays and tests see the
  same poses.
- **Mixed rigs**: the robot's body parts are separate meshes parented to bones and only the
  hands are skinned; both move together.

## Friction

1. **A `pick` effect returned from `init` gets no answer** ([ysengine#670](https://github.com/Bogay/ysengine/issues/670)). The game first asked for the
   clip lengths in `init` and never heard back; asking from `update` works. Nothing said
   so. (The pick answers are filled in for an update's input; init's picks seem to be
   dropped.) *Fixed in ysengine #677 (0.4): a pick from `init` is answered in the first
   update's input, and the game now asks there.*
2. **Clip lengths in tests.** `gay-engine test` has no renderer, so `{"pick" "mesh"}`
   answers an error there and the game keeps its own table of clip lengths for it (and for
   the first frames in the browser, where the file is still loading). A `mesh-info`-style
   answer that only needs the file, not the GPU, would remove the table.
3. **One `loop` for the whole blend.** `loop: false` applies to every clip in an `anim`
   list, and a crossfade from a looping clip into a one-shot clip needs both; the game
   clamps one-shot times itself instead of using `loop`.
4. **Nothing can be held.** There is no way to ask where a joint is (the hand, the head),
   so the robot can't carry a gear or wear a hat; the gear just disappears when touched.
5. **Scene files can't play mesh clips.** In `scenes/*.yaml` a look's `anim` means a sprite
   clip from `animations/`, so a placed robot can't be told to dance from the editor; the
   band is drawn from code.
6. **Name clash, small**: the prelude already has `anim-play` and `anim-step` (sprite clips),
   so the game's first clip player shadowed them; lint caught it (`shadow-prelude`) and the
   functions became `player-*`.

## Update: animation graphs (ysengine #987 to #999)

The hand-written clip player is gone. Which clip plays when is now `animations/robot.yaml`, a
graph of the engine's `anim-graph` plugin, and the band has its own (`animations/band.yaml`,
`follow: mode`). What changed in the game:

- `src/20-anim.ys` went from an 84-line clip player (crossfades, one-shot clips, clip lengths,
  asking the engine for them) to about 50 lines that step a graph and draw its layers. The
  robot's state machine (`robot-clip`, `clip-rate`, the ONCE set) is now a 37-line YAML file.
- Walking to running is a blend space with `sync: true` instead of a cut with a crossfade, so
  the feet stay in step through the change.
- The clip lengths are baked into the graph's file by the editor (`graph-bake`), so the pick
  from `init`, its retry and the fallback table are gone, and tests see real lengths.
- The editor's Graphs tool draws both graphs and lights the robot's state while playing.

One thing to know: a state only `ag-go` reaches is reported by `ag-check` as unreachable,
so the win's dance is a trigger from any state (`from: '*'`) instead.
