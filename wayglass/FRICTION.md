# Wayglass: friction log

What building Wayglass showed about GAY Engine, used the way an outside developer would
(gay-engine and gay-server 0.2.0 built from Bogay/ysengine main at f89daee; nothing changed in
the engine). Wayglass is the first example here that is an application, not a game: a map
viewer whose tiles stream over HTTP from a tile server written in YS. Same machine as the
other examples: Linux x86_64 cloud container, 4 cores, no GPU (lavapipe).

## The first question: can it draw OpenStreetMap-style map images?

**No.** A slippy map is usually 256 px PNG tiles from a tile server. The `http` effect answers
with JSON or text (at most 1 MB), and nothing turns bytes into an image that `sprite:` or a
`tilemap` sheet can name; images come only from `assets/` (Bogay/ysengine#470, which builds on
#248 and #409). So Wayglass draws the map itself from vector tiles:

| Route | How | Cost |
|---|---|---|
| Raster tiles (OSM or any XYZ server) | not possible | (#470) |
| Vector tiles in JSON, drawn with `poly` and `polyline` | `tools/wayglass_tiles.py` cuts Natural Earth into 11,289 tiles (zoom 0 to 7, 14.7 MB of JSON, 18 MB of SQLite); the atlas serves them; the app draws land, lakes, rivers, borders and coast per tile in a scaled `group` | every point is a small vector, about 4 KB on ysc (#429), so memory is the limit; the CPU tessellates every polygon every frame |

Vector tiles turned out well (sharp at any zoom, themable, labels are real text, no tile
usage policy to respect), but a raster map with real street detail is out of reach until #470.

## Update, 2026-12-07: map images, and tiles drawn once

On Bogay/ysengine main at 8cdb7e4 (after 0.3.0), Wayglass uses two new things:

- **Images over HTTP** (#470, PR #653): friction 1 is fixed. `http-image` answers with a
  picture that sprites draw by name, and `image-drop` forgets it. The new Relief layer (`6`)
  draws 256 px JPEG tiles of Natural Earth's shaded relief from the atlas under the vector
  lines, with the same nearest-ancestor stand-in as the vector tiles. Replays and `shot` show
  a grey checkerboard in their place, as documented. Two gaps showed: the atlas serves the
  pictures from its `static:` folder, which skips the app's `cors` middleware, so a browser
  page on another origin is refused every tile (Bogay/ysengine#684; the README shows serving
  the export from the atlas instead); and the User-Agent still can't name the app, so
  OpenStreetMap's own tiles stay out.
- **Canvases** (#409, PR #652): each loaded tile is drawn once into a canvas and the map is
  sprites of them. Dragging the world map (the 207-tick pan in `bench`), the GPU took 7.1 ms a
  frame against 24.0 ms drawing every polygon (lavapipe, `gay-engine bench --gpu`); the YS
  side is unchanged at 3.4 ms a tick, since the view still builds each canvas's commands to
  hash them. The catch is the size: a canvas is drawn at one size, so lines get thicker or
  thinner as the zoom moves between powers of two (Wayglass draws them for three quarters of
  the canvas's size), and a canvas used as a stand-in for a deeper zoom has to be drawn large
  (up to 2048 px) to stay sharp.

Checked in a window (Xvfb) with the atlas running, and in headless Chromium (WebGL2) with the
export served from the atlas: the relief comes in, lines line up with it, no console errors.

## Numbers

| What | Measured |
|---|---|
| Size | 1,050 lines of YS in 6 files, 76 lines for the atlas, 280 lines of Python for the tile cutter; 360 KB of bundled tiles and places (1,188 of them); Alegreya Sans (OFL) |
| Load to first frame, headless | 0.84 s |
| Update, headless (`shot`) | 6.6 ms at rest, 8.9 ms a tick while dragging the world map (64 ticks, `--profile`: 8.1 ms of YS, of which drawing the coast 1.3, lines 1.0, polygons 0.9, label placement about 2) |
| Memory in a window | about 490 MB at the start (the bundled tiles: 28,700 points); 460-520 MB after five searches across the world with the 96-tile cache. The first version, before the workarounds below, reached 1.1 GB after two searches |
| Idle in a window (Xvfb, lavapipe) | 124-185% CPU while nothing happens, from redrawing every frame (#471); `games/delve`, also turn-based, idles at 256%. Since #571 (engine c6fb48e): 0.3% (10 s, no atlas running) |
| Tile server (`gay-server run`, SQLite) | a tile in 0.5-0.9 ms; 400 tile requests, 8 at a time, in 0.14 s; a search in 1.4 ms |
| Tile cutting | 75 s for zoom 0-7 (shapely) |
| Web export (`bundle --web`, from an engine checkout) | 15 MB. Headless Chromium: WebGL2 ready in 0.96 s, WebGPU in 0.93 s, 13.4 ms per update; the page streams tiles from the atlas on 127.0.0.1:8790 (CORS) and searches it, the same as the desktop |
| Tests | 38 checks in `tests/wayglass.ys` in 0.6 s; 7 atlas tests (`gay-server test wayglass-atlas --db`) |

## What worked well

- **The `http` effect fits streaming.** Up to 8 requests out, answers in a later input keyed
  by id (`t/5/27/12`), errors as status 0, a turn-based game woken by answers. A 404 is a
  clean "open sea". The answers are recorded, so `shot --input` of a `run --record` replays a
  whole session of streaming and searching offline, tiles included, which made a rendering
  question reproducible headless.
- **gay-server was quick to stand up.** Three routes, `sql` asks over SQLite, the `cors`
  middleware, a cache header, and a test file of requests and replies. The app's own tests
  feed it answers with `test-step(s {"http" ...})`.
- **`group` with `scale` and `clip`** made overzoom and "draw the parent while the child
  loads" a few lines each, and tiles scale in screen space without seams (a 2-unit overlap
  hides the fill edges).
- **Turn-based apps work.** `tick-rate: 0` with `wake: [mouse-move]` updates only on events;
  the `tick-rate` effect gives smooth 60 Hz flights and goes back to 0 when they land. Tests
  have to pass `dt` themselves for flights (turn-based inputs default to 0), which the docs say.
- **TTF text with `outline`** gave readable map labels over land and sea in both themes;
  `text-width` with the font made greedy label placement simple.
- **The browser build needed nothing special**: the same `fetch`-based `http`, same fonts,
  same pixels on WebGL2 and WebGPU.
- **Shadowing warnings** (`emit`, `lines`, `ease` replace prelude or clojure.core names) caught
  three name clashes at load.

## Friction

Severity as in Sprout's log.

1. **No images from HTTP** (high for this app) ([#470](https://github.com/Bogay/ysengine/issues/470)).
   See the first section. It decided the whole design. The desktop client's User-Agent is
   `gay-engine/<version>`, and a game can't add its own product token, which tile servers'
   usage policies ask for (noted in the issue).
2. **Every `[x y]` point costs about 4 KB** (high) ([#429](https://github.com/Bogay/ysengine/issues/429),
   [#472](https://github.com/Bogay/ysengine/issues/472)). `poly` and `polyline` take only
   lists of pairs, unlike `rects` and `circles`, so a shape's points have to be vectors. The
   workarounds: the coastline is stored as stretches of the land rings (`[ring from to]`)
   instead of a second copy of the points (53,000 points became 28,700 in the bundled tiles),
   the simplification is a little coarser, the cache holds 96 tiles instead of 400, and while
   the camera flies Wayglass asks only for the tiles where it lands. A flat-list `poly`
   (#472) would make each shape one vector.
3. **Turn-based games still redraw every frame** (medium for apps)
   ([#471](https://github.com/Bogay/ysengine/issues/471)). An idle map viewer used 1.2 to 1.9
   cores under lavapipe. An app that sits open all day wants no frames while nothing changes.
   **Fixed** (#571): an idle turn-based window draws nothing; Wayglass idles at 0.3% of a core.
4. **ysc's `clojure.math` is missing `sinh`, `asin`, `hypot` and others** (low)
   ([#473](https://github.com/Bogay/ysengine/issues/473)). Web Mercator's inverse needs
   `sinh` and haversine needs `asin`; both were written out with `exp` and `atan2`. Plain
   `lower-case` isn't there either; `clojure::string/lower-case` is.
5. **The atlas's address is fixed in code** (low, not filed). `config()` `http` lists the
   hosts the game may reach, and `config` can't read `data/`, so pointing Wayglass at a
   deployed atlas means editing `main.ys` (both the host list and `ATLAS`). Fine for a game
   talking to its own backend; an app a user points at their own server would want the list
   to come from a settings file.
6. **The web export asks for `game/scenes.json` when the game has no scene files** (low, not
   filed): a 404 in the console on every load; nothing breaks.
7. **A coastline drawn from `subvec` of a ring disappeared** (low, not filed, no small
   repro). Drawing `polyline: subvec(ring a b)` in `view` drew nothing for the zoom-2 tiles
   (zoom-1 tiles were fine); `vec(subvec(...))` drew. A small game drawing `subvec`s of JSON
   data and of vectors made in YS drew them every time, so the cause is still unknown. The
   app now makes each stretch once when a tile arrives.
8. **YAMLScript traps met again** (low, known: #383, #415, #423, #469). A last line that is a
   bare call needs `=>:`; `cond` keys with `||` or `&&` need parentheses; `(cam.cx - (if(...)))`
   calls a float; a code-mode value can't start with `[` (use `=::`); `": "` inside a string in
   a test file breaks the YAML; `str(get-in(a [...]) "2")` instead of
   `get-in(a [...] "2")` made the atlas's zoom 72; `assoc s "server":` followed by a block
   `assoc srv ...` silently returned the wrong thing. Each cost a test run to find; the
   checks in `tests/wayglass.ys` caught all of them.

## Scored against the readiness audit (v2)

| Audit item | Seen in Wayglass |
|---|---|
| Non-game apps | workable: turn-based updates, text input, TTF text, HTTP, a YS backend, saves (pins), clipboard (`C`). Missing for apps: images from the network (#470); idle without redrawing came with #571 |
| Networking | the `http` effect and gay-server together are a complete client and server in one language, with recorded answers for tests and replays |
| Speed on ysc | fine per update (under 10 ms); memory is the limit, from small vectors (#429, #472) |
| Web export | identical on WebGL2 and WebGPU, and it streams from the same server |
| Tests | 38 app checks (projection, distances, tile choice, answers, cache, search, flights, measuring, pins, input) and 7 server checks |
