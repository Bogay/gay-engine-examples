# Wordhenge

Twenty-five rooms whose steles say what the room is like, in a language of eight words that nobody explains,
made with GAY Engine as a small prototype. It asks one question: is it fun to learn a grammar by
rewriting the rules of a room?

A stele's sentence holds for the whole room while its tiles stand. Take a tile off, and the room
changes at once: water stops, a lamp goes out, a door shuts. Put it on another stele, and that
sentence starts to hold. A sentence that is not one does nothing, so every try shows something.

| | |
|---|---|
| Walk | the arrow keys |
| Swap a slot with your hand | stand by a stele, then 1 to 9, or click the slot |
| Start the room again | R |
| Go on, once you are through | Enter |
| Let the next line be spoken, in the last four rooms | Enter or Space |
| Skip to the next room, or go back one | N, B |
| Open or shut the notebook | Tab, or click `Tab: notes` |

Walking out of a room shows the time it took and the swaps it cost, tries given up with R
included. After the last room a list gives every room's cost and the sum; a room skipped with N
shows a dash.

In the last four rooms the steles are rewritten by themselves, one line each time you press Enter. The
tile of the next line hangs over the slot it goes into, and an empty frame there means that the slot
is emptied. Nothing is timed. If the floor you stand on shuts when the line is spoken, or
the last line leaves you with no way out, you are caught and the rite starts again from its first line.
The room's cost says how often that was.

The row at the bottom shows every stele's slots. Dark tiles are carved in and stay. The bar over a
stele is teal while it speaks, amber while it waits, red when its tiles are not a sentence, and
violet when it and another stele want one thing two ways, or when it asks for what cannot be. The
standing stone has the same colour at its foot. The slots you can change now are framed in gold, with
the number key under each.

A room is terraces on a cliff at dusk, seen at a slant: Up goes up and a little to the left. Where nothing
is drawn there is no floor.

| In the picture | What it is |
|---|---|
| grey stone | floor |
| warm stone, dark violet stone | floor that needs a lamp, while it is lit and while it is not |
| a blue-grey channel, a pale one full of water | low floor while it is dry, and while it is flooded |
| a channel with deep blue running water | the bed of a spring: you can cross it while it is dry |
| a lantern tower, a spring in the rock | a lamp, a water |
| a stone gate with a red leaf, or with a gold sill and nothing in it | a door, shut and open |
| a tall gate full of light | the way out |

The notebook lists every sign met so far. Up and Down choose one, and typing writes your guess at
what it means, ten characters at most, in Latin letters or Chinese (an input method works too). The
game never says whether a guess is right. Under the slots it reads the stele you stand by in your
own words, with `?` for a sign that has no note yet and `.` for an empty slot. Notes
are saved when the notebook shuts.

## The language

Reading this spoils the game: working it out is the puzzle.

| Word | Meaning |
|---|---|
| TOR, MIR, SOL | a door, water, a lamp |
| PA | astir: a door open, water flowing, a lamp lit. One word for all three |
| TI | three, with the PAs beside it: one after it adds one, one before it takes one away |
| NU | not: before a thing, all the others; before a number, less than that number |
| SA | when |
| KA | as: at least as astir as. NU KA is less astir than |

A clause is `[NU] thing [number] [NU number]` or `[NU] thing [NU] KA thing`, and a sentence is a clause,
or `SA clause clause`. A number is a run of PA, and from the fifteenth room on of PA and TI.

- `TOR NU PA` is "the door is not astir". `NU TOR PA` is "what is not a door is astir": the water
  flows and the lamp is lit. One place to the left, and it means something else.
- After SA the first clause is read from the room and the second is made true while the first
  holds. `SA SOL PA TOR PA` opens the door while the lamp is lit, and does not light the lamp.
- Two steles that want one thing two ways both go silent. So does a stele that undoes its own
  reason to speak, such as `SA TOR NU PA TOR PA`: when a room never comes to rest, the steles that
  do not say the same thing all the way round go silent.
- A clash is judged where the room comes to rest. What a thing is left with for a moment on the way
  there does not count.

Each room is there for one of these: PA, NU after a thing, NU before a thing, SA, and SA reading a
clause with NU. The room before the first SA puzzle, Waiting, teaches the amber bar instead of a
word: its SA stele is carved whole and waits, and the one move there is lights the lamp, so the
bar turns teal and the door opens. Before there was such a room, the first player had to be told
what amber means to get through the SA puzzle.

### Degrees

From the seventh room on some things are great: they have a second step. A great lamp at 1 lights
the floor near it and at 2 the floor further off; a great water at 1 fills its bed and at 2 floods
the low floor too. A dark plate on every thing shows its level in pips,
with a ring round the level it rests at.

There is no new word for this. PA said twice is "at least two", and NU takes the whole run of PA
after it:

| Words | Level |
|---|---|
| `MIR PA` | 1 or more |
| `MIR PA PA` | 2 |
| `MIR NU PA` | 0 |
| `MIR NU PA PA` | 1 or less |
| `MIR PA NU PA PA` | 1 and no more |
| `MIR PA NU PA` | 1 or more, and less than 1: the stele clashes with itself (violet) |

