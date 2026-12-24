# Wordhenge 3D: friction log

What turning one room of a 2D puzzle into 3D showed about GAY Engine 0.6.0 (def6e09). Linux
x86_64 cloud container, 4 cores, no GPU (lavapipe).

| What | Number |
|---|---|
| A tick (update and view), at rest | 0.8 ms in the middle, 1.7 ms at the 95th percentile |
| The same before a stele | 0.9 ms and 1.0 ms |
| The same while a line plays | 1.0 ms and 1.7 ms |
| A frame, drawn in software at 1920x1280 and brought down | about 320 ms |
| A tick at rest in the three heaviest rooms, before the steles were kept | Narrows 3.3 ms, Weir 3.0 ms, Sluice 2.6 ms |
| The same since (`made-for`, `src/60-stone.ys`) | 1.1 ms, 0.9 ms, 1.0 ms |
| The tests, with seven files | 19 s |

## What worked well

- **The 2D rules needed no change** for Clash. The lift of the second room took 20 lines in them: heights, and a step
  that asks for two cells and not one.
- **`parts` by material** lets one stele have lit stone, a band in its status colour and a glowing mark.
- **`image-repeat` with `world-pos`** gave grain to every model without a uv, so models stay small.
- **`cam3-project`** puts the light round you over the 3D view.
- **A camera that is only a value** (`cam3-orbit`) made shots easy: a shot is four numbers and a
  point, and going from one to another is mixing them.
- **`shot --at`** with a list of ticks gave the strips of frames the camera was judged from.
- **`into` with a 3D group** made an outline of the player that shows through stone.
- **`gay test --web`** played a recording in WebGL2 and found the same state as on the desktop.

## Friction

None of these has an issue yet.

1. **No way to draw a mesh only where something hides it** (medium). A player behind a tall stone
   needs an outline or a silhouette. It took a picture of the player alone and a shader with nine
   reads. `depth(uv)` in a mesh shader does not help: it sees only meshes drawn without a shader, and
   every stone here has one. A depth option on a draw (`depth: behind`, or `depth: off`) would do it in one command.
2. **`meshes` takes no `parts`** (low). The tablets each need two materials drawn differently, so
   twelve tablets are twelve commands of two draws.
3. **A comment between the lines of a call is reported on another line** (low). In a `hash-map(`
   over several lines, a `#` line ends the call for the YAML reader; the message names the line
   after it and says "did not find expected key". It was met again with the plate.
4. **A mesh file with nothing in it draws nothing and says nothing** (low). Blender wrote a glTF
   file of 172 bytes for a mesh with a doubled face. A warning at loading would have shown it.
5. **No anti-aliasing for 3D** (medium). There is no multisampling and no key for it. A canvas two or three
   times as large and a shader that brings it down gives smooth edges, for four or nine times the pixels. An
   `into` image can't do it: its `size` stops at 1.
6. **2D shapes have hard edges, and boxes no round corners** (low). `polylines` are not smoothed, and a
   `radius` on a `rect` is ignored without a warning. Two distance
   shaders do both.
7. **No camera path in the prelude** (medium). `cam3-follow` eases after a moving goal, but nothing goes
   from one shot to another in a set time, slow at both ends, holds, and goes on. The film here is some
   60 lines (`src/45-film.ys`); a list of shots with times would suit any game with a cut scene.
8. **Nothing says that something stands before what the camera shows** (medium). That a stele hid another,
   and that the player hid the one being read, was found by looking at pictures; both were put right by hand
   (`STELE-OFF`, `aside`). A test for a clear line between two points of the scene would find it.
9. **`gay test --web` needs port 9515 free** (low). With another chromedriver there it stops, and it
   has no option for another port.
10. **A game cannot see how long a frame took, or the window's size** (medium). The game drew the room
    at three times the canvas whatever the window, and a weak GPU fell to 8 frames a second. A game
    could lower its own detail if the input gave the last frame's time and the window's pixels; as it
    is, the player picks with K.
11. **A list on a code line reads as data only with `::`** (low). `(ok): ["you"]` in a `cond` is an error
    ("Sequences not allowed in code mode"), while the same list inside a call is fine. Named constants got round it.
12. **`take-nth` is missing** (low). The Clojure function is not in the prelude, and `gay lint` did not say so
    of a test file that calls it; the test stopped with "unknown symbol". `keep-indexed` with `mod` does it.
13. **A test that runs too long names only the innermost calls** (low). A search that tried the same places over and over
    stopped after 60 s, and the message showed the walking and not how often each function had run. A count of calls, or
    a profile of a test file, would have pointed at the search.
14. **A comment inside a `hash-map(` over several lines** (low, as 3) was met a third time, laying out a room; the message
    again named the line after it.
15. **A test file can replace a function of the game** (medium). They share a namespace, so `ride =:` in one test file took the place
    of a new `ride` of the game, and the error came from the game's own line ("vector index out of range"). `gay lint` said nothing. A warning for a
    test that defines a name the game has would have saved the search.
16. **Nothing turns round a point but by hand** (low). A figure on a span that swings needs its place, its bearing and the camera's
    point turned by one angle. A `group` turns what is drawn in it, but the figure is drawn elsewhere, so the turning is worked out twice.
