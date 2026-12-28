# Rulewright

A small works that you lay out yourself, whose machines follow rules you put in order. Made with GAY
Engine as a prototype: a machine is a box with up to three rules and nothing to build inside, so the
time goes into the whole works.

Ore and coal become plates, plates become gears, and a shift asks for seven orders in about two
minutes. An order pays when it leaves in time. Every coal burnt costs five coins, and every machine
and belt costs coins each shift.

| | |
|---|---|
| Place a machine | on the Build page click one, or press its number, then click where it stands |
| Lay a belt | click Belt on the Build page, then the machine it leaves and the one it leads to; clicks between are corners |
| Move a machine | drag it, and its belts find a new way |
| Take away | right click a machine or a belt, or pick it and press Delete; Escape puts a tool away |
| Choose a machine | click it |
| Change its rules | at the right: move a rule up or down, take it away, add one, give it a condition |
| Run the shift | 1x, 4x, 16x at the top; Space starts and pauses |
| Run it again | R, or any speed once the shift is over |
| Levels and other orders | the button at the top that names the one you are at |
| Go back | Undo, the starting works or rules, or the works of the best shift |

## Building

- Mines stand on their fields. Everything else stands on any free floor.
- A belt finds the shortest way by itself, around machines and other belts. It may cross another belt
  straight on, and it turns where you click when you want it elsewhere.
- A machine can have several belts in and out. A new splitter splits evenly: it sends
  goods down each belt out in turn, and past a belt that is full. The numbers on its rule change the
  split: 2 and 3 send two of every five one way. A 0 sends nothing that way.
- The works may change while a shift runs. Machines keep what they hold, a new machine is paid for at
  once, and taking one away pays nothing back until the next shift. Putting it back is free.
- **Small orders** suit the works you start with. **Large orders** ask for more than one smelter
  makes, so building pays there. Each set keeps its own best shift.
- **Mixed orders** also ask for screws.

## Levels

A new game starts at the first of five levels. Each has a goal in one line above the map, adds one
thing, and opens the next when a shift meets its goal. They can be played again at any time, and each
keeps a works of its own.

| | Level | What is new | Goal |
|---|---|---|---|
| 1 | Plates | belts, and a smelter's rules | all 4 orders |
| 2 | Gears | sharing plates between the yard and a press | all 5 orders |
| 3 | Large orders | conditions, and a second smelter | 450 coins |
| 4 | Two dies | screws, and the time it takes to change dies | 250 coins |
| 5 | Control room | machines that can't see the orders, and a room that can and tells them what to do | 250 coins |

The sets of orders without a goal are open from the start, with everything there is to build.
Levels are `data/levels.yaml`, and `tests/levels.ys` plays each one both ways: done without thinking
it fails, and with what it teaches it passes.

## The open land

**Open land**, last on the Levels page, is one large map and a works that never stops. There is no
shift and no goal: orders come one after the other and keep growing.

- **Money.** What you build costs coins once, and pays them all back when you take it away. Each one
  more of a kind costs 5% of the first more than the one before, so a works that gets more out of
  its machines grows faster than one that only has more of them.
- **Orders.** An order pays in full for a while and half after that. It is never lost. From the
  eleventh on the last four come round again, each time 60% larger.
- **Ore and coal** lie in 63 fields, larger the farther they are from the yard. A mine digs for ever,
  but a field has room for only so many, and a far one needs a long belt.
- **The yard** keeps 40 of each good for later orders and throws the rest away, which the report
  counts. Plates that nobody ordered are ore wasted.
- **Copying.** C, or "Copy an area" on the Build page, lets you drag a rectangle around machines. A
  copy with their belts and rules follows the mouse, and each click puts one up. A mine that finds no
  field there is left out. Delete takes the marked ones away instead.
- **Looking.** A bar on each machine is green while it works, yellow while it waits and purple when
  its way out is full. A belt turns red when its goods are of no use where it leads. The report adds
  up what the machines of each kind did in the last minute or two.

| | |
|---|---|
| Look around | drag free floor, or W A S D; the wheel zooms where the mouse is |
| Back to the yard | H |
| Run | 1x, 2x, 4x at the top, Space to pause |

The land has room for 1,000 machines. The works, its rules, the coins and the order are saved; goods on
the belts are not, so after a restart the belts are empty. The works stands still while you are at a level.

## Sharing

**Share**, at the top, saves your works as a `.gay` file that you can send to anyone, with a title, the name
you want to be known by and what others may do with it. You choose that last one yourself the first time.

- **Open a file** on the same page shows somebody else's works first: a picture, who it says it is by, what
  they allow and what it was made from. Nothing changes until you press **Put it up**, and Undo brings
  yours back.
- A works that you put up and didn't change goes on as the file it came in, with their title and name.
  Once you change it, your file says that it was made from theirs.
- What can't stand is left out, and a works on the open land costs what it always costs.

When the game is started with a server for links, the page also has **Get a link**. Your works goes to that
server, and whoever has the link can open it, by pasting it with Ctrl+V or from the button on its page.
There is no account to make. The page keeps the links you made, where you copy one again or delete it.

## The rules

- A machine does one thing at a time. When it is free, it starts the **first rule that can run**.
- What a rule takes and makes is fixed. You choose which rules a machine has, their order, and one
  condition for each, such as "when seconds left below 15".
- A condition reads what the machine holds, or the order board that every machine can see: the
  plates and gears the order still needs (below zero when more lie in the yard) and its seconds left.
