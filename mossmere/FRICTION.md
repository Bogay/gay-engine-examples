# Mossmere: friction log

What building Mossmere showed about GAY Engine, used the way an outside developer would
(`cargo install --git https://github.com/Bogay/ysengine --rev 917553d gay-engine --locked`,
main on 2026-12-02, `gay-engine --version` 0.2.0; nothing changed in the engine). The point
of this game is a long, calm session: a clock with day and night, seasons, crops that grow
over days, 2D lights, an inventory and a shop, Yarn dialogue with villagers, a second
language with CJK text, and saves every morning. Same machine as the others: Linux x86_64
cloud container, 4 cores, no GPU (lavapipe), no sound card.

## Numbers

| What | Measured |
|---|---|
| Game size | 1,264 lines of YS, 201 lines of Yarn, string tables of 83 (English) and 134 (Chinese, with the dialogue) lines; 3.5 MB of assets, 2.7 MB of it the font and 0.7 MB the music |
| Load to first frame, headless | 0.74 s (`shot --ticks 1`: prelude, yarn compile of 4 scripts and the font's metrics), 275 MB peak RSS |
| Time per update, headless | 1.5 ms over 216,000 updates of the farmhand playing (`shot`); the view is most of it: sorting the ~170 props by their feet 0.3 ms, soil and crop batches 0.3 ms (`shot --profile`) |
| Window, software renderer | 65 FPS at 60 updates a second, 15.4 ms a frame, tick 2.1 ms, 113 draw commands (F1 overlay under Xvfb on lavapipe, a lit night scene) |
| 62 in-game days headless (2.2 years, 216,000 updates, 5 min) | RSS 203 MB, one step to 226 MB when the first frame was drawn, then flat at 226 to 228 MB for the last 60% of the run. The state stays at 41 KB (32 KB of it the compiled Yarn program), the save at 3.6 KB |
| 10 minutes in a window, farmhand playing | RSS 250 to 266 MB in the first 5 minutes, then flat at 262 to 266 MB; `saves/farm.json` rewritten every morning at 6.6 to 6.8 KB |
| Memory over an hour | PENDING (soak run tonight) |
| Browser | ready in 0.95 s (headless Chromium, `bundle --web` export, 17 MB); plays in English and `?locale=zh-TW`, the farmhand runs, no console errors |

## What worked well

- **Yarn dialogue fit a farming game well.** The game sets a dozen variables before a talk
  (day, season, weather, what the farmer holds) and the scripts call back with commands
  (`<<shop>>`, `<<give cake 1>>`, `<<take {$want} 1>>`, `<<pay 150>>`, `<<sleep>>`) and one
  function (`count_of`). Node groups with `when: $season == "spring"` picked Bram's talk
  for the season with no game code, line groups with conditions gave Wren's greetings,
  and `<<once if>>` gave a one-time present. Friendship points are Yarn variables, so they
  are saved with the farm for free.
- **Translations of dialogue were painless once set up**: `#line:` ids look up
  `dialogue.<file>.<id>` in `lang/zh-TW.yaml`, with `{0}` for a line's expressions, and the
  rest of the interface goes through `tr`. `lang-missing()` in a test keeps the Chinese
  table complete.
- **CJK text just worked** with an OFL pixel font (Cubic 11, 10,000 glyphs, 2.7 MB):
  wrapping in the dialogue box, centring in the shop and toasts, and the fullwidth
  punctuation all came out right, in headless shots and the window.
- **2D lights made day and night cheap to build**: one lit group with an `ambient` that
  follows the clock, season and weather, plus `light2d` for lamps, windows, the lantern and
  fireflies, and the HUD after it stays unlit. About 60 lines.
- **Normal maps and occluder shadows** (added 2026-12-05, engine c6fb48e) took about 40
  lines of Python for the normal map and 20 of YS. Two things to know: a normal-mapped
  surface facing the viewer gets less light than a plain one unless the light is high
  (lamps went to `height` 70 and 30% more `energy` to look as bright as before), and
  footprints as occluders darken a building's own front in a top-down view, so the house
  and stall block with their back halves. Only feet near the screen are occluders (the
  ~150 trees round the map would be 1,800 of the 4,096 edges a frame allows).
  Shadows fall on everything in the lit group, so a lamp south of a tree cast the trunk's
  shadow up across the tree's own crown; the world is now two lit groups with the same
  ambient and lights, the flat one (ground, soil, crops) with shadows and the tall one
  (trees, buildings, people) without. A per-command "receives no shadows" key would have
  saved the split.
- **`shot --saves DIR` plus a recording** started the game from any hand-written farm (a
  summer night, a snowy morning, the shop open in Chinese) for screenshots, which made
  checking the look of each season quick.
- **`roll-on`** kept the weather on its own stream, so a test or a replay gets the same
  rain whatever else rolled.
- **Unit tests** covered the whole rule set (growth, withering, regrowth, stacks, the bin,
  passing out, every villager's dialogue paths, the bag, saves, the gamepad in dialogue)
  in 31 checks.

## Friction

Severity as in Sprout's log: **high** blocks or badly slows a shippable game, **medium**
costs real time or needs a workaround in every game of this kind, **low** is polish.

1. **Every game that uses a built-in package warns on 0.2.0** (medium, bug) ([#394](https://github.com/Bogay/ysengine/issues/394)).
   `packages/yarn/plugin.yaml` (and hex and procgen) still say `engine: "0.1"`, so each
   `run`, `shot` and `test` starts with `warning: plugin yarn was made for GAY Engine 0.1;
   this is 0.2.0, which may have changed what it uses`. The game author can't fix it, and a
   player sees it too.
2. **The dialogue box only listens to its own keys** (medium) ([#395](https://github.com/Bogay/ysengine/issues/395)). `dlg-update`
   advances on Space, Enter, Z or a click (an undocumented `"next"` option changes that
   list) and moves between options on Up, Down, W and S, never the game's input actions:
   a gamepad can't pick an option and rebinds are ignored. Workaround (`as-dialogue-keys`
   in `src/50-play.ys`): turn the game's `use`, `up` and `down` actions into those keys
   before calling `dlg-update`.
3. **Translated lines keep Yarn's ASCII "Name: "** (low) ([#395](https://github.com/Bogay/ysengine/issues/395)). A Chinese
   translation naturally writes `雀兒：早安`, with a fullwidth colon; then no speaker is
   split off and the name isn't coloured. With `雀兒: 早安` it works, but in YAML that value
   has to be quoted, because `: ` starts a mapping.
4. **Line ids by hand** (low) ([#395](https://github.com/Bogay/ysengine/issues/395)). Every line needs a `#line:` id written by hand,
   and the string table's keys must match (`dialogue.<file>.<id>`): 37 ids here. Yarn
   Spinner's tools add ids and export a table; there is nothing like `gay-engine yarn tag`
   or a command that writes the table's English column. Ids also only need to be unique per
   file here, which Yarn Spinner's own tools would reject (this game prefixes them).
5. **YS traps, again** (medium) ([#357](https://github.com/Bogay/ysengine/issues/357)).
   New ones this time:
   - a `defn` used by a top-level value (`FENCE-ROWS =: mapv(... fence-cell ...)`) must come
     before it in the file ("unknown symbol: fence-cell"), although defns are otherwise
     hoisted;
   - `(if(c a b))` in parens calls the result ("can't call a int (15)");
   - `if(_ && x ...)` inside a call is "Unexpected token: ')'" pointing at the start of the
     `defn`, not the call;
   - `(a + b - c)` is "can't call a int (110)"; `tools/ys_infix_check.py` doesn't catch
     mixed operators at the top of an argument;
   - `": "` inside a string, twice (`"Language: "`), and once in a YAML string table.
6. **A runtime error in a test names generated code first** (low) ([#396](https://github.com/Bogay/ysengine/issues/396)).
   `main.ys: ys:895:10: Can't add+ to a nil value` led the report; the useful part, the
   test's own line, came after it in the trace.
7. **The web export needs the engine checkout** (high, known)
   ([#355](https://github.com/Bogay/ysengine/issues/355)): `scripts/build-web.sh` in a clone
   at the same revision (6 minutes), then `bundle --web` from inside it, as for the other
   games.
8. **`shot` never writes saves, so saves over a long session can only be checked in a
   window** (low). That's by design (replays stay deterministic), but a game's
   save-every-morning loop has no headless check beyond reading `s.saves` from
   `shot --state`. The soak (in a window, under Xvfb) covers it.

## Scored against the readiness audit (v2)

| Audit item | Seen in Mossmere |
|---|---|
| 3 Memory limit | not hit; 275 MB peak, flat over 62 days |
| 4 Saves in the user's data folder | not re-checked (same code path as Sprout's) |
| 9 CJK text width | **ok**: wrapping, centring and right-aligned numbers in Chinese came out right |
| C Localization | **ok**: `tr`, plural forms, `set-locale` saved as a setting, Yarn line ids |
| 10 Soaks | 62 days headless and 10 minutes in a window flat; the hour-long soak PENDING (tonight) |
