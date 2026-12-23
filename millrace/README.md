# Millrace

A factory that builds itself, made with GAY Engine to find out how big a factory the engine holds.
Mines, furnaces, presses and benches go up block by block, belts join them, and packed kits run
down each row to a depot. After about half a minute it stands at 3,165 machines and 3,375 belts,
and the belts fill up to some 40,000 items. There is nothing to win.

| | |
|---|---|
| Look around | drag; the wheel zooms where the mouse is |
| Follow the building again | F |
| Pause | Space |
| Build faster | Enter |
| Save a performance record | P |

## How it is made

- **The belts and machines are a package**, [`plugins/factory/`](plugins/factory/README.md), that any
  game can copy. A belt costs nothing while nothing gets on or off, and machines sleep
  until something can happen to them.
- **What machines do is data.** `data/factory.yaml` has each kind's rules (`take`, `make`, `pass`,
  `eat`, with conditions) and the block the factory is a copy of. The bench has two rules: it makes
  wire while it has less than six, and a board when it has enough of everything.
- **Building** (`src/10-build.ys`): 225 blocks in a square that grows a column and a row at a time,
  a piece every other update at first and more as the factory grows. A block's kits go to the
  junction of the block to its left.
- **Drawing** (`src/20-view.ys`): only blocks in view. A block's belts and machines are lists of
  rectangles made once when they are put down, without their edges when a tile is under five
  pixels. A block's items are one `riders` command: each says when it set off and how far it may
  go, and the engine places them along the belts. A belt's part of it is made again only when
  something gets on or off.
- **The performance record** (P) is a small file with the frame and update times of the last ten
  seconds, and nothing about the computer. It is saved where the player says and sent nowhere.

`tools/millrace_art.py` draws the item sheet. The font is Outfit (SIL Open Font License,
`assets/outfit-OFL.txt`).

## Running it

```bash
gay run millrace
gay test millrace
gay script tools/make_input.ys out/mill.jsonl 5 "1 enter" 3000
gay shot millrace --input out/mill.jsonl --ticks 3000 --out out/mill.png --profile
```

[FRICTION.md](FRICTION.md) has the numbers and what the engine made hard.
