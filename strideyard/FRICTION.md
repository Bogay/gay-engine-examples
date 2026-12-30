# Strideyard: friction log

What a 3D prototype of some 9,000 lines showed about GAY Engine, on its main at the end of December
2026. Linux x86_64 cloud container without a GPU, and a desktop with a GTX 1060 for the frame rates.

| What | Number |
|---|---|
| An update with one mech | about 4 ms |
| An update with the ship, the other mech and the troops | about 10 ms in the cloud |
| That fight on the desktop before and after the first round of work | 11 and 41 frames a second |

## What worked well

- **The `shape` plugin.** Every part is a few plates, rods and lathed rings in YS, and a part is built when it is first worn.
- **`meshes` with `colors` and `scales`.** A town of some hundred blocks is a dozen draw commands.
- **`gay shot` with a recording and `--profile-out`** says which function costs what without a window.
- **`gay fuzz`** ran every key and click against the game after each step.
- **HDR, posts in a group and `into`** were enough to make only the lamps glow, in one small file (`src/83-halo.ys`).
- **The sliders, buttons and lint needed no workaround**.

## Friction

1. **Game logic in YS is the limit, not the graphics card** (high). In the big fight an update took 16 to 18 ms on the desktop
   while the card was idle most of the time, and the engine then ran up to five updates a frame to catch up.
2. **A mesh can't have a part that glows** (medium). A lamp on a part is a second mesh with `unlit`, and the emissive textures of a
   `.glb` are not read.
3. **The recipe for bloom on chosen things shows lamps through walls** (medium). It draws the glowing things again, alone, so nothing
   hides them. This game draws them brighter than white in HDR instead and cuts out what is past white.
4. **Bloom's `threshold` ends at 1** (low). In HDR a wall in full sun is past that too, so a post of the game's own has to choose
   what glows.
5. **A comment inside an expression of several lines is an error** (low), and the message doesn't speak of the comment.
6. **`shape/lathe` closes its ends** (low). A ring made with it is a disc; `shape/extrude` with a hole makes the ring.
7. **The prelude's `ik` is 2D only** (medium). A leg in 3D needs the same two-bone answer with a direction for the knee, so
   `src/40-body.ys` had its own `knee-of`, and `along` in `src/60-view.ys` made the matrix that lays a mesh along a bone.
   Both now call the engine's `ik-two-bone-3d` and `m4-along`.
