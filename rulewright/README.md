# Rulewright

A small works that you lay out yourself, whose machines follow rules you put in order. Made with GAY
Engine as a prototype: a machine is a box with up to three rules and nothing to build inside, so the
time goes into the whole works.

Ore and coal become plates, plates become gears, and a shift asks for seven orders in about two
minutes. An order pays when it leaves in time. Every coal burnt costs five coins, and every machine
and belt costs coins each shift.

| | |
|---|---|
| Place a machine | on the Build page click one, or press 1 to 5, then click where it stands |
| Lay a belt | press 6, click the machine it leaves and the one it leads to; clicks between are corners |
| Move a machine | drag it, and its belts find a new way |
| Take away | right click a machine or a belt, or pick it and press Delete; Escape puts a tool away |
| Choose a machine | click it |
| Change its rules | at the right: move a rule up or down, take it away, add one, give it a condition |
| Run the shift | 1x, 4x, 16x at the top; Space starts and pauses |
| Run it again | R, or any speed once the shift is over |
| Other orders | the Small orders / Large orders button at the top |
| Go back | Undo, the starting works or rules, or the works of the best shift |

## Building

- Mines stand on their fields. Everything else stands on any free floor.
- A belt finds the shortest way by itself, around machines and other belts. It may cross another belt
  straight on, and it turns where you click when you want it elsewhere.
- A machine can have several belts in and out. A splitter sends goods where its rules say, and a new
  belt out of it brings its own rule.
- The works may change while a shift runs. Machines keep what they hold, a new machine is paid for at
  once, and taking one away pays nothing back until the next shift. Putting it back is free.
- **Small orders** suit the works you start with. **Large orders** ask for more than one smelter
  makes, so building pays there. Each set keeps its own best shift.

## The rules

- A machine does one thing at a time. When it is free, it starts the **first rule that can run**.
- What a rule takes and makes is fixed. You choose which rules a machine has, their order, and one
  condition for each, such as "when seconds left below 15".
- A condition reads what the machine holds, or the order board that every machine can see: the
  plates and gears the order still needs (below zero when more lie in the yard) and its seconds left.
- Rules may change while the shift runs. The machine keeps what it holds and finishes what it is making.
- Each card says why its rule stands still, and a machine that stands still says so on the map.

## The report

The report opens when a shift ends, and any time with the button at the top right. It is there to
answer "what held me up?":

- This shift beside the last and the best: coins, orders, coal, the cost of the works, plates, gears,
  and the coal ten plates took.
- A strip for each of the three busiest machines, second by second: which rule ran, what the machine waited
  for, when its way out was full and when no condition held. A machine that is always busy is
  the one that holds the line up.

A rule's card also says how often it ran and how much of the shift that took, an order that was
sent says how early, and a missed one what it lacked.

## Finding a good program

The starting rules lose money. On small orders three quite different programs earn between 255 and
275 coins with the starting works: a steady one, one that rushes when an order is large and sends all
seven, and one that burns very little coal and lets two orders go. On large orders a second smelter
and ore mine cost 45 coins more a shift and bring in about 200 more than they cost.
`tests/rulewright.ys` and `tests/build.ys` have them.

## The big works

B, or the button on the Build page, opens a stress test: a factory that builds itself, block by
block, to see how big a one the engine holds. After about half a minute it stands at 3,165 machines
and 3,600 belts, and the belts fill up to about 37,000 goods. There is nothing to win, and your own
works waits until B brings you back.

| | |
|---|---|
| Look around | drag; the wheel zooms where the mouse is |
| Follow the building again | F |
| Pause | Space |
| Build faster | Enter |
| Save a performance record | P |

The record is a small file with the frame and update times of the last ten seconds, and nothing about
the computer. It is saved where you say and sent nowhere.

To measure without a window (`gay mcp rulewright` and `gay test rulewright --web` reach it by the same
keys):

```bash
gay script tools/make_input.ys out/big.jsonl 5 "1 b" 5 "1 enter" 3000
gay shot rulewright --input out/big.jsonl --ticks 3000 --out out/big.png --profile
```

## How it is made

- **The program is plain data**, a list of `{do: rush, when: [need-plate, '>', 2]}` for each machine.
  It is what a save keeps and all a player makes. `src/10-works.ys` turns it into rules for the
  `factory` plugin.
- **The layout is plain data** too: machines with a tile, belts with their list of tiles
  (`src/05-layout.ys`). `rebuild` in `src/10-works.ys` compares two layouts and changes the running
  factory to match. `src/25-build.ys` has the mouse.
- **What there is to build is `data/works.yaml`**: kinds of machine with their size, cost and what
  they may do and read, the starting layout, recipes, and the orders.
- **The belts and machines are a plugin**, [`plugins/factory/`](plugins/factory/README.md), that any game
  can copy. A belt costs nothing while nothing gets on or off, and machines sleep until something can
  happen to them. Besides belts and rules it has numbers every machine can read
  (`factory-signal`), `pass` rules with conditions and with `free`, `keep`, `factory-withdraw`, and
  taking machines and belts away while it runs.
- **A shift is the same every time**: nothing in it is random, so two programs compare fairly.
- **The big works** (`data/big.yaml`, `src/50-big.ys`, `src/55-big-view.ys`) uses the same recipes. Only
  blocks in view are drawn. A block's belts and machines are lists of rectangles made once, and its goods
  are one `riders` command: each says when it set off and how far it may go, and the engine moves them.
- **The rule panel** (`src/30-panel.ys`) is the engine's ui widgets with pictures drawn between them.

`tools/rulewright_art.py` draws the item sheet. The font is Outfit (SIL Open Font License,
`assets/outfit-OFL.txt`).

## Running it

It needs an engine with the `riders` draw command (main since 2026-12-23).

```bash
gay run rulewright
gay test rulewright
```

[FRICTION.md](FRICTION.md) has what the engine made easy and hard.
