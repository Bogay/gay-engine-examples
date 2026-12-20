# Celmere

A photo booth for a toon-shaded character, made with GAY Engine to find out how well it draws
the anime ("gacha game") look. One VRoid avatar stands on a small stage. Turn her round, walk
the sun from noon down to the horizon, change her face, and switch between the engine's own
light and the toon package's looks.

| | |
|---|---|
| Turn her | A and D, left and right, left stick, or drag with the mouse |
| Move the sun | W and S, up and down |
| Looks | 1 the engine's plain light, 2 toon, 3 toon with an outline, 4 the clothes on a ramp image |
| Face | F (calm, joy, fun, angry, sorrow, surprised); she blinks by herself |
| Close-up | C |
| Turn by herself | Space |

## How it is drawn

The whole look comes from the engine's **toon package** (`requires: [toon]`), and the game is
about 160 lines of YS around it. `toon-mesh` (`src/10-model.ys`) draws the model `unlit` with
a toon shader, with one look per material picked by the material's name:

- **toon** for skin and clothes: one hard step from lit to shade, the shade a cooler tint of
  the texture's colour, and a thin rim of light on the shaded side. Light comes from the
  scene's sun (`sun-dir`, `sun-color`), and the sun's shadow (`sunlit`) falls in the same
  step, so the arms' shadow on the body is a clean shade edge too.
- **toon-hair**: the same, plus a highlight band that follows the view.
- **toon-face**: the face's normals are bent toward a ball round the head (`center`), so the
  shade line on the face is a soft round one instead of following the nose and cheeks.
- **toon-ramp** (look 4): the lit-to-shade step comes from a small ramp image drawn on a
  canvas (`toon-ramp-canvas`), three bands of colour.
- The eyes, brows, lashes and mouth keep the engine's plain drawing (`plain`).
- **The outline** (looks 3 and 4) is the same mesh again, pushed out along its normals in the
  shader's vertex part and drawn with its front faces culled (`cull: front`), in one ink
  colour.
- **Inner lines** (looks 3 and 4): the outline only shows where nothing of her is behind it,
  so the sleeves' ends over her arms had no line. `toon-edges` draws her once more into an
  image of normals and part tags and inks, after drawing, where the depth jumps, the surface
  turns sharply or two parts meet (`DRESS` in `src/10-model.ys` gives skin, top, skirt, shoes
  and bow their own parts). The painted-on eyes, brows and mouth make no lines.

The faces are the model's own morph targets (`Fcl_ALL_Joy` and the like), and the blink is
`Fcl_EYE_Close` going up and down for 0.16 s every 3.7 s. The stage is toon-shaded too, so
her shadow falls on it in the same hard step.

## The model

`assets/shibu.glb` is "Sendagaya Shibu", VRoid Project's beta sample avatar 1 (pixiv), CC0
(https://vroid.pixiv.help/hc/en-us/articles/4402614652569). The VRM file is a glTF binary
and the engine reads it as one. `tools/celmere_model.py` makes the game's copy from it: it
keeps only the base colour images (at most 512 pixels a side), moves the face's morph target
names to where the engine reads them, and drops the VRM settings the engine ignores. 5.5 MB
instead of 17 MB.

```bash
curl -LO https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Sendagaya_Shibu.vrm
python3 tools/celmere_model.py Sendagaya_Shibu.vrm celmere/assets/shibu.glb
```

## Running it

```bash
gay run celmere
gay test celmere              # the controls, faces, blink and the model's parts
gay script tools/make_input.ys /tmp/smile.jsonl "1 c" "1 f" "40"
gay shot celmere --input /tmp/smile.jsonl --out shot.png
```

It needs the engine's toon support (ysengine #922: #952 mesh shaders that read images, #953
mesh parts by material, #959 `cull` and the vertex inputs, #961 the sun inputs, #963 the toon
package, the last merged as `ee4df87`). Build `gay-engine` from main at or after that.

It draws at 1920 x 1080 (`zoom: auto` fits the window to the screen). The font is Outfit
(SIL Open Font License, `assets/outfit-OFL.txt`).
