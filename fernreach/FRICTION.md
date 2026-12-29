# Fernreach: friction log

What building a hex tactics game with online play by turns showed about GAY Engine, used the
way an outside developer would (the engine built from ysengine main at 5d95b21, nothing changed
in the engine for the game). Same machine as the other examples: Linux x86_64 cloud container,
4 cores, no GPU (lavapipe on the desktop, SwiftShader in Chromium), no sound card.

The questions the game answers: does the hex plugin carry a tactics game, and can two players
play by turns through a server of their own, with accounts, saves and the server's files?
**Yes to both.** The hex plugin does all the geometry; the walk needed a costed search of the
game's own (1 below). gay-server with the `auth` plugin, SQLite and blobs made the post in about
140 lines, and the game's `http` effect, secrets and cloud-save did the rest. The friction is in
the seams: two account systems (3), polling (4), and two silent YS mistakes (2).

## Numbers

| What | Measured |
|---|---|
| Game size | 1,326 lines of YS in `main.ys` and `src/` (985 without comments and blank lines), 145 in tests; the post is 205 lines (140); two maps in `data/maps.yaml`; no images or sound files |
| The computer | 16 ms to decide one unit's walk and strike (`ai-actions`, release, desktop), most of it the walk search (`reach`, 3 ms a call) |
| A match of the computer against itself (4,000 updates) | 0.6 ms per update headless, view included. Drawing the ground every frame was 1.6 ms of the 2.2; `memoize` on the board's shapes per map took it away |
| Browser, headless Chromium (offscreen, `tools/web_check.mjs --press p --ticks 1500`) | ready 1.6 s on WebGL2, 1.4 s on WebGPU; 1.1 ms per update on both; the two renderers draw the same pixels |
| Web export (`bundle --web`) | 19 MB, 26 files |
| Online, two windowed copies under Xvfb with the computer on both sides | a 15-turn match on Cairn Steps in about 70 s through the post on 127.0.0.1; every turn's sum agreed; the record written to the post's files is `data/replays.yaml` |
| Tests | 38 checks in `tests/fernreach.ys`: the maps, walking, holding by an enemy, a strike and its forecast, stones, rout and time, the computer finishing a match, replaying it from its actions, the title and hotseat screens, an online turn sent and the other's played (answers faked as input), a lost token, the recorded match played to its winner; plus 5 server tests and a 17-check HTTP script for the post |

## What worked well

- **The hex plugin is the whole map.** `hex/from-offset` reads rows of letters, `hex/layout`,
  `hex/to-pixel`, `hex/from-pixel` and `hex/corners` draw the board and pick the hex under the
  mouse, `hex/line` finds the rock between an archer and its target, `hex/neighbor` moves the
  keyboard cursor. Nothing about hexes had to be worked out by hand.
- **Rules as data in, data out** make everything else small. A match is its map and its list
  of actions; `apply-action` refuses an illegal one by returning the match unchanged. So undo
  is keeping the match from before the walk, the computer is a function from a match to
  actions, a replay is `reduce`, and checking an online opponent is replaying their actions and
  comparing `match-sum`. The tests drive all of it without a window, faked server answers
  included (`input.http` is plain data).
- **gay-server made a real backend cheap.** The `auth` plugin gave sign up, sign in with a
  password and API tokens (`auth/token-new`, `auth/need-token`) with nothing to write; SQLite's
  primary key on (match, turn) makes two tries at the same turn impossible; `blob-put-text`
  and `blob-reply` keep and serve the finished matches' records. `gay-server test` and `lint`
  caught the same YS mistakes as the game's lint.
- **Secrets keep the token out of everything.** `secret-set` and `http-secret` put the
  post's token in the Authorization header as the request goes out, never in the state, a
  save or a recording, so a test or a replay of an online match has nothing to leak.
- **cloud-save was a few lines.** `cloud-save/start`, `cloud-save/game` when a match ends and
  `cloud-save/step` each update in the online screens; the "pulled" event puts a newer record
  from another machine in the state.

## Friction

1. **The walk needed its own search** (ysengine #754). `hex/reachable` counts steps: it has
   no costs (fernwood and hills cost 2) and no way to stop a walk next to an enemy (zone of
   control), and it doesn't say how each hex was reached, which the walk animation needs.
   `hex/path` has costs but only for one goal. The game has its own Dijkstra (`reach` in
   `src/10-rules.ys`, about 30 lines, returning `{hex [cost from]}`). A costed reach with a
   stop rule belongs in the hex plugin.
   The game now uses the engine's `hex/reach` and `hex/reach-path`.

2. **Two silent YS mistakes** (ysengine #755). `update-in(g ["log"] conj(a))` reads like "conj
   a onto the log", but YS has no partial application: `conj(a)` is just `a`, a map, which
   update-in then calls on the log, giving nil. The match's log was nil all along and every
   queued `http` effect vanished the same way; the right spelling is `conj a`. Then mouse
   coordinates are floats, so a menu row from `quot(y 44)` was `2.0`; `get(rows 2.0)` is nil
   and `2 == 2.0` is false, so the menu chose nothing and a lobby click asked for
   `/api/matches/` without an id. Neither raised an error. Both look like lint rules (lint
   already caught `pop` and `update` shadowing core and an `&&` in call arguments here).

3. **Two accounts for one player** (ysengine #756). The post has accounts (the `auth`
   plugin) and cloud-save has its own (examples/server/cloud-saves, anonymous, a second token). The
   post could keep the saves, it has the accounts, a database and files, but cloud-save only
   speaks to examples/server/cloud-saves. So the won/lost record follows the cloud-saves account, not
   the player's post account; two players taking turns on one machine share one record.
   *Solved:* cloud-save has a server half now, so the post keeps the record under its own accounts.

4. **No push from the server, so the game polls.** The game asks for the match every 2.5 s
   while it waits for the other player. For play by turns that is fine (an answer is a few
   hundred bytes, and gay-server answers in a millisecond), but a game can't hear the post's
   channels (rooms, #595) because the game's `http` has no WebSocket or server-sent events
   (#248, on demand). Noted, not filed again.

5. **The post can't check a turn.** It keeps the order and whose turn it is; the rules live in
   the game. Both games replay every turn and compare `match-sum`, which catches a
   disagreement but can't say who cheated. gay-server runs YS too, so loading the game's
   `src/10-rules.ys` into the server app would make it authoritative; that is #44's question
   (an authoritative server), so it is noted there rather than filed.

6. **Small things.**
   - Two copies of the game on one machine (how the recorded match was made) share the save
     folder and the secrets file, so the token's secret is named after the account
     (`fernreach-post-<name>`). cloud-save's own bookkeeping (`_cloud-save`) is shared too, and
     one of its pushes got a 409 when both copies saved the record at once.
   - `env.data` reads only top-level data files, so the recorded matches are one
     `data/replays.yaml` holding the post's record files, not a `data/replays/` folder of them.
   - Hotseat needs a curtain between turns so the next player doesn't see the last one's
     plans; that is the game's own screen, as expected.

## Workarounds in the game

- `src/50-view.ys` `board-shapes-of`: `memoize` keeps the ground's shapes per map, since a
  view rebuilds every command each frame.
- `src/40-online.ys`: the secret per account name, polling, and the sum check.
