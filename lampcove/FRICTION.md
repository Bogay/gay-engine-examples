# Lampcove: friction log

Lampcove was made to use the scene editor for real in 3D: a diorama whose entities, prefabs and
clips were only touched through `gay edit`, in its window (under Xvfb, with a mouse and keys) or
with its `--cmd` commands. Engine main `26bcc66` (0.6.0). Linux x86_64 cloud container, 4 cores,
no GPU (lavapipe). [Bellmarsh](../bellmarsh/FRICTION.md) is the same exercise in 2D; what it
found is not repeated here.

What to fix first: **1, 2 and 3**. They make the 3D view hard to work in; 1 and 2 come from the
editor taking every entity for a box one unit wide.

## Numbers

| What | Measured |
|---|---|
| Entities | 37 in one scene, 5 prefabs, 5 clips; 16 more are children |
| Edited by hand in YAML | nothing |
| Code | about 250 lines of YS, 50 of tests |
| Per update, desktop headless | 3.7 ms of YS, view included, over 1,030 updates |
| Per update, headless Chromium | 4.3 ms on WebGL2, 5.5 ms on WebGPU, over 600 updates |

## Step by step

1. **First entities.** The island, sea and tray went in from `--cmd` as mesh looks, and opening
   the scene turned the 3D tool on by itself.
2. **Prefabs.** `add` with a `children:` map, then `prefab-from`, worked the first time, because
   Bellmarsh had taught it. Children that listen to `'..'` made each house light its own windows
   with no names to wire.
3. **Clips.** `anim-new` and `anim-key` with `[x, y, z]` keys turned the sails and sailed the
   boat. An `add` track lets the boat rock wherever it lies.
4. **Trees, in the window.** A pine dragged from Assets landed inside the hill (1). Its y was
   typed in the inspector; the arrows and the turn ring worked. The other ten pines and seven
   rocks went in from `--cmd`, at heights printed by the script that makes the island.
5. **Selecting.** Clicking the lighthouse chose nothing and clicking the mill chose the sea (2),
   so the entity list did the selecting.
6. **Play.** Clicking and dragging in the playing game worked, and found a bug that the test had
   missed (it pressed a key called `mouse`, which doesn't exist).

## Bugs

1. **Things dropped on the view don't land on what is under the mouse.** The docs say a mesh
   lands "on top of the entity under the cursor". `ed-assets-drop-pos` in
   `editor/src/53-assets.ys` takes each entity for a unit box at its `pos` times its `scale`.
   A pine dropped on the island got y 0.5, half the sea plane's `scale`, where the ground is
   0.65 and the hills 2. Nothing in the editor puts an entity on the ground below it either, so
   every height here was worked out outside.
   *Wanted: drop on the surface under the mouse (the mesh's triangles, or at least its bounds),
   and a key that sets the selection down on what is below it.*
2. **Clicking in the 3D view selects by the same unit boxes.** The lighthouse is 3.5 tall and
   only its foot can be clicked; the sea is a slab one unit thick over the whole table and wins
   most clicks. The docs promise "the mesh under the mouse, by its draw id", and
   `ed-3d-press` in `editor/src/52-3d.ys` does ask for that pick. The answer is dropped:
   `ed-on-pick` in `40-view.ys` only takes it for a drag marked `pending`, which the 3D press
   doesn't set. (Found by reading; not tried with a fix.) The outline is a unit box as well,
   the same size on a gull and on an island 14 wide.
   There is no way to lock the sea or the island against clicks.
3. **Assets forgets where you look from.** Orbit the 3D view, pick Assets, and the scene jumps
   back to the angle it opened at: `ed-3d-orbit` in `editor/src/52-3d.ys` reads the orbit from the
   state of the tool that is on, and Assets has none. There a right drag slides the finished
   picture as if it were 2D, and it is still off centre back in the 3D tool. So things can be
   dropped from one angle only, and fixing each one's height means changing tools.
4. **Full bright shows what the game hides.** The beam is `blend: add` in black, which draws
   nothing. Full bright paints it as a white cone across the view.

## Gaps

5. **A 3D scene's light, sky and camera are code.** A look can be a 2D `light` but not a point
   light, the scene has an ambient colour for 2D only, and its camera is 2D ("follow, zoom,
   limits"). Here `eye` is an entity with yaw, pitch and dist props, and the code reads the
   lamps' props and adds the lights.
   *Wanted: a `light3d` look, a scene's sun, ambient and sky in the inspector, and a 3D camera
   with "set from this view".* Done in the engine (ysengine #1124); the cove now uses it, see
   "Moving the light and camera into the file" below.
6. **The 3D tool shows the scene without its sky**, on the plain background: it puts its own
   camera in place of the game's, and the sky is a key of the game's camera. Fixed with 5: the
   sky is now the file's, and the 3D tool keeps it.
7. **Every mesh in Assets has the same picture, a cube.** Sixteen of them are told apart by name.
8. **The game's words stay on the 3D view** while it is edited ("Click a lamp or a house").

## Rough edges

9. **Clips round to three decimals.** A full turn of 6.2832 is saved as 6.283. Too small to see
   here; a turn in degrees or `turns` would avoid it.
10. **A mesh named without its extension costs two failed requests in the browser**: `boat` is
    looked for as `boat.glb` and `boat.gltf` before `boat.obj`. The sixteen meshes here log 32
    errors in the console of the web export.

## Moving the light and camera into the file

After ysengine #1124 the sky, the sun, the eight lights and the camera went into the files,
again only through `--cmd`. The code lost its `sky`, `sun` and `lights` and keeps the dusk,
which darkens the file's sky and sun, and the orbit, which moves the camera entity.

11. **A child written inside a scene entity has no id of its own.** `prefab-unpack` names a
    prefab's children `x/<child>`, but `boathouse/window`, written under the boathouse's
    `children:`, is "no entity". It took `{cmd: set, id: boathouse, path: children.light,
    value: {...}}` to add its light.
12. **A prefab's children are changed by a round trip.** To give the `cottage` prefab a light:
    add one to the scene, unpack it, add the child, `prefab-from` with `replace: true`, delete
    it. Four commands where "add a child to the prefab" would do.

## What worked well

- **Prefabs with scripted children.** One lamp post is one line in the scene.
- **`listens` with `'..'`**, and `as:` to give the lighthouse's `awake` to its lamp room as `lit`.
- **Timeline clips in 3D**, on children and on an empty parent that carries the gulls round.
- **Play and the live inspector** are the same in 3D as in 2D.
- **Check scripts** after each run of `--cmd`: one command says that every prop, event and
  listener is in order.
