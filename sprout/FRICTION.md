# Sprout: friction log

What building Sprout taught us about GAY Engine, used the way an outside developer would:
the engine installed with `cargo install` from a git revision, the game in its own
repository, nothing changed in the engine. Each gap that needs an engine change has an
issue in Bogay/ysengine (linked below).

Engine: `cargo install --git https://github.com/Bogay/ysengine --rev 5611b6d gay-engine --locked`
(main on 2026-12-02; `gay-engine --version` says 0.1.0). Linux x86_64 cloud container, 4
cores, no GPU (lavapipe), no sound card, no gamepad.

## Numbers

| What | Measured |
|---|---|
| Install (`cargo install`, cold) | 4 min, a 50 MB binary |
| Game size | 430 KB of files (300 KB of it the music WAV); 1,250 lines of YS |
| Desktop bundle | 50 MB (the engine binary plus the game) |
| Web export | 13 to 14 MB (`bundle --web`, run from an engine checkout, see 2) |
| Load to first frame, headless | 0.42 s (`shot --ticks 1`, prelude and game compile included), 227 MB peak RSS |
| Time per tick, headless | 0.8 ms per update, 0.73 ms of it in YS (`shot --profile`, level 1, 300 ticks) |
| Window, software renderer | 53 to 100 FPS, 10 to 19 ms a frame, depending on the container's load (F1 overlay under Xvfb on lavapipe: the renderer, not the game; the tick stays near 1 ms) |
| Memory over an hour | 223 MB at start, 226 to 229 MB from minute 5 to 60, 227 MB at the end: flat (one-hour soak in a window under Xvfb, walking now and then; tools/soak.sh) |
| Browser | ready 1.3 s after load (headless Chromium, WebGL2 on SwiftShader); plays, physics included |

The tick cost is small: the game spends most of its YS time reading input actions
(`input-actions`, about 0.1 ms) and laying out the camera's parallax layers.

## What worked well

- **The scene stack** (`scene-push`, `scene-pop`, `scene-fade-to`) made the pause menu,
  options over pause or title, and the level-clear card short and obviously right.
- **Physics** was deterministic everywhere: a recording replays the same hero, crates and
  lifts in `shot`, `replay` and the window.
- **Aseprite import** from the command line (`gay-engine edit sprout --cmd
  '[{cmd: aseprite-import, ...}]'`) turned the export into an atlas and five clips in one
  go, ping-pong and the one-shot hurt clip included.
- **Saves**: `load-save` with defaults, the bundle writing to `~/.local/share/sprout/saves`,
  and the input prelude saving rebinds in its own slot all worked the first time.
- **The ui kit** (`ui-menu`, `ui-slider`, `ui-rebind-list`) gave keyboard and gamepad menus
  with focus handling for free.
- **Jump feel** helpers (`action-buffered?`, `grace-tick`/`grace?` for coyote time) were
  exactly what a platformer needs.
- **`shot --input --state`** made every behaviour checkable without a window, and `test`
  covered the pure parts.

## Friction

Severity: **high** blocks or badly slows a shippable game, **medium** costs real time or
needs a workaround in every game of this kind, **low** is polish.

### Setup and shipping

1. **No release has ysc** (medium; the 0.2.0 release fixes it once tagged). The only tag is v0.1.0, which runs on libys. An outside
   developer has to install from a git revision, and `--version` still says 0.1.0, so two
   builds months apart look the same. A 0.2.0 release (or the git revision in `--version`)
   fixes both.
2. **The installed engine can't export to the web** (high) ([#355](https://github.com/Bogay/ysengine/issues/355)). `bundle --web` needs
   `web/engine/pkg` and `web/physics/pkg`, which only exist in an engine checkout after
   `scripts/build-web.sh` (a wasm toolchain, about 6 minutes), and `bundle` only finds them
   in the current folder or within four folders above the binary. Workaround: clone the
   engine at the same revision, build the wasm there, and run `bundle --web` from inside the
   clone.
