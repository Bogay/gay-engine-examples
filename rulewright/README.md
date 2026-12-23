# Rulewright

One production line whose machines follow rules you put in order, made with GAY Engine as a small
prototype. It asks one question: is it fun to change what a factory's machines do, when each
machine is a box with up to three rules and nothing to build inside?

Ore and coal become plates, plates become gears, and a shift asks for seven orders in about two
minutes. An order pays when it leaves in time, and every coal burnt costs five coins.

| | |
|---|---|
| Choose a machine | click the smelter, the splitter or the press |
| Change its rules | at the right: move a rule up or down, take it away, add one, give it a condition |
| Run the shift | 1x, 4x, 16x at the top; Space starts and pauses |
| Run it again | R, or any speed once the shift is over |
| Go back | Undo, the starting rules, or the rules of the best shift |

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

- This shift beside the last and the best: coins, orders, coal, plates, gears, and the coal ten
  plates took.
- A strip for the smelter and the press, second by second: which rule ran, what the machine waited
  for, when its way out was full and when no condition held. A machine that is always busy is
  the one that holds the line up.
- How many plates the splitter sent each way.

A rule's card also says how often it ran and how much of the shift that took, an order that was
sent says how early, and a missed one what it lacked.

## Finding a good program

The starting rules lose money. Three quite different programs earn between 335 and 345 coins: a
steady one that misses one order, one that rushes when an order is large and sends all seven, and one
that burns very little coal and lets two orders go. `tests/rulewright.ys` has all three.

## How it is made

- **The program is plain data**, a list of `{do: rush, when: [need-plate, '>', 2]}` for each machine.
  It is what a save keeps and all a player makes. `src/10-works.ys` turns it into rules for the
  `factory` package.
- **The works is `data/works.yaml`**: machines, belts, recipes, what each machine may do and read,
  and the orders.
- **The belts and machines are Millrace's package**, [`plugins/factory/`](plugins/factory/README.md),
  with four additions: numbers every machine can read (`factory-signal`), `pass` rules with conditions
  and with `free`, `keep`, and `factory-withdraw`. Millrace still has the version without them.
- **A shift is the same every time**: nothing in it is random, so two programs compare fairly.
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
