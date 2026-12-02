# Gloamwell

A co-op dungeon crawler made with GAY Engine as a readiness test. Two delvers go down a
well into four floors of rooms and halls to bring back the heartstone. Play online with a
friend, or alone with a companion who follows you and swings at what comes close.

| | |
|---|---|
| Move | arrows, WASD, d-pad, left stick |
| Swing your lamp-staff | Space, J, Z, pad A |
| Back | Esc, pad Start |

Monsters (rats, slimes, skulls) cost a delver one light when they touch. A delver out of
light falls; the other stands beside them for two seconds to get them up. Both down and
the run is over. Both delvers on the stairs go deeper; the heartstone lies in the last room
of the fourth floor, and the run is won back on that floor's stairs.

## Playing online

```bash
gay-engine serve                                   # a relay, on port 7878
gay-engine run gloamwell --relay ws://HOST:7878    # each player: Play online, then a room
gay-engine run gloamwell --net ws://HOST:7878/my-room   # or straight into a room
```

The game uses rollback netcode (`netcode: rollback`): each machine runs ahead on a guess of
the other player's input and runs the ticks again when the guess was wrong.

## The hall of delvers

`../gloamwell-hall` is a small [gay-server](https://github.com/Bogay/ysengine/blob/main/docs/server.md)
app that keeps finished runs; the title shows the best five.

```bash
cargo install --git https://github.com/Bogay/ysengine --rev 5611b6d gay-server --locked
gay-server run gloamwell-hall          # http://127.0.0.1:8787, the address the game asks
gay-server test gloamwell-hall --db    # its tests (8 checks)
```

Online games can't make requests, so an online run is saved and sent the next time the game
starts offline. The hall allows any origin (CORS), so a web export of the game reaches it too.
Without the server the title says the hall is closed and everything else works.

## What it uses

- **The procgen package** (`requires: [procgen]`): `procgen-rooms` on a roll stream per run
  and floor (`roll-on`), `procgen-scatter` for monsters and items, `grid-flood` for the
  stairs (the farthest cell from the start).
- **Pathfinding**: one `tilemap-flow` field from the standing delvers' cells, rebuilt only
  when one of them changes cell; every monster reads it with `flow-step`.
- **Online play**: the relay's lobby (the lobby prelude's screen), `net-input` for each
  player, rollback, and the desync check.
- **gay-server** for the hall, the **http** prelude and **saves**.

## Running it

```bash
gay-engine run gloamwell
gay-engine test gloamwell     # 25 checks, online and hall ones included
```

`assets/` is made by `python3 tools/gloamwell_art.py gloamwell`.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
