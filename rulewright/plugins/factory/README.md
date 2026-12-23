# factory: belts and machines that sleep

Runs the inside of a factory game: machines that turn some items into others, and belts that carry
them. Take it when a game has more belts than it could move item by item. It draws nothing and
knows no item by name. What machines do is rules in data.

```yaml
!ys-0

KINDS =::
  mine:
    rules:
    - {make: {ore: 1}, ticks: 30}
  furnace:
    rules:
    - {take: {ore: 2}, make: {plate: 1}, ticks: 60}
  depot:
    rules:
    - {eat: any}

defn config()::
  title: Three machines
  engine: "0.6"
  requires: [factory]

defn init(env):
  f =: factory-new(KINDS)
  f =: factory-machine(factory-machine(factory-machine(f "mine" 1 1) "furnace" 6 1) "depot" 11 1)
  f =: factory-line(factory-line(f 0 1 [[1 1] [6 1]]) 1 2 [[6 1] [11 1]])
  =>: hash-map("f" f)

defn update(s in): assoc(s "f" factory-step(s.f))

defn view(s):
  mapv(\(hash-map("circle" [(_.0 * 20) (_.1 * 20) 4])) concat(factory-items(s.f 0) factory-items(s.f 1)))
```

## Using it

Copy this folder to the game's `plugins/factory/` and name it: `requires: [factory]`. The factory
is one map of plain values in the game's state, so replays and rollback work as they do for the
rest of it.

## Writing rules

A machine's kind is a list of rules. One rule does one of three things:

| Rule | What it does |
|---|---|
| `{take: {ore: 2}, make: {plate: 1}, ticks: 60}` | takes the items it needs from the belts in, works for `ticks` (default 60) and puts what it made on the belts out in turn; without `take` it makes something from nothing, as a mine does |
| `{pass: ore, to: 1}` | hands an item, a list of items or `any` straight on to belt out number `to` (from 0), or to each in turn without `to`. `to: [0, 0, 1]` takes turns by that list, two for belt 0 and one for belt 1, and past a full one; this is a splitter, a merger or a sorter |
| `{eat: any}` | takes items out of the factory and counts them in `f.eaten` |

- The first `make` rule that has its items runs. `when: [[wire, '<', 6]]` adds conditions on what
  the machine holds, made items that wait to leave included (`<`, `<=`, `>`, `>=`), and all of them
  must hold. A name set with `factory-signal` reads that number instead.
- For an item that arrives, the first rule that names it counts, and then a rule for `any`. An item
  no rule wants stays on the belt and blocks it. Rules that `take` the same item share what is in.
- `pass` rules for the same item are tried in order, and the first whose `when` holds takes it. One
  with `free: true` also needs room on its belt at once, so the next rule gets what it can't send.
- An item one rule makes and another takes stays in the machine: a bench can make its own wire.
- `setup: gear` in a rule names what the machine must be set up for. Going from one to another takes
  the kind's `change` ticks (`change: 360`), when it makes nothing: `m.making.do` is `"change"` then,
  and `m.setup` says what it is set up for. The first one is free.
- `keep: [heat]` in a kind names items that stay in although no rule takes them now.
- A kind may set `store`, how many of each item it takes in at least (default 2, and always enough
  for two runs), and `room`, how many made items may wait to get out before it stops (default 4).

Rules are plain values, so they can come from a file in `data/` or be made while the game runs:
`factory-set-rules` gives one machine its own.

## Functions

