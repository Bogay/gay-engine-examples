# Git viewer: friction log

What building a git viewer showed about GAY Engine used for a tool. The engine was main at
ed7020be (after 0.8.0), unchanged, on a Linux x86_64 cloud container without a GPU.

## Numbers

| What | Measured |
|---|---|
| Laying out 3,600 commits, packing 2,600 files | under 0.3 s each, in YS |
| One update during the replay of that repository | 8 ms |

## What worked well

- **A source plugin is a short Python program.** Git, its paging and its caching are one file, and
  the viewer's tests hand it answers as plain maps.
- **A recording keeps the answers.** A window recorded once can be drawn again as a picture or a
  film at any size, without the repository.

## Friction

1. **`gay shot` never runs a source, so a tool has nothing to show there.** A picture of real data
   takes a window under Xvfb with `--record` first. The viewer ships a sample for this and for the
   browser.
2. **There are two ways to learn that a source can't run.** `gay shot` and `gay test` answer with
   `"off" true`, but the browser answers with an error in words, so `off?` in `src/10-load.ys`
   looks for words in the message.
3. **An answer stops at 256 KB.** A log of a few thousand commits needs paging on both sides: a
   byte count in `git.py` and a chain of questions in `src/10-load.ys`.
