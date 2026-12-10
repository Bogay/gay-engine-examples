# Mossmere

A small cozy farming game made with GAY Engine as a readiness test. Gran's old farm by
the mere is yours: till the field, plant seeds, water them every day, and ship what you
grow in the bin by the house. Wren sells seeds at her stall up the path, Bram fishes at
the mere, and Pip, who wanders around the big tree, wants one particular crop every
season. In English and Traditional Chinese (繁體中文).

| | |
|---|---|
| Walk | arrows, WASD, d-pad, left stick |
| Use what you hold on the cell in front of you; talk, ship, sleep (at the door), refill the can (at the mere) | Space, E, Z, Enter, pad A |
| Pick from the hotbar | 1-8, mouse wheel, pad LB/RB |
| The bag (move things around, see your friends) | I, Tab, pad Y |
| Menu (save, language) | Esc, pad Start |
| Let the farmhand play (an autoplayer for long test runs) | B |
| Run the clock 30 times faster while held (testing) | T |

A day runs from 6:00 to 2:00 in about ten minutes, and the farm is saved every morning.
A season is seven days; crops wither when their season ends. Rain and snow water the
field for you. Out past 2:00, the farmer falls asleep where they stand and pays a little
for being carried home.

| Crop | Season | Days | Regrows | Seed | Sells |
|---|---|---|---|---|---|
| Turnip | spring | 4 | | 20 | 45 |
| Strawberry | spring | 7 | every 3 days, 2 a picking | 60 | 30 |
| Tomato | summer | 8 | every 3 days, 2 a picking | 40 | 25 |
| Sunflower | summer, autumn | 6 | | 35 | 85 |
| Pumpkin | autumn | 10 | | 90 | 260 |
| Snow pea | winter | 5 | every 2 days, 3 a picking | 30 | 20 |

## What it uses

- **Yarn dialogue** (`requires: [yarn]`, `dialogue/*.yarn`): the game sets variables
  before each talk (the day, the season and its name in the player's language, the
  weather, what the farmer holds) and the scripts call back with commands (`<<shop>>`,
  `<<give cake 1>>`, `<<take {$want} 1>>`, `<<pay 150>>`, `<<sleep>>`) and a function
  (`count_of(item)`). Bram's talk is a node group whose `when:` headers pick the season's
  node; Wren's greetings are a line group with conditions; friendship points live in Yarn
  variables and are saved with the farm. The home door's "Sleep until morning?" is Yarn
  too.
- **Translations**: `lang/en.yaml` and `lang/zh-TW.yaml` for the interface, the items and
  every dialogue line (`#line:` ids, `{0}` for a line's `{$expressions}`). The language
  follows the system (`--locale zh-TW`, `?locale=zh-TW` in the browser) and can be
  switched from the title and pause menus; the choice is saved.
- **A CJK pixel font**: [Cubic 11](https://github.com/ACh-K/Cubic-11) (`assets/cubic.ttf`,
  SIL Open Font License, see `assets/cubic-OFL.txt`) for both scripts.
- **2D lights**: the world is one lit group whose `ambient` follows the clock, the
  season and the weather (dawn, day, dusk, night); lamp posts, the house windows and the
  farmer's lantern light up at dusk, and summer nights have fireflies over the mere.
- **Normal maps and shadows** (at night): the whole sheet has a normal map,
  `assets/tiles-n.png`, made by `tools/mossmere_art.py` from each region's shading and
  outline, so the lamps catch the rims of trees, crops and people and the grass's bumps.
  Tree trunks, rocks, bushes, the bin, the house and the stall are invisible
  `occluder: true` shapes (round feet and the buildings' back halves), so they cast soft
  shadows away from the lamps and the lantern. Days look exactly as before.
- **Tilemaps and batches**: the ground is one `tilemap` command per season (water
  animated with two frames), the fence a second layer, tilled soil and crops two `sprites`
  batches, and tall things (trees, lamps, the house, people) are sorted by their feet.
- **Saves**: the `farm` slot every morning and from the pause menu; `settings` keeps the
  language.
- **Weather** on its own roll stream (`roll-on`), so replays and the tests see the same
  rain.
- **Prelude**: the scene stack, input actions from `input.yaml`, `tilemap-move` and
  `tilemap-path` (the farmhand), the ui kit's menus, `tr` and `set-locale`.

## Running it

```bash
gay-engine run mossmere                    # play
gay-engine run mossmere --locale zh-TW     # in Traditional Chinese
gay-engine test mossmere                   # the tests in tests/
```

The art and sounds come from `tools/mossmere_art.py` (see its header).
[FRICTION.md](FRICTION.md) is what building it taught us about the engine.

To watch it play itself for a while (the soak test), start it, pick New farm, and press
B. Headless, a recording that does the same is enough:

```bash
gay-engine script tools/make_input.ys /tmp/start.jsonl 10 "1 enter" 20 "1 space" 10 "1 space" \
  10 "1 space" 10 "1 space" 10 "1 space" 10 "1 space" 20 "1 b" 10
gay-engine shot mossmere --input /tmp/start.jsonl --ticks 216000 --out /tmp/day.png
```