| Function | What it does |
|---|---|
| `factory-new(kinds)` | An empty factory at tick 0. `kinds` maps a name to `{"rules" [...]}`. |
| `factory-machine(f kind x y)` | Adds a machine and returns the factory. Machines are numbered from 0 as they are added. `x` and `y` are kept for the drawing. |
| `factory-line(f a b path opts={})` | Adds a belt from machine `a` to machine `b` along `path`, a list of `[x y]` corners in tiles. `"speed"` is the ticks an item takes a tile (16), `"gap"` the least ticks between two items (8). |
| `factory-remove-line(f id)` | Takes belt `id` away with what rides on it. |
| `factory-remove-machine(f id)` | Takes machine `id` away with what it holds and every belt that touches it. |
| `factory-set-rules(f id rules)` | Gives machine `id` rules of its own from now on. What it holds and what it is making stay. |
| `factory-signal(f name value)` | Sets a number that any machine's `when` can read, from the next tick on. Only the machines that read it wake up. |
| `factory-withdraw(f id item n)` | Takes `n` of an item out of what machine `id` holds, as for a sale. |
| `factory-holds(m item)`, `factory-reads(f m name)`, `factory-when?(f m rule)` | What a machine (one of `f.machines`) holds, what its `when` reads under a name, and whether a rule's `when` holds, for showing why it stands still. |
| `factory-step(f)` | Runs one tick. |
| `factory-items(f id)` | The items on belt `id` as `[[x y item] ...]`, front first. |
| `factory-quads(out names f l size)` | Adds the items on belt `l` (one of `f.lines`) to two flat lists for a `sprites` batch: `x y size size` each to `out`, and the item's name to `names`. Returns `[out names]`. |
| `factory-riders(l)` | The items on belt `l` for a `riders` draw command: `[riders names]`, two flat lists that hold until the belt is in `f.changed`. |
| `factory-riding(f)` | How many items are on all the belts. |
| `factory-save(f)` | What to save. |
| `factory-load(kinds data)` | A saved factory, going on with `kinds`. |

A factory `f` has `f.t` (its tick), `f.machines`, `f.lines`, `f.eaten` (items eaten, by name),
`f.wakes` (turns machines have taken so far) and `f.changed` (the ids of the belts something got on
or off in this tick; an id can be there twice). A belt has `path`, its corners as a flat list,
`speed`, in tiles a tick, and `carried`, how many items have got on it so far.

## Drawing many items

A `riders` draw command moves sprites along paths by itself, so the game makes a belt's items again
only when something gets on or off. Keep them by belt id (`[]` for a new belt), and give the command
one entry a belt:

```yaml
defn riders-of(f id): first(factory-riders(nth(f.lines id)))

defn step(s):
  f =: factory-step(s.f)
  =>: merge(s {"f" f "riders" reduce(\(assoc(_1 _2 riders-of(f _2))) s.riders f.changed)})

defn view(s):
  belts =: hash-map("riders" s.riders "paths" mapv(\(_.path) s.f.lines) "speeds" mapv(\(_.speed) s.f.lines) "now" s.f.t)
  =>: vector(hash-map("group" [merge(belts {"sprite" "item" "size" [0.4 0.4]})] "scale" 20))
```

Rulewright's big works does this with a sheet of items and one command a block, so blocks out of view
cost nothing (`src/55-big-view.ys`). `factory-quads` gives the places themselves, for a game that
needs them every tick.

## How it stays cheap

- **A belt is never moved.** It keeps the tick each item got on and the tick the last one got off.
  Where an item is follows from those: it rides freely until it meets the queue, and the queue
  moves up one place after each item taken. Only getting on and off costs anything.
- **A machine sleeps** until the tick something can happen to it: its work is done, the next item
  arrives, or a full belt has room again. `f.wheel` lists who wakes at which tick.
- The order machines wake in within a tick doesn't change the result.

## Cost

On a 2.1 GHz cloud core a machine's turn takes about 25 µs, and a machine takes a turn about once in
30 ticks in Rulewright's big works, which has 3,600 belts and 3,165 machines and spends about 3.8 ms
a tick on them with the profiler on.
Working out where items are in YS (`factory-quads`) takes about 1 µs an item each time; with
`factory-riders` only the belts that changed cost anything, and the engine takes about 0.3 µs an item
a frame.

## Limits

- Items get on at a belt's start and off at its end, nowhere between: a belt that joins another
  joins it at a machine with a `pass` rule.
- A machine or belt that was taken away leaves an entry with `gone` in `f.machines` or `f.lines`, so
  ids never move; skip those when you draw. A factory that is rebuilt all the time grows by them.
- `to: 1` in a `pass` rule counts the belts out a machine has now, in the order they were added. After
  one is taken away, give a machine with such rules new ones.
- Each machine takes at most one item from each belt in a tick.

## Tests

`tests/factory.ys` in the game compares a belt with one that moves every item every tick, and a
factory of sleeping machines with the same one where every machine wakes every tick, in reverse
order. `tests/random.ys` does the second for 60 random factories, half of which lose and gain belts
and machines while they run.
