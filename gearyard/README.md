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
- **Crossfades** (`src/20-anim.ys`): each character keeps a small clip player in the state,
  `{clip, t, prev, pt, fade}`. A change of clip keeps the old one playing for 0.2 s and draws
  both, `anim: [[old t (1 - k)] [new t k]]`, so Idle eases into Walking and Running into
  Jump instead of snapping. The HUD shows the blend as it happens.
- **Clip speed follows the feet**: Walking and Running play faster or slower with the robot's
  speed. One-shot clips (Jump, the emotes) stop on their last frame; looping ones wrap.
- **Clip lengths come from the engine**: the game asks once with
  `{"pick" "mesh" "mesh" "robot"}` and uses the answer to know when an emote is over. Until
  it answers (and in `gay-engine test`, which has no renderer) it uses its own table.
- **The yard is plain YS**, no physics engine: crates are boxes the robot can't walk into
  below their top, it stands on the highest top under its feet, and steps up the low stage.
  So everything, the whole autopilot run included, is checked by `gay-engine test`.
- **The band** dances on the stage; within three units of one of them it turns and waves
  (both crossfaded the same way). When the last gear is found everyone nods and the robot
  dances.

## Running it

```bash
gay-engine run gearyard          # play
gay-engine test gearyard         # 24 checks, the autopilot run included
gay-engine script tools/make_input.ys /tmp/watch.jsonl "30" "1 v" "1000"
gay-engine shot gearyard --input /tmp/watch.jsonl --out /tmp/gearyard.png
```

It needs an engine with animated glTF meshes: ysengine main at 25959a6 or later ([ysengine#669](https://github.com/Bogay/ysengine/pull/669)).

## Credits

`assets/robot.glb` is **RobotExpressive** by [Tomás Laulhé (Quaternius)](https://quaternius.com),
released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), as found in the
three.js examples (`examples/models/gltf/RobotExpressive`, with face morph targets added by
Don McCurdy, which this game doesn't play). CC0 asks for no credit; it is given anyway.
