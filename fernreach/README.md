# Fernreach

An original turn-based tactics game made with GAY Engine, on a hex map. Moss and Ember, five
units a side, fight over the fens: rivers with fords, fernwood, hills, rock and the standing
stones. In each turn every unit may walk once and then strike, mend or wait. Win by routing the
other side, or by holding the stones longest over twelve rounds.

Play the computer, play a friend at one machine (hotseat), or play a friend by turns online,
each on their own machine and in their own time, through **fernreach-post**, a small gay-server
app in this repo that you run yourself. The title screen also plays back a match that was played
online.

| | |
|---|---|
| Pick a unit | click it (or move the cursor with the arrows and press Enter); Tab picks the next unit that hasn't acted |
| Walk | click a blue hex |
| Strike or mend | click a unit ringed red (an enemy in reach) or green (a friend beside a mender) |
| Wait, undo, end | Space, Backspace (undo the last walk), E; or the buttons on the right |
| Title | up and down pick, left and right change the map, Enter plays, P watches the computer play both sides |
| Online | P during a match lets the computer play your side (and P again takes it back); Esc goes back to your matches |

A gamepad works too: the d-pad moves the cursor, A picks, X waits, Y undoes, Start ends the turn.

## The units and the ground

| Unit | hp | walk | strike | guard | reach | |
|---|---|---|---|---|---|---|
| Warden | 12 | 3 | 5 | 2 | 1 | |
| Lancer | 10 | 5 | 4 | 1 | 1 | +2 strike after walking 3 or more |
| Archer | 8 | 3 | 4 | 0 | 2-3 | +1 reach on a hill; rock blocks arrows |
| Mender | 7 | 3 | | 0 | | mends a neighbour 4 |

A strike does strike minus guard minus the ground's defence (at least 1). The target strikes
back, 1 less, if it lives and can reach. Fernwood and hills cost 2 to enter and add 1 defence;
water and rock can't be entered. A unit next to an enemy stops there (zone of control). Each
stone scores a point for the side holding it when it ends its turn, and mends 2 at the start of
its holder's turn.

## How it is made

- **The rules are data in, data out** (`src/10-rules.ys`). A match is its map and the list of
  actions taken; `apply-action` is the only thing that changes one, and an illegal action
  changes nothing. So the same code plays a match, replays one from its actions, checks an
  online opponent's turn, and undoes a walk (the screen keeps the match from before it).
- **The hex package** does the geometry: `hex-from-offset` reads the maps (`data/maps.yaml`,
  odd-r rows), `hex-layout`, `hex-to-pixel`, `hex-from-pixel` and `hex-corners` draw and pick,
  `hex-line` finds what blocks an arrow. Walking is the game's own Dijkstra over the hexes,
  because the walk has costs and stops next to an enemy (FRICTION.md).
- **The computer** (`src/20-ai.ys`) scores every walk and strike for each unit in turn: damage
  dealt and taken, the threat of where it would stand, the stones, and drawing closer as the
  rounds go by. It thinks in about 30 ms a unit.
- **Everything is drawn with shapes**: hex polygons, tokens with a glyph per kind, health bars,
  the walk animated along its path. The sounds are made by the synth plugin.

## Online by turns

`fernreach-post/` (beside this folder) is the other half: a gay-server app with the `auth`
package (accounts with a name and a password, API tokens), SQLite for matches and turns, and
the server's files for the record of each finished match.

```bash
gay-server dev fernreach-post            # http://127.0.0.1:8790
gay-engine run fernreach                 # Online by turns: make an account, N opens a match
gay-engine run fernreach                 # a second copy (or another machine): sign up, join it
```

- The post keeps each match's turns in order and says whose turn it is. It does not play the
  rules: a game sends its turn's actions with `match-sum`, the match's fingerprint after them,
  and the other game replays them and compares, so a game that disagrees says so.
- The game asks the post every 2.5 seconds while it waits for the other player (the `http`
  effect), and the other player's actions walk and strike on screen like the computer's.
- The token from signing in is kept with `secret-set` (never in the state, saves or
  recordings) and goes out as the Authorization header. The game remembers only the name.
- Your won/lost record is the save slot `record`; the cloud-save package can keep it on
  backend/cloud-saves too (the engine repo's `gay-server run backend/cloud-saves`, port 8788;
  C in the matches list makes the account), so it follows you to another machine.
- A finished match is written to the post's files as `records/match-N.yaml` and served at
  `/records/match-N.yaml`. `data/replays.yaml` holds one, a match on Cairn Steps played
  through the post by two copies of the game with the computer on both sides; Watch a match
  recorded online plays it back.

In the browser gallery online play is off (there is no post to reach); the computer, hotseat
and the recorded match all work there.

`assets/outfit.ttf` is the Outfit font (SIL Open Font License, `assets/outfit-OFL.txt`),
copied from Thornwake.

## Checks

```bash
gay-engine test fernreach                  # rules, the computer, the screens, online turns (faked answers), the recording
gay-engine lint fernreach
gay-server test fernreach-post --db         # what needs no account
gay-server lint fernreach-post
gay-server dev fernreach-post & python3 fernreach-post/e2e.py   # two accounts play a match over HTTP
```

The friction log is in [FRICTION.md](FRICTION.md).
