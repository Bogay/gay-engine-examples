# Tidewall (獸潮)

A prototype of an incremental game with a horde that grows from a handful of orcs to a million. It asks
two things: how many figures GAY Engine carries, and whether ten minutes of upgrades are fun.

```bash
gay run tidewall
gay test tidewall
```

Keys: the mouse aims and the weapon in hand fires by itself; hold the left button on the ground or W A S D to walk
(the feet take whom they meet). 1, 2, 3 or the wheel change the weapon (cannons, fire, rail), E fires rockets, F or
the right button leaps, space calls the sky fire. They come with the kills, the sky fire from the shop. B buys the
cheapest thing, - and = turn the horn, F9 plays by itself, Esc goes back to the title. "壓力測試" on the title fills the
whole field with about a million orcs and buys everything; F1 shows the frame rate.

## Who comes

- Squads with shields (blue) take a quarter of what falls on them, but fire, rail, rockets, feet and beams go through.
- Squads with powder kegs (red, blinking) blow up when one of them dies, and light the kegs near them.
- Siege beasts have a life of their own (`src/45-foes.ys`) and beat on the wall. A king comes at 10,000 kills.
- Golden orcs run across the field with a sack, and are gone if nobody stops them.

## How a million orcs fit

- No orc has data. The field is 128 lanes by 128 ranks, and a cell holds a number of heads, 0 to 64
  (`src/10-tide.ys`). All walk at one speed, so the ranks are a ring and a step of the march changes one number.
- The graphics card keeps the same numbers in a small `feedback` canvas. Each tick it gets the new ranks and
  the blasts, at most twelve, and takes the heads off by itself (`src/20-tide-view.ys`).
- One mesh holds 16 by 16 cells of eight orcs. It is drawn once for each tile and layer that is in use, and the
  vertex shader looks up its cell: heads that are there walk, those the last blast took fly, the rest are folded away.
- Only tiles in the picture are drawn. The first sixteen heads of a cell get an orc each; past that one orc stands
  for three heads, or six far away (`DETAIL`). With a full field that is 6 million vertices a frame in place of 31.
- So an update costs the same with ten orcs as with a million, and the limit is the graphics card.

What it can't do: an orc of the tide has no will of its own. It can't go round a rock, pick a target or carry its own hit
points. The few beasts have data of their own for that.
The sort of an orc is one more number for its cell, in a second canvas (`kinds`).

## Round the rocks

The lanes bend. `src/05-way.ys` makes a table of how far each lane is pushed aside at each depth, so that none crosses
another and none goes through a rock; the blasts and the shaders both read it. The counts stay exact, and other
obstacles only need another table. `bench/agents` is the other way that was tried: every orc is a pixel of a 1024 by
1024 `feedback` canvas and finds its own way. It draws a million, but the game can't read the picture, so it doesn't know
who died or who came to the wall.

## Files

`src/30-mech.ys` is the mech: box parts made in Strideyard and baked by `tools/bake_mech.py`, with a small gait of
its own. `src/40-shop.ys` holds the prices, `src/50-play.ys` one tick of the battle, and the bot for F9.
`assets/ui.ttf` is Noto Sans TC Bold (OFL, `assets/ui-LICENSE.txt`) with only the letters that the game uses: make
it anew when a text changes.
