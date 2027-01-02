# Wordhenge 3D

The language puzzle Wordhenge in 3D, where you walk about freely. The game it grew from, flat and
seen from the side, is no longer in this repository: [its last version](https://github.com/Bogay/gay-engine-examples/tree/251f0cfe045e24036c30ab0bed2ef1b097466f95856b989f1c9f69a27e215107/wordhenge).
This one has 29 rooms: the 25 of Wordhenge in their order, 21 where you take the tablets of a stele into your hand and
set them elsewhere and four rites, and then four new rites: "Ascent" with a lift, a thing that needs the depth,
"Tread" with slabs in the floor that feel you stand on them, "Turn" with a bridge that swings round, and "Ballast"
with slabs and a lift together.

```bash
gay run wordhenge-3d
```

| Key | What it does |
| --- | --- |
| Arrows or WASD | Walk. Up is away from you. |
| E or Space | Before a stele or the order stone, when its rim is lit: go up to it and read. You stand still then; E, Space or Escape takes you back. |
| Enter | Speak the next line of the rite, also while you read, which ends the reading. While a line plays, skip to its end; start again when caught or through (Space does these two as well). |
| Tab | The paper, up and down; Escape puts it down too. On one side are the rubbings: the words of every stele you have seen from near, and the rite once you have read the order stone. On the other are your notes. |
| Left, Right | With the paper up: turn it over. |
| Up, Down, typing, Backspace | On the side of the notes: choose a sign, and write what you think it means. |
| V | Look over the whole room, and back. V, R, N and P end the reading. |
| 1 to 9 | While you read a stele: take the tablet of that slot into your hand, set the one you hold there, or change one for the other. |
| R | Start the room again. |
| N, P | The next room and the one before, solved or not. Held, they run through the rooms, four a second. |
| K | How large the room is drawn: twice the canvas, three times, once, or once without sun shadows. |

## What is the same and what is new

The language and Clash are Wordhenge's. The rules began as a copy of its files and have parted from
them since: `src/10-words.ys` knows the lift, the plate and the bridge, and `src/20-room.ys` knows heights and where you stand. What Clash does is
the same. `src/25-play.ys` has the functions of the 2D game that swap, speak and catch, and
`src/40-sheet.ys` draws the signs of the 2D game as rubbings. The notebook is on the back of the rubbings. The last screen is left out.

- You have a place between the cells (`at`), and walk 4.2 cells a second. All rules ask only for
  the cell under you (`pos`). A cell that is not open now is a wall.
- The camera keeps one bearing and follows you less far to the right than you go, so that the
  steles stay in the picture for as long as they can.
- Ground that floods at a higher level stands a little higher, and the water of a terrace rises by
  the same amount a level. So the water covers exactly the floor the rules close.
- Water goes over an edge as a fall (`src/61-water.ys`): shaders bend flat sheets over the lip, tear
  them into strands, and let a fall grow from its lip down and tear off from the top.
- The gold line round you is drawn over everything: a stele can stand between you and the camera.

## A room sets itself up

A room needs only its plan, things and steles in `data/henge.yaml`, as in Wordhenge. `src/48-lay.ys` works out the rest:

- **Steles** look into a plain cell beside them: down the plan if they can, else to the left, else to the right.
  Their bearing changes along the room, is never the camera's nor so far from it that nothing of the face is seen, and is
  chosen so that no other stele or lamp is before the face. Steles that would hide one another, a lamp or you as you come in
  move apart in their cells.
  Each is put together from a heel, a trunk for each slot and a cap with its mark, so it can have any number of slots. There
  are caps for six steles; `sign` gives a stele another than that of its number.
- **The order stone** of a rite stands behind free cells near the way in, moved along the wall to where a stele hides least of it.
- **Water with a bed** (`w` in the floor and not in the rock) gets a sunken channel, a spring at its head, in the wall or as a
  low stone, and its gauge on the wall where no stele hides it.
- **The camera** goes along with you as far as the room is wide, and stays further off in a long one. A room whose way out
  is not in the picture from where you come in is shown whole first, before the camera comes to you
  (`AT-NAME` to `WHOLE-EASE`, `src/50-place.ys`). V shows all of it, and the crags leave free the places from which the
  steles are read.

`lay` of a room in the data overrules any of this; the head of `src/48-lay.ys` lists its keys. Clash, Ascent and Tread have one, and Turn and Ballast for their steles and order stone, since they were
laid out by hand before there were rules. Of the others only three do: Narrows for its gauge, Order for its threshold, and Burden, where
a stele can only be read from behind. Clash has `base: ~`: its terraces are heights of their own (`clash-y`). In the others
the ground is at `base`, and terraces rise 1.3 for each height the rules give them.

## The rooms' names

A room has two names. The English one is for this page and the tests and is never shown. The player has the other (`title` in
`data/henge.yaml`), one to three words of the steles, cut in the threshold: a kerb on the front edge of the ground by where you
come in (`src/63-threshold.ys`). It leans on the rock below the floor, so nobody walks on it and it stands before nothing.

- **Coming in.** The name is alight for three seconds as you come in or start again, and then dull gold. In a room that is shown whole at
  first the camera begins before the threshold, draws back until all is in the picture, and comes to you.
- **Which room it is.** Under the name is a square pip for each room: dull gold for those before, alight for this one, dark for those to come. It turns gold as you go through the gate.
- **Where it lies** is worked out: as near to you as it can be with no water coming over the edge there. `threshold` in `lay` overrules
  it, as in Order, where lower ground would hide it.
- **On the rubbings** the name stands at the head of the sheet.

`tests/names.ys` holds that no two are the same, that each word has been met by then, and that none is what the room teaches; `tests/rooms.ys`, that
none stands on a stele only once the room is solved.

| | English | Name | Says |
| --- | --- | --- | --- |
| 1 | Astir | PA | astir |
| 2 | Not | NU | not |
| 3 | All but | NU TOR | all but the door |
| 4 | Waiting | SA SOL | when the lamp |
| 5 | When | SA | when |
| 6 | Unless | SA NU PA | when not astir |
| 7 | Further | SOL SOL | the lamp, and again the lamp |
| 8 | Together | MIR MIR | water, and water |
| 9 | No further | MIR NU | the water, not |
| 10 | Weir | MIR PA PA | the water, two |
| 11 | As | KA | as |
| 12 | Below | NU PA | less than one |
| 13 | Turned round | MIR SOL | the water, the lamp |
| 14 | Sluice | MIR TOR | the water, the door |
| 15 | Three | TI | three |
| 16 | And one | SOL PA | the lamp, one |
| 17 | From | NU TI | less than three |
| 18 | Two from | NU PA TI | less than two |
| 19 | Lock | TOR NU | the door, not |
| 20 | Tide | MIR KA SOL | the water as the lamp |
| 21 | Narrows | SOL MIR SOL | water between lamps |
| 22 | Rite | PA PA PA | one, one, one |
| 23 | Order | PA SA PA | one when one |
| 24 | Clash | PA NU PA | one, less than one |
| 25 | Burden | TI TI | six, more than anything can have |
| 26 | Ascent | RU | the lift |
| 27 | Tread | LO | the plate |
| 28 | Turn | VEI | the bridge |
| 29 | Ballast | LO RU | the plate, the lift |

## Your notes

The paper has your notes on its back (`src/36-notes.ys`, `src/43-notebook.ys`): every sign met so far, in charcoal, and beside it
your own guess at what it means, ten characters at most. The game never says whether a guess is right.

- **While the paper is up** the room waits: its clock stands still, a film too, and all keys are the paper's. So a note can hold any
  letter, and nothing you type walks, reads, moves a tile or changes the room. The paper comes up with the side you last had.
- **Writing.** A ring of red ink is round the chosen sign. An input method works as in Wordhenge: what it is still composing
  is red and underlined, and until it is done the keys are its own. A long note is written smaller.
- **In the room** (`src/64-slips.ys`). While the camera is close to a stele each tablet with a note has it on a slip of paper to its left; the strokes that
  count the slots are to the right. The words of the order stone have theirs to the right, and the tablet in your hand has one on its
  upper edge. What you hold is before your chest then, to leave the slips free. A sign without a note has no slip.
- **Kept.** Notes stay from room to room and are saved as the paper goes down, in the save slot `wordhenge-3d`, so they are there when the game is started again.
- **The font** is for the notes alone: `assets/clean.ttf`, [Alegreya Sans](https://github.com/huertatipografica/Alegreya-Sans) Regular by
  Huerta Tipográfica, cut down to the ASCII characters, SIL Open Font License 1.1 (`assets/clean-OFL.txt`). Chinese, Japanese and Korean
  notes are drawn with a font the player has (the engine's `font-fallback` effect). Without one they show as blank space of their width, and are
  kept all the same. Letters with accents are not in the font and have no such help.

`tests/notes.ys` types every key of the game with the paper up and finds the room unchanged, and starts the game again from what was saved.

## Tablets in the hand

- **What you hold** you hold up beside you, on the side away from your staff; before a stele, on the side of its face.
- **A number key** acts at once, as in Wordhenge. In the picture the tile leaves its slot and comes to your hand in a quarter
  of a second (`CARRY`, `src/59-hand.ys`), and the one you held goes past it into the slot.
- **Loose and carved in.** A loose tile stands out of its recess in a rim of brass, and an empty recess that takes a tile has the
  rim too. A carved one lies flush under two cramps of stone. The rites have neither, for nothing is loose there.
- **What it changed.** When the tile has moved a lamp, water or a door, the camera goes back until it has you and all that
  changed in the picture, for a second and three quarters, and comes to the stele again if you still read (`SEE-ANSWER`).
- **A door** is a gate with TOR on its lintel and a leaf of red stone, which sinks into the floor as it opens.
- `tests/rooms.ys` finds the fewest swaps for each room with the game's own functions, 2 2 1 1 3 2 1 1 3 5 5 5 4 5 2 2 1 2 6 8 7 as in
  Wordhenge, and then walks each way it found with the keys, with E before each swap and after it. `tests/rites.ys` goes through the four rites of Wordhenge as its
  tests do, and finds the same: how many cells are caught, doomed and safe at each line, and which habits fail.

## The lift

RU is a thing like the lamp and the water: it has levels from 0 to its top and a rest, and every sentence
works on it as on them. "RU TI" is a lift at three or more, "SOL KA RU" a lamp at least as astir as the lift.

- **Height.** A cell lies at 0, or as high as a lift's `at` says of its mark (`at: {b: 2, c: 3}`). The lift's
  own cell is as high as its level. You step only between cells of one height, so the lift joins a terrace
  to the rest only while it stands at just that height. It is the one thing that needs an exact level.
- **Riding.** Whoever stands on it when a line is spoken goes with it. No line can shut it underfoot; it can
  only leave you with no way out.
- **How high it is** is seen, not written (`src/54-lift.ys`). Its shaft has a brass band for each level, and as many
  are out of the ground as the level it is at. A terrace has as many square sockets in its edge beside the
  lift as its height. They and the seam are alight, in green, only while the lift stands level with it.

## Ascent

The lift goes 0, then 0, 3, 2, 3, 0 as the five lines are spoken, and the lamp with it. The way out is on the
terrace at two, over floor that needs the lamp at three. The terrace at three is wider, is lit from two on, and ends
at a gate with no light in it, which leads nowhere. `tests/ascent.ys` goes through every cell each line can be
spoken from, with the game's own walking and speaking. It finds that lines two and three have to be spoken on the lift
and line four on the plain floor at two, and that these fail: never boarding, never leaving the lift, getting off
at the first terrace and staying, and always going to the reachable cell nearest the way out.

Through the gate of a room you come to the next, after two and a half seconds or at once with Enter.

## The plate

LO is a slab let into the floor, with its own sign cut large into its top. It is at 1 while you stand on it, else
at 0, and nothing a stele says moves it: it is only read, after SA ("SA LO PA SOL TI", while you stand there the
lamp is at three or more; "SA LO NU PA SOL TI", while you do not) and after KA ("MIR KA LO"). A clause that asks a plate
to move, or "whatever is not a lamp", leaves it out, so it is never at odds with anything.

- **Several slabs** of one mark are one plate. `on` in the room's data names the mark of the floor they
  lie in, and that floor opens and shuts under them as elsewhere.
- **A step** on or off settles the room again (`worlds`, `step-to?` in `src/20-room.ys`). It is judged by the room as it is
  once you stand there. So a slab in dark floor bears you when your weight lights the lamp, and lit floor that
  goes dark as you leave the slab is a wall. Walking never catches you; only a line does.
- **What it shows** (`src/56-plate.ys`): it sinks in a quarter of a second and its sign and the gap round it light up. They fade
  more slowly as you leave, since you hide the sign while on it. The lamp and the water ease as after a line,
  and the camera stays with you, even when what changed is out of the picture.

## Tread

| After line | Lamp and water, off the slabs | On a slab |
| --- | --- | --- |
| none | 0, 3 | 3, 3 |
| 1: NU into the first stele | 3, 3 | 0, 3 |
| 2: out again | 0, 3 | 3, 3 |
| 3: PA to the second | 0, 4 | 3, 4 |
| 4: NU to the second | 0, 0 | 3, 0 |

Both slabs lie in floor that needs the lamp at three. You cross the first while it lights itself, and speak line one
on the near bank, off every slab; cross the lit way, and speak line two on the far bank; stand on the second slab for
lines three and four, while the water covers the banks and goes; then walk out. `tests/tread.ys` goes through every cell each
line can be spoken from. It finds 6, 5, 1 and 1 cells to win from, and that these fail: never treading on a slab, speaking
every line on one, never moving, speaking all lines first and walking then, and always going to the reachable cell nearest
the way out. The landing at line one and the bay at line two have no sockets and never shut, and lose.

## The bridge

VEI is a span of stone on a post. Its level is the way it points: `arms` in the room's data names the cells it lies over at
each level (`{a: 0, b: 1, c: 2}`), straight runs out from the post and all of one length. Every sentence works on it.

- **What is there.** The post is always floor. Of the spans only that of the present level is there, the rest is air.
- **Riding.** Whoever stands on the span as it turns goes with it, as far from the post as before (`swung-to`, `src/20-room.ys`).
- **A level without a span** draws the bridge up, but not from under your feet: it stays until you step off it (`hung?`).
  No line can shut it under you.
- **What it shows** (`src/53-bridge.ys`): it swings in about a second, a sixth more for a half turn, with you on it. The edge of
  each landing has as many square sockets as the level that brings the span there, none for nought, and they are alight only
  while it lies there. The word lies on the post and stands on its front.

## Turn

The second and third stele bind the lamp and the water to the bridge. The first is spoken to:

| After line | Its words | Bridge, lamp and water |
| --- | --- | --- |
| none | VEI NU TI | 0 |
| 1: PA into the third slot | VEI NU PA TI | 0 |
| 2: PA for the NU | VEI PA PA TI | 1 |
| 3: the TI out | VEI PA PA | 2 |
| 4: TI for the first PA | VEI TI PA | 4 |
| 5: out again | VEI PA | 1 |

You go on to the span for line two, stay on it past the north landing, which leads nowhere, and lie for line four before
floor that needs the lamp at four. The span has to stay under you then, so on the post you are left behind. You cross
the lit floor to the bay, and line five lets the last bank run dry. `tests/turn.ys` goes through every cell each line can be spoken from.
It finds 25, 4, 4, 3 and 2 cells to win from, and that these fail: never on the bridge, on the post throughout, on the
bridge throughout, off at the first landing, never moving, and always going to the reachable cell nearest the way out.

## Ballast

| After line | Lift, lamp and water, off the slabs | On a slab |
| --- | --- | --- |
| none | 0 | 3 |
| 1: NU into the first stele | 3 | 0 |
| 2: PA before the TI | 2 | 0 |
| 3: NU for that PA | 0 | 0 |
| 4: out again | 3 | 0 |

- **From a slab to the lift.** Whether a cell is open is judged by the room as it is once you stand there, as in Tread. How high
  the two cells lie is judged by the room as it is before the step. So you step from the slab on to the lift where your
  weight holds it, and as your weight leaves the slab it goes, and takes you along.
- **Time.** The rules know the new level at once, but you can't step on to a lift or a span that is still on its way, nor off a lift
  that is (`borne`, `src/30-walk.ys`).

As you come in, a slab sends the lift up without you. Line one, from the first slab, turns that round and drowns the
ground behind you. You cross the lit floor to the second slab, which calls the lift, and step over: it rises with you. The terrace at three
leads nowhere; line two brings the lift to two, line three, from the terrace there, dries a ditch, and line four, from
beyond it, lights the last floor. `tests/ballast.ys` finds 1, 2, 1 and 2 cells to win from, and that these fail: speaking never from a slab, always
from one, no lift, staying by the lift, never moving, and always going to the reachable cell nearest the way out. The first slab
has to be spoken from, but plain ground in its place would do as well: it shows what a slab does, and the second is the one that is needed.

## Reading, and what the camera does

There is no panel. The words are on the stones, and you read them by going there and pressing E (`src/35-read.ys`).

- **How they stand.** No stele faces the camera. In Clash the three stand round the landing you come in on, each
  turned to the cell it is read from: 33 and 62 degrees to the right of the camera's line, and 44 to the left. In Ascent the second faces the lift. In Tread they stand as the first and the third of Clash do. From
  afar you see that they are written on, and the glowing marks; for the words you go there.
- **The invitation.** In a cell before a stone's face its mark grows brighter and a soft line of light comes up round the
  face, in a third of a second: it can be read from here. Nothing else happens. Walking past or standing there never
  moves the camera.
- **Reading a stele.** E or Space brings the camera square before it in 0.5 s, and E, Space or Escape takes it back in
  0.4 s. In between the keys for walking do nothing, and the number keys move its tiles; they do so nowhere else, for only here
  can you see which slot is which. From behind or beside a stele nothing is read. In the picture you step
  aside if you would hide the words; the rules still have you where you were.
- **Two stones at one cell.** E takes the one you face, E again the other, and once more lets you go. Escape lets you go at
  once. None of the 29 rooms has such a cell, and `tests/read.ys` tries it in one of its own.
- **The order stone**, the broad slab behind the terrace you begin on, has the rite cut in it, a line to a
  row from the top down: the mark of the stele, as many strokes as the number of the slot, and the word, or a bare frame when the slot is emptied. The row to be spoken
  next glows, and those spoken are dark; it changes as the camera comes back to you. It is read like a
  stele, with E, from the two cells before it. In a room without `ahead` it has the next line alone.
- **The next line** hangs over the stele it goes to, as a tile or, when it empties a slot, as a bare
  frame, with a rod down to the slot.
- **Speaking** is an act (`src/58-call.ys`): you turn to the stele, lift your staff and strike the ground. A ring
  goes out from its foot, and a spark flies from there to the slot, where it arrives with the tile. The camera
  leaves 0.37 s after the key (`STRIKE`).
- **A spoken line** is played in about 3.5 s: to the stele, where the tile goes in; to the water,
  the lamp and the lift, if they change; and back to you. A lift is watched until it stands, with you on it if you are. The rules have acted already, and walking waits.
- **A rubbing** is kept of each stele the camera has been close to, by a visit or by a line, and
  made new each time. After R the steles you have read are shown with their first words.
  Of the order stone it has the lines you have read there, the next one marked.
  Tab brings them up on a sheet of rice paper, in charcoal, in a fifth of a second, and there they stay until Tab or Escape. The mark of a stele has the tint of its
  state there, as on the stone. Words are 12 to 1 against the paper, lines to come 6 to 1, lines spoken 3 to 1.

`src/45-film.ys` has the times in ticks (`STRIKE`, `TO-STELE`, `SEE-TILE`, `TO-EFFECT`, `SEE-EFFECT`, `TO-YOU`,
`READ-IN`, `READ-OUT`, `SWING`) and `src/50-place.ys` the shots (`FOLLOW`, `READ`, `OVER`). How the steles stand is
`src/48-lay.ys`. The tests hold that each has a cell to stand in before its face, and that the
camera touches no rock and no stele on its way.

The order stone is `src/55-order.ys`. It stands on rock of its own in the plan's top row, which is all
wall, so the rules, the walking and `data/henge.yaml` do not know of it. The slab is one model, and the rows are
put together as the game runs from `mark-N`, `notch`, `tablet-WORD` and `tablet-none`, so they serve any
rite; another room needs only the plaques of its own marks, and a place (`order` in `lay`).

## What the scene says itself

No digit or gauge is drawn over the room (`src/52-count.ys`).

- **Which word is which thing** (`src/57-words.ys`). Each thing has its word on it, on the same tile as in the steles: SOL on the
  lantern's plinth, MIR on the water gauge's, RU on the lift's slab and shaft, VEI on the bridge's post, TOR over the door, or the way out where there is none, LO in the plates.
  They are dull gold, and lit while the thing changes.
- **Which slot.** Beside each slot of a stele are strokes let into the stone, one for the first, two for
  the second; past four there is a gap after every fourth. The order stone and the rubbings
  name a slot by the same strokes. The number keys go by them.
- **How high the lamp and the water are.** The lantern has a storey for each level it can have and is alight
  up to the one it is at. Beside the spring stands a shaft with a notch for each level, and water in it. A brass
  collar is at the level each falls back to, at the foot when that is none.
- **What a floor waits for.** As many strokes in its left end: dark sockets until the level is there, then
  alight, warm for the lamp and pale blue for the water. Those of flooded ground are drawn at the water's top.
- **Words.** The room's name is cut in the threshold. Nothing else is written in the picture but your own notes, and no word of English. `tests/clash.ys` goes through all that is drawn to hold this.
- **Keys** (`src/41-keys.ys`). A key is told of at the foot until you have used it once (`used` in the state, for as long as
  the game runs): the key as it is on the keyboard, and a small line drawing of what it does. E is there before a stone, the
  number keys and E with a way back while you read, Tab only once something has been read, and Enter for skipping in the first two films.
  With the paper up the keys are told of that turn it over, choose a sign and put it down, and a pencil says that you can write.
  The letters on the keys are lines too. K shows how fine the room is drawn as a square in one to sixteen parts.
- **Through the gate** the light takes over, the room's pip in the threshold turns gold, and the next room comes. How long it took and
  how many swaps is kept in the state (`cost`) and not shown. After the last room Enter with a turning arrow is told of.
- **The rubbings** are a blank sheet under the room's name until something has been read.

## Being caught

It is staged and not told (`src/62-caught.ys`), when the film of the line has brought the camera home:

- **The floor went dark.** Your slab and those beside it are the last still lit. Cracks run through them, the light goes, and
  you sink to your knees.
- **The floor was flooded.** You go under, until only the tip of the staff is seen.
- **No way out after the last line.** The camera goes up until it has you and the gate in it, and the cells of the
  shortest way that you cannot come to glow red once, from you to the gate.

Then the colour drains out of the picture in a second (`resolve` in `src/70-frame.ys`), and so it stays until Enter
or R. R with a turning arrow shows at the foot if you have not started again before.

## The picture

The canvas is 960 by 640. The room is drawn into one twice as large (K changes it: three times is
smoother and costs a weak GPU dearly, once is cheapest) and brought down with four smooth reads a
pixel, which is `src/70-frame.ys`. The signs, boxes and lines over it are smooth at any
window size. The sky is mixed from its neighbours, so it
shows no bands. `gay shot wordhenge-3d --scale 2` shows it as a window twice as large does.

## The stone

`tools/wordhenge3d_assets.py` makes every model and texture in Blender, in about three seconds:

```bash
blender -b --factory-startup --python tools/wordhenge3d_assets.py
```

It reads the outlines of the signs from `src/05-signs.ys`, which the rubbings are also drawn from, and cuts them into the stone by a boolean difference. A stroke is a
trench 0.04 deep with sloping walls, on a tablet 0.46 wide. Its floor is a material of its own that
glows; its walls take the light. After changing an outline, run the script again: a test fails until then.

`assets/stone.png` (floors, tops), `assets/rock.png` (faces) and `assets/sky.png` (a 2:1 panorama)
are painted pictures (made with Gemini from the concept picture, then evened out by
`tools/wordhenge3d_textures.py DIR`). Stone and rock tile and multiply the game's colours, with 50%
grey changing nothing, so the picture gives the grain and small shifts of hue and the game gives the
colour. `tools/wordhenge3d_assets.py` without `-- models` writes plain noise over them instead.
