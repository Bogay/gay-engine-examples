# Saltmarch

A small real-time strategy game made with GAY Engine as a readiness test. Two colonies
share a salt marsh: rakers bring salt to the hall, salt pays for cairns (room for more
folk), muster yards, pikes and slings, and the side that loses all its buildings loses
the marsh. Play against the computer, online against a friend (lockstep), watch two
computers play, or throw two armies of 100 to 800 units at each other.

| | |
|---|---|
| Select | left drag (shift adds), click, double click: every unit of that kind |
| Order | right click: move, attack, rake salt, help build; with a building selected, its rally point |
| Attack-move | A, then left click |
| Stop | S |
| Train | R (hall: raker), P / S (muster: pike / sling), or the panel's buttons |
| Build | with rakers selected, M (muster), C (cairn), H (hall), then left click (shift: place more) |
| Groups | Ctrl+1..5 keeps the selection, 1..5 brings it back |
| Back | Esc cancels a mode, then goes back to the title (online: to the lobby) |

## The rules are data

- **Units and buildings** are prefabs: `prefabs/rake.yaml`, `pike.yaml`, `sling.yaml`,
  `hall.yaml`, `muster.yaml`, `cairn.yaml`. Their `props` are the numbers: cost, training
  time, hit points, speed, range, damage, sight, what a building trains and how many it
  houses. Change a number there and the next match uses it.
- **The map** is the tilemap layer of `scenes/marsh.yaml` (80 x 50 cells: grass, reeds
  that slow units, pools and rock that block them, salt pans), with the starting halls and
  rakers as its entities. `tools/saltmarch_map.ys` writes it (the same for both sides,
  turned half a turn).
- **The computer's plan** is the `ai:` block of the same file: a build order, what to
  repeat after it, how many soldiers wait at home before it attacks and how many more each
  wave needs, and how many rakers it keeps.

## What it uses

- **The nav plugin** (`requires: [nav]`) for group pathfinding: one `nav-flow` field per
  goal (a cell, or the cells around a building), shared by every unit going there and
  dropped when nobody asks for it. Units follow `nav-step` from cell to cell and keep their
  next cell as a waypoint, so a crowd doesn't fight over the exact middle of a cell.
- **The spatial plugin** (`requires: [spatial]`) for avoidance and targets: one grid of all
  units pushes overlapping units apart (half of them each tick), and one grid per side
  answers "the nearest enemy in sight" with `grid-near`.
- **Fog of war** with the nav plugin again: a side's sight is a `nav-flow` on an all-open
  grid from its units' and buildings' cells, cut off at their sight (`"max"`), every ten
  ticks; the fog is one `tilemap` over the map.
- **Lockstep online play**: every human side's orders come from its own input
  (`net-input`), so both machines run the same match. The relay's lobby screen (the lobby
  prelude) finds a rival.
- **Scene files and prefabs** for the rules, the **ui** prelude's menus, `sprites`
  batches for every unit, `rects`/`circles` batches for health bars and selection rings.

## Playing online

```bash
gay-engine serve                                     # a relay, on port 7878
gay-engine run saltmarch --relay ws://HOST:7878      # each player: Play online, then a room
gay-engine run saltmarch --net ws://HOST:7878/marsh  # or straight into a room
```

The first player to join is blue, the second red. Esc (with nothing selected to cancel)
ends the match for both.

## Running it

```bash
cargo install --git https://github.com/Bogay/ysengine --rev 96f5e46 gay-engine --locked
gay-engine run saltmarch
gay-engine test saltmarch     # 28 checks, online agreement included
```

`assets/` is made by `python3 tools/saltmarch_art.py saltmarch`, the map by
`gay-engine script tools/saltmarch_map.ys saltmarch`.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