A sentence does not set a level. It says where the level may be, and the thing stays as near its
rest as that lets it. A water that rests full does not move for `MIR PA`, because it is so already.
Two steles can say together what neither says alone: `MIR PA` on one and `MIR NU PA PA` on the
other leave the water at 1. They clash only when no level is left. In the first six rooms, where
every thing has two levels, this is what the steles did before.

Rooms 7 to 9 are there for these: a second PA (Further), two steles together (Together), and one
and no more for a thing that rests full (No further). The tenth, Weir, teaches nothing new: it is
the first room with enough places (147) that trying everything is slow.

### As

From the eleventh room on, KA makes one thing depend on another. The sentence asks something only of
the first thing; the level of the second is read from the room.

| Words | The water |
|---|---|
| `MIR KA SOL` | at least as high as the lamp: rises with it, and stays where it is if it rests higher |
| `MIR NU KA SOL` | lower than the lamp |
| `NU MIR KA SOL` | is not spoken of: whatever is neither water nor a lamp is at least as high as the lamp |
| `SA MIR KA SOL ...` | is read: while it is at least as high as the lamp |

- `MIR KA SOL` and `SOL KA MIR` are two different sentences. The first moves the water, the second the
  lamp. Both together tie the two at the higher.
- A thing with two levels is as high as it can be at 1, so a door is open for a lamp at 1 or 2.
- Nothing is lower than 0. While the lamp is dark, `MIR NU KA SOL` clashes with itself (violet), and it
  speaks again when the lamp is lit.
- `SOL KA MIR` and `MIR NU KA SOL` go together only while something else holds the lamp up. Otherwise
  each pulls the other down until the water has nothing to be under.

Room 11 (As) shows KA, 12 (Below) NU KA, in 13 (Turned round) the two things have to change places,
and 14 (Sluice) is the loop of the last point.

### From

From the fifteenth room on there is TI, which is worth three, and things have up to five steps. A
number is 3 for every TI, plus 1 for every PA after the last TI, minus 1 for every other PA. With no
TI every PA adds 1, as before.

| Number | Worth |
|---|---|
| `TI` | 3 |
| `TI PA` | 4 |
| `TI PA PA` | 5 |
| `PA TI` | 2 |
| `PA PA TI` | 1 |
| `PA TI PA` | 3 |
| `TI TI` | 6 |
| `PA PA PA TI` | 0: not a number, so the stele has no sentence (red) |

The same two tiles are another number the other way round, as IV and VI are in Roman numerals. Some
spoken languages count down like this too: Latin 18 and 19 are "two from twenty" and "one from
twenty", and Yoruba 15 to 19 are twenty less five down to twenty less one.

Everything else stays: `MIR TI` is water at 3 or more, `MIR NU TI` at 2 or less, and `TOR TI` opens a
door, which has no step above 1. Floors answer to a level the room gives them. Far floor that needs more
is paler while dark, and low floor that floods later is paler too, like a higher bank.
Any lit floor is warm. Flooded floor is pale and still, while water in its own bed is a deeper blue and
moves.

| Room | What it shows |
|---|---|
| 15, Three | one TI is three steps out of five, on the water and then on the lamp |
| 16, And one | PA after TI is one more: the last floor needs four |
| 17, From | PA before TI is one less. One stele offers both orders, and four floods the way |
| 18, Two from | a second PA before TI takes the lamp down from two to one |
| 19, Lock | two tiles change places on a stele with no slot to spare, with NU before a number and NU KA |
| 20, Tide | nothing new: the lamp at two to fetch the PAs, then the number rebuilt as five, `TI PA PA` |
| 21, Narrows | nothing new: NU and TI in one band, `PA TI NU TI`, and `NU TI PA` made by turning two tiles round |

In Lock the lamp must stand at four and the water at three, for the door reads three and the way
floods at four. `MIR NU KA SOL` puts the water one under the lamp.

Rooms 15 to 19 take few swaps and have few places for a tile, so a player can pass them by trying
and still not be sure of the rule. Tide and Narrows are there to ask for it. Their numbers were in no
room before, a tile can stand in many places, and a wrong number shuts the way to a stele.

- In Tide the water follows the lamp. The PAs lie behind floor that is lit from two and floor that floods
  at three, and the way out is lit at five. A PA in every free slot makes four.
- In Narrows the lamp and the water rest full. The lamp must be at two and no more, for from three on a
  carved stele asks for water at four, which floods the way. The door wants the water at three or more.

### Rites

The number rooms change at once when a tile moves, so trying can take the place of thinking. In a room
with a rite the change comes after the choice: you read what a stele is about to say, work out what
the room will be like, and stand where that leaves you a way on. A guess that fails costs the whole
rite. The words and the rules are those of the rooms before. In these rooms far and low floor
carries as many dots as the level it answers to, since you must know it beforehand.