- Rules may change while the shift runs. The machine keeps what it holds and finishes what it is making.
- Each card says why its rule stands still, and a machine that stands still says so on the map.

## Changing dies

A press makes gears or screws, and each needs its own die. Going from one to the other takes six
seconds, when the press makes nothing.

- A rule for each without a condition changes dies whenever the plates happen to suit, which wastes
  most of the shift. "When gears the order needs above 0" makes a whole batch before the next change.
- A second press costs 20 coins and its belts, and never changes. Both ways can do well.
- The map, the rule's card and the report's strip show when a press is changing dies.

## The control room

A machine's own rules see only what it holds and the order board. The control room (10 coins a shift)
sees the whole works. It holds up to four commands, such as "when the goods on the way into the press
are above 4, tell the splitter to send to the yard".

- While a command's condition holds, that machine **tries what it was told before its own rules**. When
  it can't, its own rules go on as ever.
- **Rest** stops a machine from starting anything new, its own rules and the commands further down.
- It reads what a machine holds, the goods on the belts into it, and the order board. It moves and
  makes nothing, and a works runs without one.
- A line on the map and a purple corner show which machines are being told something.

## The report

The report opens when a shift ends, and any time with the button at the top right. It is there to
answer "what held me up?":

- This shift beside the last and the best: coins, orders, coal, the cost of the works, plates, gears,
  and the coal ten plates took.
- A strip for each of the three busiest machines, second by second: which rule ran, what the machine waited
  for, when its way out was full and when no condition held. A machine that is always busy is
  the one that holds the line up.
- "Give me a hint" says which mistake cost the most coins, with the orders it cost, and something to
  try. It stays away until you ask, since finding out is the game.
- "Copy report" puts it all on the clipboard as text: the orders, each machine's time, and the works
  with its rules and belts, so that someone else can see what you built.
- **Ctrl+V** (Cmd+V on a Mac) with such a text on the clipboard puts that works up in place of yours,
  at the orders it was made for. Undo brings yours back. A works for a level that is still closed is
  turned away, and what can't stand is left out.

A rule's card also says how often it ran and how much of the shift that took, an order that was
sent says how early, and a missed one what it lacked.

## Finding a good program

The starting rules earn about 120 coins on small orders, so there is room to do better. On small
orders three quite different programs earn between 255 and 275 coins with the starting works: a steady
one, one that rushes when an order is large and sends all seven, and one that burns very little coal
and lets two orders go. On large orders a second smelter and ore mine cost 45 coins more a shift and
bring in about 200 more than they cost. There a control room can add over 40 more after its rent; in
the starting works it hardly pays for itself. `tests/rulewright.ys`, `tests/build.ys`,
`tests/control.ys` and `tests/dies.ys` have them.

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
  they may do and read, the starting layout, recipes, and the orders. `data/levels.yaml` narrows it
  for each level.
- **The belts and machines are a plugin**, [`plugins/factory/`](plugins/factory/README.md), that any game
  can copy. A belt costs nothing while nothing gets on or off, and machines sleep until something can
  happen to them. Besides belts and rules it has numbers every machine can read
  (`factory-signal`), `pass` rules with conditions and with `free`, `keep`, `factory-withdraw`, and
  taking machines and belts away while it runs.
- **A shift is the same every time**: nothing in it is random, so two programs compare fairly.
- **The big works** (`data/big.yaml`, `src/50-big.ys`, `src/55-big-view.ys`) uses the same recipes. Only
  blocks in view are drawn. A block's belts and machines are lists of rectangles made once, and its goods
  are one `riders` command: each says when it set off and how far it may go, and the engine moves them.
- **The open land** (`data/open.yaml`, `src/60-open.ys`, `src/62-stamp.ys`, `src/65-open-view.ys`) is a
  set of orders like the others with a floor, fields and prices of its own. Its fields are worked out from
  their square's place, the same ones each time. Each machine is looked at once a second instead of
  every fifth tick, and only what the camera sees is drawn. `tests/open.ys` plays it.
- **A command is a rule** (`src/15-control.ys`). Each has a signal of the `factory` plugin that is 1 while
  its condition holds. The command goes in front of the machine's own rules and looks at that signal,
  and a rest is one more condition on what comes after it. So a command takes effect one tick later, the
  order machines work in makes no difference, and the plugin needed no change.
- **A shared works is a creation** (`src/70-share.ys`), the engine's `creation` plugin: the same data as the
  copied line, in a `.gay` file with a description. What comes in goes through the checks of a pasted works.
- **Links** (`src/72-link.ys`) are the engine's `creation-links` plugin: the same file, sent to a server. The
  key that deletes a link is made and kept by the engine, and the game never sees it.
- **The rule panel** (`src/30-panel.ys`) is the engine's ui widgets with pictures drawn between them.

`tools/rulewright_art.py` draws the item sheet. The font is Outfit (SIL Open Font License,
`assets/outfit-OFL.txt`).

## Running it

It needs an engine with the `creation-links` plugin (main since December 2026).

```bash
gay run rulewright
gay test rulewright

# with links: in the engine's repository, the server on this computer
ADMIN_KEY=choose-a-long-one gay-server run examples/server/creation-links
gay run rulewright --server creation-links=http://127.0.0.1:7882
```

[FRICTION.md](FRICTION.md) has what the engine made easy and hard.
