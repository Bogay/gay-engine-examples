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
cheapest thing, - and = turn the horn (more orcs, 60% more income a step), P changes between the pixel look and the smooth one, T shows how many each weapon took, F9 plays by itself, Esc goes back to the title. "壓力測試" on the title fills the
whole field with about a million orcs and buys everything; F1 shows the frame rate.

## Who comes

- Squads with shields (blue) take a quarter of what falls on them, but fire, rail, rockets, feet and beams go through.
- Sappers carry powder kegs to the walls, with shields in front and overhead (`src/46-sappers.ys`). Shot far off they only
  fall. Within 14 ranks of a wall their fuses burn (they flash), and from then on a hit sets the kegs off, one after the
  other. Who gets there blows up a piece of wall, or hurts the city's wall.
- Siege beasts have a life of their own (`src/45-foes.ys`) and beat on the wall. Kings come at 4, 8 and 12 minutes.
- Golden orcs run across the field with a sack, and are gone if nobody stops them.

## A run

A run is fifteen minutes. The horde grows by the clock (`TIDES` in `src/50-play.ys`), the last three minutes are the full
field, and who still stands then has won. The wall can fall twice; the third time the run is lost.

- The shop (`src/40-shop.ys`) sells plain numbers. A price depends on how many things were bought so far.
- A king that falls makes the next thing in the shop free and mends half the city's wall. By itself the wall mends slowly,
  up to 1% a second with the shop's upgrade (`mend`).
- Small mechs (`src/46-minis.ys`) keep a strip of the field each: one from the start, up to five.
- In the last minute the far field fills up again as fast as it is shot empty (`reinforce`).
- Cards (`src/49-cards.ys`) change how it is played: one of three, at 400, 6,000, 60,000 and 400,000 kills and for each
  king. Only cards for what the player has are dealt, and the first belongs to what is in use. R deals again, three times.

`tools/balance/run.py` lets bots with different ways to play go through whole runs without a picture, and prints how each
fared, how long it waited for its upgrades and which cards it was offered and took. `card-<id>` plays with one card alone,
`nocards` with none, `no-<good>` without a thing from the shop. Bots can't tell whether it is fun.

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

What it can't do: an orc of the tide has no will of its own. It can't choose its own way, pick a target or carry its own hit
points. The few beasts have data of their own for that.
The sort of an orc is one more number for its cell, in a second canvas (`kinds`).

## Round the rocks and the walls

Q builds: the left button puts a piece of wall, the right one takes it back. The tide goes round whatever stands there
and squeezes through the gaps, where a blast takes many more of them. Where the walls close the field, the horde climbs
over the weakest piece and treads it down; what fell can be put up again after fifteen seconds.

They don't all walk into the same gap either. Once a second they weigh how many are on their way for each open cell of a
row of walls, and it counts for more when many of them die there (`crush`). When it is too much, up to four other pieces are
stormed as well: weak ones, away from the gap and from the columns where the most fell of late (`targets`). When the guns
thin them out, they leave the wall alone again.

The lanes bend. `src/05-way.ys` makes a table of how far each lane is pushed aside at each depth, for any set of blocked
cells, so that none crosses another and none goes through a wall. The blasts and the shaders both read it, so the counts
stay exact. It is made anew when a wall is put or falls: about 4 ms for which cells lead on to the city wall, and then
eight rows a tick. The shaders ease towards it, so the orcs walk over to their new way. `src/48-forts.ys` has the pieces.

`bench/agents` is the other way that was tried: every orc is a pixel of a 1024 by
1024 `feedback` canvas and finds its own way. It draws a million, but the game can't read the picture, so it doesn't know
who died or who came to the wall.

## Files

`src/30-mech.ys` is the mech: box parts made in Strideyard and baked by `tools/bake_mech.py`, with a small gait of
its own. The small mechs' parts (`assets/mini-*.glb`) are in `tools/mini_parts.ys`, made of the same plates, joints
and hoses: put that file in a copy of Strideyard's `src/` and bake `mini-parts()` the same way. The wall, its towers, guns and houses, and the walls one builds are in
`tools/wall_parts.ys` (`wall-parts()`), baked likewise. `src/57-rocks.ys` makes the rocks and what lies on the field, and
`tools/make_ground.py` the grain of ground and rock (`assets/land.png`). `src/40-shop.ys` holds the prices, `src/50-play.ys` one tick of the battle, and the bot for F9.
`assets/ui.ttf` is Noto Sans TC Bold (OFL, `assets/ui-LICENSE.txt`) with only the letters that the game uses: make
it anew when a text changes.