| Room | Its lines bring the lamp to | What it asks |
|---|---|---|
| 22, Rite | 3, 4 | reading the line before it is spoken: at four only the high bank stays dry |
| 23, Order | 4, 3, 5, 2 | `TI PA`, `PA TI PA`, `PA TI TI` and `PA TI`, with water that follows the lamp |
| 24, Clash | 2, 3, 0, 4, 3 | the third line looks like four, but clashes with a carved `NU TI PA`, so all falls to 0 |
| 25, Burden | 4, 4, 4, 5 | the water is to be two and then three; as the rite is given it is three and then four |

The first player walked through an earlier Clash in 22 seconds by going as far forward as he could and
pressing Enter: the rooms were corridors, and the sentences need not be read. Now they fork, and
what a line has opened further on is mostly what the next one shuts.

- In Order the lamp goes up and down by turns. The good place is the bank by the way in for two
  lines, and then a floor in the middle of the room for two more.
- In Clash the third line shuts the lit floor that leads on, and the dry bank behind you stays. Whoever
  reads it as four leaves that bank for the lit floor or for the high bank beyond it, which is cut off.
  At 0 two banks with the same dots come within reach, and the one nearer the exit has no way out.
- In Burden the first line lights a way along the north wall that goes nowhere.

In Burden there is one loose tile: the PA goes from the lamp's stele to the front of the number that
the rite will write on the water's. Clash and Burden show every line still to come, because a place there
can outlast the next line and still be lost at a later one.

A room gets a rite with `rite` in `data/henge.yaml`, a list of `{stele, slot, word}` counted from 0, and
`ahead: true` shows the later lines too.

## A room cannot be badly made

`src/30-solve.ys` walks every way through a room: every swap of the hand with a slot that can be
reached, and where that lets you walk. `tests/rooms.ys` uses it to prove, each time the rooms or
the language change, that:

- every room without a rite can be left, and in how many swaps at the least (2, 2, 1, 1, 3, 2, 1, 1, 3, 5,
  5, 5, 4, 5, 2, 2, 1, 2, 6, 8 and 7);
- no room is open as you come in;
- no room can be left without the sentence it teaches standing on a stele (`lesson` in
  `data/henge.yaml`), so a room does not let you past the rule it is about. The sentence is matched by meaning, since
  one can now be spelt two ways. From and Two from are about the spelling, so there it is matched
  by its words (`lesson-words`);
- a room shows at most one new word that is not at work on a speaking stele as you come in.

For a room with a rite the solver also goes through the lines. Where you wait counts there, since a line can
cut the part you walk in into pieces, so it asks for every cell. The tests prove that:

- the way out can be walked to after the last line and not before;
- how many cells are caught, still there but lost, and safe at each line;
- waiting without reading does not pass: staying at the start, going as far right as can be, going to the
  right end of one row, or keeping to one row. The one exception is the fourth row of Rite, which is the
  high bank itself;
- going forward without reading does not pass Order, Clash or Burden: waiting on floor that the last
  line opened, on the cell nearest the exit, or on the one furthest from the start on foot, whichever
  of several such cells it is. New floor does pass Rite, which is there to teach how a rite goes;
- going by the dots alone, to the low floor with the most or the far floor with the fewest, does not
  pass Order or Clash;
- at two lines of Order, Clash and Burden every good cell is on floor that could be walked to before
  the last line was spoken;
- Burden cannot be passed without a swap, and the others have none.

The rooms are small on purpose: 2 to 29 places each in the first nine, 24 to 372 in the next five,
3 to 61 in the five after
that, and 284 and 121 in Tide and Narrows. That is how many the solver looks at before it is out, and it is never 400, so trying everything gets you through. The
tests say whether a room teaches its rule, not whether a person sees it: that takes someone playing.

## How it is made

- **A sentence is a vector of words**, and `src/10-words.ys` is the whole language: `parse` and
  `settle`, about 200 lines, with no picture. `tests/words.ys` reads like a grammar.
- **A room is data**: rows of marks, the things, and the steles with their slots
  (`data/henge.yaml`). A new room is a new entry, and the solver tests it without more code.
- **The notebook is the player's own words** (`src/35-notes.ys`): a map from sign to note, edited
  with the prelude's `type-into` and kept in a save slot.
- **The picture is shapes and small shaders** and no image (`src/45-cliff.ys`). It is made from the
  room's grid: the rock, the ledges and the size of a cell follow from the rows, so a new room needs
  no drawing. The panel, the notebook and the last screen are `src/40-view.ys`.
- **The picture eases, the rules do not wait** (`src/42-moves.ys`): a key acts at once, and
  the state only notes under `pic` what changed and when, for `view` to blend. `tests/moves.ys`
  checks that keys pressed on every tick give the same game as keys with a pause between.
- **The glyphs are strokes** in `src/40-view.ys`, drawn with `polylines`. The
  one font is for the notes: [Cubic 11](https://github.com/ACh-K/Cubic-11) (`assets/cubic.ttf`, SIL
  Open Font License, see `assets/cubic-OFL.txt`), which has Chinese characters.

```bash
gay run wordhenge
gay test wordhenge
```

## Not here yet

Words for this and that, both and all, and a stele that speaks of another stele; people to
talk to. [FRICTION.md](FRICTION.md) has what making it showed about the engine.
