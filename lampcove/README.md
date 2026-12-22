# Lampcove

A harbour on a table, at the end of the day, made with GAY Engine to find out how far the
scene editor goes in 3D. Light its lamps and houses one by one. When the last is lit, the
lighthouse wakes and the boat sails home.

| | |
|---|---|
| Turn the table | Drag, arrows or WASD |
| Nearer, farther | Wheel, + and - |
| Light a lamp or a house, or put it out | Click it, or Tab to it and press Space or Enter |

## Made in the editor

Every entity in `scenes/cove.yaml`, the prefabs and the clips were made with
`gay edit lampcove`, in its window or through its `--cmd` commands; nothing in them was typed
into the YAML by hand. How that went is in [FRICTION.md](FRICTION.md).

- **Lamps** are the `post`, `cottage` and `tall-house` prefabs and the boathouse: an entity
  with the `lamp` script and the tag `lamp`. Their windows and glasses are children with the
  `glow` script and `listens: {lit: ['..'], out: ['..']}`, so each hears only its own house.
  Add another `post` anywhere and the evening waits for it too.
- **Light** comes from the scene file. Each window or glass has a `light` child beside it, a
  look `{light3d: true, range, color}` whose `shine` script brings `energy` up with its house.
  The engine draws eight point lights, and the cove uses all eight. The file's `sky` and `sun`
  are the evening; as the lamps come on, the code darkens them towards night.
- **Clips** (`animations/`) turn the mill's sails, the beam and the gulls, rock the boat and
  bring it home. The gulls are children of an entity that turns, so one clip flies all three.
- **The camera** is the entity `view`, a look `{camera3d: true, fov: 36, look-at: eye}`. The
  entity `eye` is what it looks at, and its props say from where it starts; turning the table
  moves `view` round it.

## The code

| File | What it does |
|---|---|
| `src/10-scripts.ys` | The scripts the entities name: lamp, glow, shine, lighthouse, beam, player |
| `src/20-table.ys` | Turning the table, choosing a lamp with the pointer or the keys, the dusk, the tick |
| `src/30-view.ys` | The scene and the words |

`gay test lampcove` lights every lamp, waits for the boat, and checks clicks and drags.

The meshes, icon and sounds are made by `tools/lampcove_mesh.py` (Pillow and numpy);
`--height x z ...` prints how high the island is at a point.
