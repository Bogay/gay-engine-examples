# Gloamwell: friction log

What building Gloamwell showed about GAY Engine, used the way an outside developer would
(`gay-engine` and `gay-server` from `cargo install --git https://github.com/Bogay/ysengine
--rev 5611b6d ... --locked`, nothing changed in the engine). The point of this game is
online co-op: rollback netcode, the relay and its lobby, a backend on gay-server, and
procedural floors with monsters that find their way. Same machine as the others: Linux
x86_64 cloud container, 4 cores, no GPU (lavapipe).

## Numbers

| What | Measured |
|---|---|
| Game size | 660 lines of YS, 490 KB of art and sound; the hall server 57 lines of YS and 13 of SQL |
| Load to first frame, headless | 0.82 s, 260 MB peak RSS (the first floor is made at the start of a run, not here) |
| Time per update | 0.8 ms headless while playing floor 1; 1.25 ms in a window (F1), 191 FPS on lavapipe |
| Rollback of 8 ticks | 4.7 ms (load 0.01, 8 x (advance 0.57 + snap 0.04), render 0.19), from `bench --rollback` with the online match's recording as `bench.jsonl`; 1.2 ms on the title with no recording |
| Online match, two desktops through `serve --lag 60 --jitter 20` | 5,701 ticks (about 95 s) of random input on both, no desync reported; both players' recordings replay to the same final state (only `net.me` differs) |
| Memory over an hour | 197 MB at start, 216 to 227 MB from minute 5 to 60, delving and restarting runs: flat (11 MB more at the end than at minute 5, within the range it moved in) |

## What worked well

- **Rollback just worked.** `netcode: rollback` in `config()` and keeping everything in the
  state was all it took. The game had no physics and no transcendental math in `update`
  (movement normalises with `sqrt`, which is exact everywhere).
- **The online test helpers** (`test-init-net`, `test-net-run`) checked that two machines
  given the same inputs end in the same state, in a plain unit test.
- **procgen + roll-on**: a new floor per run and floor without touching the run's own rolls,
  the same on both machines.
- **`tilemap-flow` + `flow-step`**: one search for every monster, rebuilt only when a delver
  changes cell; it never showed in the profile.
- **gay-server** was quick to pick up: routes, an `ask` for SQL, a migration, and file tests
  with `--db` (8 checks) in one sitting. The game reached it with two effects.
- **Recordings**: `run --net --record` on both machines, then `shot --input` of either file,
  reproduced the match exactly.

## Friction

Severity as in Sprout's log.

1. **No HTTP in online games** (medium)
   ([#373](https://github.com/Bogay/ysengine/issues/373)). A finished online run can't be
   sent to the hall. Workaround: save it (saves wait for settled ticks, so they work online)
   and send it at the next offline start. A pair who only play online never shows up in the
   hall, and both machines send the same run.
2. **HTTP answers in tests are undocumented** (low) ([#373](https://github.com/Bogay/ysengine/issues/373)):
   `shot` runs faster than the answer comes back. `test-step` does pass an answer through
   (`{"http" {"hall" {"ok" true "body" [...]}}}` as the input; found in review, now in the
   tests), but docs/testing.md doesn't say so, and the hall code was first checked only in a
   window under Xvfb.
3. **`bench --rollback` is hard to point at one game** (low)
   ([#374](https://github.com/Bogay/ysengine/issues/374)): it measures every game folder under
   `games/` (or an undocumented `--games DIR`), not a game folder, and without a `bench.jsonl`
   it times the idle title screen, which for Gloamwell is a quarter of the real cost. Copying
   the game into a scratch `games/` with a recording as `bench.jsonl` worked. (It needs no
   baseline file; plain `bench` does.)
4. **The lobby screen sets the window size** (low). The ready-made lobby needs about 480 x 400,
   so the game is 640 x 400 rather than a smaller pixel-art size scaled up.
5. **`--net` rooms have no lobby to go back to** (low). `lobby-leave()` in a game joined with
   `--net` prints "this game has no relay" each time; the game has to check
   `env.lobby.room` itself before offering "back to the lobby".
6. **YS traps** (medium) ([#357](https://github.com/Bogay/ysengine/issues/357)), new ones
   this time:
   - a negative number as an argument (`toward(f x y -8)`) needed `(0 - 8)`;
   - `if b:` whose then-branch is an `ask ...:` block and whose else-branch is a plain call
     is a YAML error; `then:` and `else:` fixed it;
   - `": "` inside strings again, three times (`"Gloamwell: find a friend"`).
   `tools/ys_infix_check.py` found nothing in this game once these were fixed.
7. **The browser build needs CORS on the server** (low). The web export asks the hall from
   another origin, so without `middleware =:: [cors]` in the server every request failed and
   the title said the hall was closed; only the browser console said why. The fix is one line
   (found in review), but nothing in docs/server.md or the web export's README points a game
   author at it.

## Scored against the readiness audit (v2)

| Audit item | Seen in Gloamwell |
|---|---|
| 3 Memory limit | not hit; 260 MB peak |
| 7 Relay limits | not tested (a local relay with lag only) |
| 10 Soaks | done: one hour in a window, memory flat (216 to 227 MB after warm-up), no errors |
| Known limits | rollback of 8 ticks at 4.7 ms, inside the 9 ms the docs give for the engine's own games |
