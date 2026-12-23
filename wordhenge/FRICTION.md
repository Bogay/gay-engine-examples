# Wordhenge: friction log

What making a small language and five rooms showed about GAY Engine, on its main at
7b7d82e. Linux x86_64 cloud container, 4 cores, no GPU.

| What | Number |
|---|---|
| An update | about 1.3 ms |
| All three test files, with the solver over five rooms twice | about 2 s |
| The same with nineteen rooms | about 7 s |
| The same with twenty-one rooms | about 11 s |
| The same with twenty-five rooms, four of them with a rite | about 13 s |

## What worked well

- **A language as plain values.** Sentences are vectors of strings, a room's state is a map, and
  `settle` is a function of the two. The game, the tests and the solver all call it.
- **The solver is 40 lines** and needed nothing from the engine: sets, `group-by`, `sort` on
  vectors and recursion were enough. `gay test` runs it in about two seconds.
- **`polylines` in a `group` with `scale`** drew six glyphs from a few numbers each, sharp at any size.
- **Rooms in `data/*.yaml`** with `~` for an empty slot read well and came in as expected.
- **`gay lint`** caught two small things, and the errors named the line each time.

## Friction

None of these has an issue yet.

1. **A game function can silently take a test helper's name** (medium). The room code had a function
   `near`, and `tests/` has the assertion `near`. The game's won, and nothing said so until a
   call failed with "wrong number of args (2) passed to near". A test file that defined `status`
   over the game's `status` ended in a stack overflow 1,000 frames deep. `gay lint` warns when a
   game replaces a clojure.core name (it did for `words`), and could warn the same way for the test
   helpers and for a test file that redefines a name of the game.
2. **Mixing the two call forms in one block fails far from the cause** (low). Rulewright's log has
   this too: under `concat:`, a line `vector(...)` followed by `when x: ...` is a YAML error on
   the second line, "mapping values are not allowed in this context". The hint speaks of a `: `
   in a string, which is not what happened.
3. **A doubled bracket is a call** (low). `((A - 10))` gave "can't call a int (420)" at the top of
   the block, six lines above the bracket. Naming the column of the call would have found it at once.
4. **One syntax error hides the rest of a lint** (low). `{}` works as an argument (`reduce(f {} xs)`)
   but not as the value of a `cond:` branch, where it is "Flow mappings not allowed in code mode"
   (`hash-map()` does it). The message and its line are right, but `gay lint` then listed every
   function of that file as an unknown name wherever it is called: 20 errors for one mistake. It
   could leave out the names a file that does not parse would have given.