3. **`gay-engine --help` is an error** (low) ([#359](https://github.com/Bogay/ysengine/issues/359)): it prints `Error: usage: ...` (plus a Rust
   backtrace when `RUST_BACKTRACE` is set) and exits 1.
4. **Bundles take every file** (low) ([#359](https://github.com/Bogay/ysengine/issues/359)): `tests/` and `aseprite/` (the source exports) both
   ship. There is no ignore list.
5. **Docs assume the engine repo** (low) ([#355](https://github.com/Bogay/ysengine/issues/355)): getting-started puts a new game in the engine's
   `games/` "so the browser pages can find it". Nothing says how a game in its own
   repository is served in the browser.

### Physics and the platformer

6. **`phys-set` of `pos` is lost when `phys-move` follows in the same update** (high,
   bug) ([#350](https://github.com/Bogay/ysengine/issues/350)). The mover starts from the collider's position, which `phys-set` doesn't update
   until the next step, so a respawn at a checkpoint (`phys-set pos`, then the usual
   `phys-move`) leaves the hero where it died. Workaround: skip the move for a few ticks
   after a respawn. The game now uses the engine's fix.
7. **The character mover reports only "grounded"** (medium) ([#351](https://github.com/Bogay/ysengine/issues/351)). No ceiling hit (the game
   compared positions to stop a jump under a ceiling), no carrying by moving platforms (the
   game found the lift under the feet and added its velocity), no one-way platforms (planks
   are solid). `games/tumble` passes a `step` option the mover doesn't read.
   The game now uses the engine's ceiling and riding support.
8. **No tiles-to-colliders helper** (medium) ([#352](https://github.com/Bogay/ysengine/issues/352)). Every tile platformer has to turn its tilemap
   into fixed bodies; Sprout merges each row's runs into boxes by hand (30 lines). A layer's
   tileset already says which tiles are `solid`.
9. **Physics can't be unit-tested** (medium) ([#353](https://github.com/Bogay/ysengine/issues/353)). `gay-engine test` has no physics world, so
   movement and collisions are checked by replaying recordings with `shot --input
   --state`. Writing recordings by hand needed a script (`tools/make_input.py`), and
   finding a playthrough needed a search bot (`tools/sprout_bot.py`). In about an hour the
   bot got level 1's hero past the spike pit to five tiles from the flag, but not to the
   flag, so there is no full demo recording yet. Recording from the window would make one
   in a minute.

### Scenes, drawing and the editor

10. **The editor shows the game's title screen, not the level** (high) ([#354](https://github.com/Bogay/ysengine/issues/354)). The editor runs
    the game's `init`, so a game that starts on a menu shows the menu while you edit
    `level2`; there is no way for the game to know which scene the editor has open (for
    example `env.edit.scene`) and start in it.
11. **Saving in the editor drops comments and reorders keys** (medium) ([#354](https://github.com/Bogay/ysengine/issues/354)). A hand-written
    scene file loses its header comment and gets its keys sorted.
12. **Lit scenes and the game's own drawing** (low) ([#359](https://github.com/Bogay/ysengine/issues/359)). `scene-draw` returns one lit group;
    to light the game's own sprites (seeds, slugs, the hero) the game splices them into
    that group by hand.
13. **The game can't tell desktop from browser** (low) ([#359](https://github.com/Bogay/ysengine/issues/359)), say to hide "Quit" on the web.

### YAMLScript

14. **Syntax traps cost the most time** (high for a newcomer) ([#357](https://github.com/Bogay/ysengine/issues/357)). In order of time lost:
    - `vector((x0 * T) + (w / 2) cy)` compiles, without a warning, to a four-element
      vector; only the physics log (`bad pos [480, null, 40, 51]`) showed it.
    - A function's last line needs `=>:` when it is a bare call after a `name =:` line.
    - A block call such as `hash-map:` with `"key" value` lines, or `concat:` mixing call
      lines with a `vector:` block, is a YAML error; data mode (`::`) or one-line calls work.
    - `": "` inside a string literal (`"Esc: back"`) breaks the YAML.
    - `[0 0]` is not allowed in code mode (`vector(0 0)`).
    Error positions point at the right file and line, but go-yaml's message mentions a line
    in the joined source (`L461`) that matches nothing the author wrote.

## Scored against the readiness audit (v2)

| Audit item | Seen in Sprout |
|---|---|
| 1 Focus loss / stuck keys | not tested (no second window under Xvfb) |
| 2 Docs for outsiders | partly: getting-started works, but assumes the engine repo (5) and web export from an install is undocumented (2) |
| 3 Memory limit | not hit |
| 4 Saves in the user's data folder | **ok**: the bundle wrote `~/.local/share/sprout/saves/settings.json` |
| 5 `shot` exit code | **ok**: exits 1 when the game fails |
| 8 Volume groups | **ok**: the options menu drives `volume`, saved per player |
| 10 Soaks | done: one hour in a window, memory flat (226 to 229 MB after warm-up), no errors |
| Known limits: a few thousand entities | not reached: a level is about 40 bodies |
