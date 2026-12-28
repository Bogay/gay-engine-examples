# Thornwake: friction log

What building Thornwake showed about GAY Engine, used the way an outside developer would
(the engine from `cargo install --git https://github.com/Bogay/ysengine --rev 917553d
gay-engine --locked`, main on 2026-12-02, `gay-engine --version` 0.2.0; nothing changed in
the engine). The point of this game is a UI-heavy turn-based game: cards and menus drawn
by the game, rich text with live numbers, content as data, a map and a run structure,
saves that resume a run, and unlocks that last between runs. Same machine as the other
examples: Linux x86_64 cloud container, 4 cores, no GPU (lavapipe), no sound card.

## Numbers

| What | Measured |
|---|---|
| Install (`cargo install`) | 2 min 13 s with the cargo cache warm, a 53 MB binary |
| Game size | 1,894 lines of YS code, 622 lines of content (cards, relics, foes, events) in YAML, 156 lines of tests; 612 KB of art, sound and font (the music WAV is 350 KB) |
| Desktop bundle | 52 MB |
| Web export | 11 MB (`bundle --web` from an engine checkout after `scripts/build-web.sh engine`, 3 min; see 7) |
| Load to first frame, headless | 0.47 to 0.51 s (`shot --ticks 1`), 222 MB peak RSS |
| Five minutes of the autopilot (18,000 updates, six runs, every screen) | 0.6 ms per update on average, headless, 245 MB peak RSS |
| A fight, the mouse moving over the hand (tooltips, a lifted card) | 1.5 ms per update; 2.7 ms without the game's layout cache (1) |
| The grimoire (28 cards on screen) | 1.9 ms per update; 9.8 ms without the cache (1) |
| Window (Xvfb, lavapipe), the autopilot fighting | 118 FPS: frame 8.4 ms, tick 1.0 ms (0.94 ms YS), GPU 5.9 ms, 44 draw commands (F1) |
| Browser (headless Chromium, WebGL2 on SwiftShader) | ready 0.9 s after load; 60 FPS in a fight; mouse drag-to-play works |
| Memory over an hour | PENDING (soak run tonight; `tools/soak.sh` now starts Thornwake's autopilot too). A four-minute check in a window: 229 to 240 MB, flat |

## What worked well

- **Content in YAML.** A card is a few lines of data (`vals`, `do`, `text`, `up`), and cards,
  foe moves and relics share one small interpreter of `[op args...]` steps. Adding a card
  never touched code. YS data mode reads like any YAML file (but see 2).
- **Rich text** carried the whole game: `[kw Poison]` (the game's own tag) colours a
  keyword and its tooltip is found by scanning the markup; `[hp]` and `[gold]` put icons
  in event choices; the event stories use the typewriter (`"chars"`), `[wave]` and
  `[shake]`. Wrapping inside a 68 px card body was right every time.
- **`shot --saves DIR`** made every screen testable without playing to it: a hand-made
  `run.json` with the step pending (a shop, an event, a fight with 1 hp left) plus a few
  scripted clicks, and `--state` to check the result.
- **The scene stack**: pause and the deck screen pushed over the map, a fight, the
  campfire, an event or the shop, with the screen still drawn underneath.
- **The ui kit**: `ui-menu` and `ui-button` with keyboard and gamepad focus for free;
  `disabled` for options you can't afford.
- **Saves**: `load-save` with defaults for the meta slot, `save-effect(nil "run")` to end a
  run, `saved-data` for Continue. Resuming a run at the same fight only needed the run's
  own seed and rolling everything about a step when it is chosen.
- **rng on any map with a seed**: the run and each fight roll on their own `"seed"`, so a
  fight replays the same from Continue whatever happened on the title screen.
- **Drawing**: `group` with `scale` for the lifted card, `clip` for the scrolling deck,
  `polyline` with round caps for the aiming arrow, a repeating sprite for the map's
  parchment. TTF text stays sharp at zoom 2 and in the browser.
- **Tests**: 55 checks of cards, damage, statuses, turns, foe moves, relics, the map,
  rewards, shops, events and unlocks, as plain YS.

## Friction

Severity as in Sprout's log: **high** blocks or badly slows a shippable game, **medium**
costs real time or needs a workaround in every game of this kind, **low** is polish.

1. **Rich text is too slow to lay out every frame for a screen of cards** (medium)
   ([#389](https://github.com/Bogay/ysengine/issues/389)). `rich-text` parses, measures and
   wraps on every call, about 0.4 ms for a card's two or three lines on ysc. A hand of five
   costs 2.7 ms an update, the grimoire's 28 cards 9.8 ms. `rich-layout` can be kept, but
   only in the state, from `update`, which doesn't know what `view` will draw. ysc has no
   `memoize`, so the game keeps layouts in an atom keyed by the markup
   (`src/50-cardview.ys`, `card-layout`): 1.5 and 1.9 ms with the same pixels. It works
   because a layout depends only on the text and the options, which is exactly what the
   engine could cache itself.
   The game now uses the engine's own layout cache in `rich-layout`.
2. **`data/` only reads JSON, and ignores YAML without a word** (medium)
   ([#387](https://github.com/Bogay/ysengine/issues/387)). The obvious home for cards is
   `data/cards.yaml` (scenes, prefabs, particles and the rest are YAML), but `env.data`
   leaves it out silently. The content went into YS data-mode blocks in `src/`, which
   works, hot-reloads and reads the same, but a designer's file is now a code file, and a
   typo in it is a YS compile error instead of a data error.
3. **`fx` doesn't compose** (medium) ([#388](https://github.com/Bogay/ysengine/issues/388)).
   Helpers like "save the run and go to the map" return `fx(state save)`; a caller that
   wants to add a sound can't, because `fx` of an `fx` result nests the wrapper inside the
   state. The game then failed with `no view for scene nil` (the state was the wrapper),
   far from the cause. The prelude has an undocumented `engine-split`; the game has its own
   `fx+` that looks at fx's `"__state"` and `"__fx"` keys.
4. **ui widgets take plain-text labels only** (low)
   ([#390](https://github.com/Bogay/ysengine/issues/390)). Event choices need colour and
   icons ("Lose 6 [hp], gain 60 [gold]"), so each is a `ui-button` with an empty label and
   `rich-text` drawn over it. Focus, hover and disabled still work, but the label doesn't
   dim with `disabled` (the game greys it itself), and a screen reader or `rich-plain`
   would see an empty button.
5. **YS errors without a usable place** (medium)
   ([#391](https://github.com/Bogay/ysengine/issues/391)):
   - `_ =: swap!(...)` (binding `_` to ignore a value) fails to compile with
     `interface conversion: *lang.Vector is not lang.IPersistentMap: missing method
     AssocEx`, naming only the file. It's the same on `--runtime libys`, so it comes from
     the YS compiler; the message is Go's.
   - In `gay-engine test`, an error inside a `src/` function called from a test file
     points at `main.ys: ys:1066:9` with an empty source line, instead of the `src/` file
     and line `run` and `shot` show for the same error.
   - Old traps from [#357](https://github.com/Bogay/ysengine/issues/357) again:
     `": "` inside a string literal (`"Take the relic: "`) is a YAML error; a bare
     expression as a function's last line needs `=>:`; `(if(...))` in parens calls the
     result. `tools/ys_infix_check.py` found no mixed-infix calls this time.
6. **The window panics when it closes** (medium, bug)
   ([#369](https://github.com/Bogay/ysengine/issues/369), again): `Surface::configure`
   failed when the window closed under Xvfb, the `--profile` summary was lost and
   `crash.log` landed in the game's folder.
7. **Web export still needs an engine checkout** (high)
   ([#355](https://github.com/Bogay/ysengine/issues/355), again, on 0.2.0): `bundle --web`
   from the installed engine stops with `web/engine/pkg is not built`. Built in a checkout
   at the same revision (`scripts/build-web.sh engine`, 3 minutes) and bundled from there.
8. **Saves can't be read back while the game runs** (low)
   ([#358](https://github.com/Bogay/ysengine/issues/358)): Continue after going back to the
   title in the same session works only because the game also keeps the saved run in its
   state (`saved`), next to the save effect.

## Scored against the readiness audit (v2)

| Audit item | Seen in Thornwake |
|---|---|
| 2 Docs for outsiders | ok for this game: the rich, ui and save pages had what was needed; data files' JSON-only rule is documented but easy to miss (2) |
| 3 Memory limit | not hit; about 245 MB peak |
| 4 Saves in the user's data folder | not checked in a bundle this time (Sprout did) |
| 5 `shot` exit code | ok: exits 1 when the game fails |
| 10 Soaks | PENDING (tonight) |
| Known limits: text | rich text costs about 0.4 ms per short paragraph laid out; a card game needs a cache (1) |
