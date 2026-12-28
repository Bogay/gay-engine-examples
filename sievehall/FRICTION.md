# What this prototype missed in the engine

1. A call can't spread its arguments over several lines when one of them is a quoted string or
   a block `fn`: every `hash-map(...)` of a draw command is one long line, and each block `fn`
   became a `defn` of its own.
2. There is no text in the 3D scene. The digits on the blocks are seven strokes each, drawn as
   flat cubes in one `meshes` batch: 585 strokes cost 2.6 ms a frame until they were kept in the
   state and made again only when the player changes cell.
3. `meshes` takes `unlit` for the whole batch, so a glowing kind of number needs a batch of its own.
4. `str/join` is not there (`apply(str interpose(" " xs))` instead).
5. A test can't run an input recording and look at the state after it. To plan the clip's route
   a throwaway test stepped the same keys by hand.
