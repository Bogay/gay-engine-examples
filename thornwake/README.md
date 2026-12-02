# Thornwake

A deckbuilding roguelike made with GAY Engine as a readiness test. A hedge witch cuts a
path through the Thornwood to the Briar Heart. Fight with a deck of cards, take a new
card after each fight, and choose your way up a branching map of fights, elites,
campfires, a peddler, chests and strange happenings. Each run earns embers, which unlock
more cards and relics for the runs after it.

| | |
|---|---|
| Play a card | click it, or drag it up; drop it on a foe (or click one) when it needs a target |
| Put a card back | right click, Esc |
| Keyboard and pad | 1-9 or left/right and Enter pick a card, left/right pick the foe, Enter plays; E (pad Y) ends the turn |
| Your deck | Tab (pad Back), or the deck in the top bar |
| Pause | P, Esc (pad Start), on the map and in fights |

The title menu has **Continue** (the run in progress comes back at the step it was
saved at), **Grimoire** (every card, what is still locked, embers and the last run) and
**Watch the witch** (an autopilot plays runs by itself, for watching, profiling and the
soak test; its runs don't count).

30 cards (with upgrades), 12 relics, 8 foes in 12 encounters (two elites and the boss),
5 events, and a 12-floor map with a boss on top.

## What it uses

- **Content as data.** Cards, relics, foes, encounters and events are YAML
  (`src/01-cards.ys` to `src/04-events.ys`, in YS data mode; `data/` would only take JSON,
  see FRICTION.md). Every card, foe move and relic does the same kind of steps
  (`[dmg, 6]`, `[apply, vuln, 2]`, `[draw, 2]`), run by one interpreter
  (`src/10-effects.ys`); events do run-level steps (`[gold, 60]`, `[remove]`).
- **Rich text** everywhere: card text with live numbers (damage in green or red with
  strength, weak and vulnerable), the game's own tags (`[kw Poison]` keywords with
  tooltips, `[hp]`, `[gold]` icons), event stories with a typewriter, `[wave]` and
  `[shake]`. Card layouts are cached (see FRICTION.md).
- **The ui kit**: menus and buttons with keyboard and gamepad focus; the rest (the hand,
  the map, the deck grid, tooltips) is hand-drawn with `group` (scale for the lifted
  card, `clip` for the scrolling deck), `polyline` (the aiming arrow) and a repeating
  sprite (the map's parchment).
- **The scene stack**: pause and the deck screen are pushed over the map, a fight, the
  campfire, an event or the shop.
- **Saves**: the run in the `run` slot, saved at every step on the map (Continue comes
  back to the same fight, event or shop, because everything random about a step is
  rolled when it is chosen); embers, wins, the best floor and the last ten runs in the
  `meta` slot.
- **rng**: the run and each fight roll on their own seeds (`roll-weighted` for rarities
  and foe moves, `roll-shuffle` for the draw pile).

## Running it

```bash
gay-engine run thornwake                 # play
gay-engine test thornwake                # the tests in tests/
```

`assets/` is made by `python3 tools/thornwake_art.py thornwake`, except the Outfit font
(`assets/outfit.ttf`, SIL Open Font License, `assets/outfit-OFL.txt`), copied from the
engine's samples.

See [FRICTION.md](FRICTION.md) for what building it showed about the engine.
