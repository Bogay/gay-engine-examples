# Rough Draft: friction log

What building Rough Draft showed about GAY Engine, used the way an outside developer would
(`gay-engine` from `cargo install --git https://github.com/Bogay/ysengine --rev 083fe44
gay-engine --locked`, 0.2.0; nothing changed in the engine). The point of this game is the
parts an adventure leans on: drag and drop between widgets, swapping art, music and scenes
while the game runs, Yarn dialogue timed to the music, rich text, a second language with
Chinese characters, and files in the player's own folder. Same machine as the others: Linux
x86_64 cloud container, 4 cores, no GPU (lavapipe), no sound card.

## The game

You open an unfinished build of a small game, Lanternfield. TODO, its checkered
placeholder sprite, talks to you through Yarn and asks for help, one fix at a time:

1. **The dialogue box is missing**, so TODO's lines show at the top of the field as raw
   debug text, markup and all (`[todo]`, `[b]...[/b]`). Drag the Dialogue box from the
   Parts tab into the empty space below the field. The health bar and play button get a
   comment instead.
2. **Placeholder art and music.** Drop each sprite from the Art tab on its checkered square
   (a tree on the hero's square is refused), then drag the waltz onto the speaker to
   replace the beeping placeholder loop. TODO counts "one, two, three" on the waltz's beats.
3. **Scenes out of order.** Drag the scenes into order (Title, Village, Ending, Credits) and
   press Play build. Played out of order, the build stops after a moment and TODO says why,
   from a Yarn node group picked by the first scene.
4. **A value left at zero.** In the village the hero doesn't move: `hero.speed` is 0 under
   Values. Set it (TODO has an opinion on 400). Values also has the language
   (English or 繁體中文, every line translated) and a `lantern.lit` cheat.
5. **Play it through**: title, a walk to the lantern, the ending, the credits. TODO turns
   into the lantern spirit. Every fix is written to `user://build.yaml` and picked up next
   time, with a hint for what is still broken.

## Numbers

| What | Measured |
|---|---|
| Game size | 586 lines of YS, 161 lines of Yarn, string tables of 40 (English) and 86 (Chinese) lines; about 990 KB of assets (the waltz is 529 KB, the font 239 KB) |
| Font | Noto Sans TC cut to the 365 characters the game uses (`tools/roughdraft_art.py`, fontTools): 239 KB, from 12 MB |
| Load to first frame, headless | 0.6 s, 250 MB peak RSS |
| A whole play-through (2,200 updates, recorded drags) | 2.2 ms per update headless; 1.5 ms of it is the Yarn box laying its line out again every frame (friction 3) |
| In a window (Xvfb, lavapipe, F1 open) | 169 FPS, tick 3.4 ms; the drags work with the real mouse |
| Web export (`bundle --web` from an engine checkout, #355) | 15 MB; ready 0.93 s after load in headless Chromium (WebGL2); a real mouse drag, `?locale=zh-TW`, and the saved build coming back after a reload (`user://` is the page's private storage) all work |
| Tests | 38 checks in `tests/roughdraft.ys`, including a drag done with mouse input, a full play-through, the beat, saving and loading |

## What worked well

- **Drag and drop.** `ui-thumbs` with `"drag" true` for the parts and the art, a
  `ui-drop-zone` per checkered square with an `"accept"` function, and `ui-list` with
  `"drag"` and `"drop"` for the scene order. It worked the first time, with the real mouse in
  a window and in the browser too. The drop's `"index"` is in the list as it was before the
  move, which the docs say and a six-line `reorder` handles. `ui-dragging` let the field
  outline the squares the drag in flight can land on.
- **Yarn.** Node groups with `when:` (what TODO says when the build is played out of order),
  line groups with conditions (the wrong part), `{$speed}` in a line and in its
  translation, a game function for `<<wait {beat(1)}>>`, `<<jump {hint()}>>` to pick the
  hint after "welcome back", and a command with no handler (`<<become>>`) arriving as the
  event `"dlg.become"` for `events-run`. Line tags (`#auto`) let the game move the count on
  by itself.
- **Rich text** in the box: `[b]`, `[i]`, `[color]`, `[wave]`, `[shake]` and the game's
  own `[todo]` and `[part]` tags, in Chinese too, wrapped between characters with no
  spaces.
- **String tables.** `lang/zh-TW.yaml` holds every UI string and Yarn line; `set-locale`
  from the dropdown switches both on the next frame. `shot --locale zh-TW` and
  `test --locale zh-TW` checked the Chinese without a window.
- **`fs` and `user://`.** One `fs-read` in `init`, one `fs-write-yaml` after each fix; the
  answers arrive in the next update. The same code wrote a file under `roughdraft/user/`
  on the desktop and into the page's storage in the browser.
- **Scenes.** The build's four scenes are prelude scenes (`scene-go`), drawn inside the
  field's clip rect while the tray and the box stay live around them.
- **Testing with the mouse.** A test drags the box in with plain `mouse` maps passed to
  `test-step`, exactly as the player does it; `test-effects` shows the music swap, the
  save and the language effect.

## Friction

Severity as in Sprout's log.

1. **A game function silently replaced one the yarn package uses** (high, bug-like)
   ([#383](https://github.com/Bogay/ysengine/issues/383#issuecomment-7355695790)). The game
   had its own `emit` for collecting effects. The yarn package calls the prelude's `emit`
   to queue `<<become>>` as an event, got the game's instead, and the event vanished into
   the effect list with no error; TODO just never changed. Found by reading the package.
   Renamed to `send-fx`.
2. **The Yarn box skips a line on a click anywhere** (medium)
   ([#424](https://github.com/Bogay/ysengine/issues/424)). Starting a drag in the tray or
   clicking a tab moved the dialogue on. The game hides presses outside the box from
   `dlg-update`. Same issue: a translated line must repeat its speaker (`'TODO: ...'`, in
   quotes because of the `: `), which the docs don't say; the first Chinese run had no name
   on any line.
3. **The Yarn box lays its line out every frame** (medium)
   ([#425](https://github.com/Bogay/ysengine/issues/425)). 1.5 ms of the game's 2.2 ms per
   update is `rich-layout` called from `dlg-view` for a line that hasn't changed. The rich
   text docs recommend keeping the layout; the package doesn't.
4. **No way to read where the music is** (medium for anything rhythmic)
   ([#426](https://github.com/Bogay/ysengine/issues/426)). The beat is counted from the
   update that sent `{"music" "waltz"}`. It can't be checked, and in the browser the music
   waits for the first click or key, so the count can start early. In this game the swap
   happens on a mouse release, so audio is already unlocked.
5. **YAML traps** (medium) ([#357](https://github.com/Bogay/ysengine/issues/357#issuecomment-7355696169)):
   `PARTS =: ["box" "bar"]` and a `cond` value `["parts"]` are YAML flow sequences
   (commas needed); `": "` in a string three more times (a `str` call, a save-file header,
   test names); `X =: [a b]` destructuring is `a b =: ...`.
6. **Yarn lines never go on by themselves** (low, not filed). `<<wait>>` after a line runs
   only once the player has moved past the line, so the count on the beat needed an
   `#auto` tag and a few lines in the game (Yarn Spinner leaves this to the line view too).
7. **Small UI things** (low, not filed): `ui-thumbs` cuts a label that doesn't fit at both
   ends ("ialogue box") with no ellipsis; `ui-tabs` with four labels at size 14 ran past its
   rect (fixed with a smaller font); a number field typed into can't be driven by an input
   recording that has no `"text"` (our `tools/make_input.py` writes none), so the
   play-through drags the field instead.
8. **Scene fades cover the whole screen** (low, not filed). `scene-fade-to` draws over the
   tray and the box too, so the build's scenes fade in with a rect of their own inside the
   field.
9. **Known ones again**: 0.2.0 warns about its own yarn package on every start
   ([#386](https://github.com/Bogay/ysengine/issues/386)); closing the window under Xvfb
   panicked in `Surface::configure` and left `crash.log` in the game's folder
   ([#369](https://github.com/Bogay/ysengine/issues/369)); web export needs an engine
   checkout ([#355](https://github.com/Bogay/ysengine/issues/355)).

"Swapping assets at runtime" here means the game picks which atlas region and which music
track to use; nothing is written under `assets/`. Writing there does make the engine reload
sprites, but a bundle's folder is read-only to `fs`, so a shipped game can't use that.

## Scored against the readiness audit (v2)

| Audit item | Seen in Rough Draft |
|---|---|
| Localisation with a non-Latin script | done: every string and line in Traditional Chinese, switched at runtime, on the desktop and in the browser; the game ships its own cut of a CJK font |
| Saves / player files | `user://build.yaml` read at start and written after each fix, desktop and browser |
| Tests | 38 checks, including mouse drags and a full play-through |
| Known limits: YS speed | the dialogue box's per-frame layout is the only real cost (friction 3) |
