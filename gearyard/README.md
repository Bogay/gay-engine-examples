# Gearyard

A small 3D yard with an animated glTF character, made with GAY Engine to test skeletal
animation: a rigged robot imported from one `.glb` file, its clips played and blended by the
engine. Six gears have rolled off the workbench; walk, run and jump onto the crates to bring
them back while the robot band on the stage dances (and waves when you come close).

| | |
|---|---|
| Walk | W A S D, left stick (where the camera looks); hold Shift or pad B to run |
| Jump | Space, pad A |
| Emotes | 1 wave, 2 thumbs up, 3 nod, 4 or F punch |
| Camera | arrows, Q and E, right stick |

On the title, Enter starts and **V watches a run**: an autopilot collects every gear through
the same controls a player has, in about 15 seconds. The tests and the screenshots use it.

## How it is made

- **The robot is one glTF file** (`assets/robot.glb`): 7,214 vertices, three material
  colours, a skeleton of 43 joints with the body parts hung on bones and the hands skinned,
  and 14 clips (Idle, Walking, Running, Jump, Wave, Punch, Dance and more). The game never
  touches a bone: it draws `{mesh: robot, anim: Walking, time: t}` and the engine samples the
  clip and skins the mesh. Five robots share the file.
- **Animation graphs** (the engine's `anim-graph` plugin): which clip plays when is data,
  `animations/robot.yaml`, not code. The game sets the robot's params (speed, on the ground,
  stride rate) and fires triggers (jump, the emotes, dance); the graph picks the states, and
  `src/20-anim.ys` steps it (`ag-step`) and draws its layers (`ag-layers`) as the mesh's
  `anim: [[clip time weight] ...]`. Every change crossfades, an interrupted fade never snaps,
  and the HUD shows the blend as it happens. Open the editor's Graphs tool to see the graph.
- **Walking eases into running**: the move state is a blend space on speed, Walking and
  Running on one phase so the feet stay in step, played faster or slower with the robot's
  speed. One-shot clips (Jump, the emotes) stop on their last frame; looping ones wrap.
- **Clip lengths are in the graph's file**, baked from the `.glb` by the editor
  (`gay edit . --cmd '{cmd: graph-bake, graph: robot, mesh: robot}'`), so the game needs no
  answer from the renderer and `gay test` sees the same numbers as a play.
- **The band** follows its own small graph, `animations/band.yaml`, whose state the game
  names (`follow: mode`): dance, wave, or nod.
- **The yard is plain YS**, no physics engine: crates are boxes the robot can't walk into
  below their top, it stands on the highest top under its feet, and steps up the low stage.
  So everything, the whole autopilot run included, is checked by `gay test`.
- **The band** dances on the stage; within three units of one of them it turns and waves
  (crossfaded the same way). When the last gear is found everyone nods and the robot dances.

## Running it

```bash
gay run gearyard          # play
gay test gearyard         # 28 checks, the autopilot run included
gay script tools/make_input.ys /tmp/watch.jsonl "30" "1 v" "1000"
gay shot gearyard --input /tmp/watch.jsonl --out /tmp/gearyard.png
```

It needs an engine with the anim-graph plugin and its editor tool: ysengine main at 84b1aad or
later ([ysengine#999](https://github.com/Bogay/ysengine/pull/999)).

## Credits

`assets/robot.glb` is **RobotExpressive** by [Tomás Laulhé (Quaternius)](https://quaternius.com),
released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), as found in the
three.js examples (`examples/models/gltf/RobotExpressive`, with face morph targets added by
Don McCurdy, which this game doesn't play). CC0 asks for no credit; it is given anyway.
