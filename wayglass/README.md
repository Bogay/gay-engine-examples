# Wayglass

A map viewer, made with GAY Engine to see how it does with an application rather than a game.
Pan and zoom a world map drawn from vector tiles, search for a place and fly to it, measure
great-circle distances and drop pins. The map's tiles stream over HTTP from **Wayglass Atlas**,
a small tile server written in YS for `gay-server` (`../wayglass-atlas`), and the first three
zoom levels come with the app, so it works offline too.

| | |
|---|---|
| Pan | drag, arrows |
| Zoom | wheel (at the cursor), double click, `+` `-` or the buttons, Home for the whole world |
| Search | `/` or click the box, type, Up/Down, Enter flies there, Esc closes |
| Layers | `1` borders, `2` rivers, `3` place names, `4` graticule, `5` tile outlines, `6` relief (map images from the atlas), `T` night |
| Measure | `M`, then click points; Backspace takes one back, Esc ends |
| Pins | `P` drops a pin at the cursor, or takes up the one under it (pins are saved) |
| Copy | `C` copies the latitude and longitude under the cursor |
| Atlas | `R` or a click on the status bar asks the atlas again when it is offline |

## Running it

```bash
pip install shapely                     # once, for the tile cutter
python3 tools/wayglass_tiles.py         # once: cut Natural Earth into tiles (about 75 s, 18 MB)
python3 tools/wayglass_relief.py        # once, for the Relief layer: map images (about 16 s, 7 MB)
gay-server run wayglass-atlas &         # the atlas on http://127.0.0.1:8790
gay-engine run wayglass
```

Without the atlas, Wayglass shows the bundled tiles (zoom 0 to 2) and says the atlas is offline;
it asks again now and then, and searches the 1,188 biggest places it carries itself. The
tile cutter writes both the atlas's database (`wayglass-atlas/.data/atlas.sqlite`, not in git)
and the bundled tiles (`wayglass/data/basemap.json`, in git). `gay-engine test wayglass` and
`gay-server test wayglass-atlas --db` run the checks.

The browser export (`gay-engine bundle wayglass --web`, from an engine checkout) reaches the
atlas the same way, from the page, since the atlas's routes answer with CORS headers. Its
static files (the relief pictures) don't yet (Bogay/ysengine#684), so for the Relief layer in a
browser, serve the export from the atlas itself:
`gay-engine bundle wayglass --web --out wayglass-atlas/static/app`, then open
http://127.0.0.1:8790/app/.

## Vector tiles, and map images under them

The usual slippy map draws 256 px PNG tiles from a tile server such as OpenStreetMap's. When
Wayglass was first built, GAY Engine couldn't turn bytes from the network into an image
(Bogay/ysengine#470), so Wayglass draws the map itself, from vector tiles in JSON: land,
lakes, rivers, borders and the coastline as polygons and lines, and places as points. That
turned out well (sharp at any zoom, themable, labels are real text). The data is
[Natural Earth](https://www.naturalearthdata.com) (public domain): 1:110m for zoom 0 and 1,
1:50m for 2 and 3, and 1:10m from zoom 4 to 7. Past zoom 7 the deepest tiles are drawn larger.

Since #470 an `http` GET can answer with a picture that sprites draw by name, so the **Relief**
layer (`6`) does it the slippy-map way as well: Natural Earth's shaded relief, cut into 256 px
JPEG tiles up to zoom 5 by `tools/wayglass_relief.py` and served by the atlas, under the
vector lines. The images come from our own atlas, not OpenStreetMap's servers, whose usage
policy asks for a User-Agent naming the app, which a game can't set yet.

## How it is made

- **Projection** (`src/10-geo.ys`): Web Mercator, the same square every slippy map uses, with
  the camera as a point and a zoom. Great-circle distances (haversine), points along a great
  circle (for the measuring line, which curves on a Mercator map the way it should), a scale
  bar that picks a round length, and latitude and longitude as text.
- **Tiles** (`src/20-tiles.ys`): the screen needs the tiles at the nearest zoom level; the
  missing ones nearest the middle are asked for first, at most 6 at a time. A tile that hasn't
  come yet is drawn from its nearest loaded ancestor, scaled up and clipped, so zooming in is
  never blank. While the camera flies, Wayglass asks for the tiles where it lands, not the ones
  it passes. The cache keeps the 96 tiles drawn most recently, because every `[x y]` point
  costs about 4 KB of memory on ysc (Bogay/ysengine#429). Open sea is a 404, cached as nothing.
  When the atlas doesn't answer, the app goes offline and tries again every 300 updates.
- **Drawing** (`src/30-map.ys`): each loaded tile is drawn once into a `canvas` (an image
  made at run time, Bogay/ysengine#409), all its layers from its own units (0 to 512), and
  the map is those pictures as sprites, scaled and clipped. The engine keeps a canvas on the
  GPU and draws it again only when its commands change (a theme, a layer, a zoom past a power
  of two), so panning moves pictures instead of tessellating every polygon each frame: 7 ms of
  GPU a frame while dragging, against 24 ms drawing the polygons (lavapipe). A canvas is the
  power of two at or above the size it shows at, so it is never shown larger than drawn. The
  map wraps around east to west.
- **Relief** (`src/25-relief.ys`): the pictures under the map, two requests out at a time
  with `http-image`, each drawn by its name, the nearest loaded ancestor standing in while
  one comes, and `image-drop` for the oldest past 48. With relief on, the tile canvases are
  clear and hold only the lines. Place names are placed greedily,
  biggest first, skipping a name that would cover another one or a panel.
- **Tools** (`src/40-tools.ys`): flying (zooming out on long trips, a simple form of van Wijk
  and Nuij's smooth zoom), search (the atlas's `/search`, or the bundled places offline),
  measuring and pins.
- **Panels** (`src/50-hud.ys`): the search box and its results, the layer buttons, zoom
  buttons and the status bar (scale bar, zoom, position under the cursor, atlas state).
- **The app is turn-based** (`tick-rate: 0`, `wake: [mouse-move]`): it updates only when
  something happens, a key, the mouse or an HTTP answer, and asks for 60 updates a second only
  while the camera flies.
- **Wayglass Atlas** (`../wayglass-atlas`): the relief pictures as static files
  (`static/relief/`), and three routes on gay-server over SQLite:
  `GET /tiles/:z/:x/:y.json` (the tile's JSON as stored, cacheable for a day, 404 for open
  sea), `GET /search?q=` (places by name, capitals and big cities first) and `GET /` (what it
  holds). `tools/wayglass_tiles.py` cuts the tiles with shapely, clips them with a little
  overlap so fills meet, simplifies them to about a pixel, and stores the coastline as stretches
  of the land rings instead of a second copy of the points.

## Credits

- Map data: [Natural Earth](https://www.naturalearthdata.com), public domain, including the
  relief picture (Cross Blended Hypso with Shaded Relief and Water), which
  `tools/wayglass_relief.py` takes from the basemap-data wheel on PyPI.
- Font: [Alegreya Sans](https://github.com/huertatipografica/Alegreya-Sans) by Huerta
  Tipográfica, SIL Open Font License 1.1 (`assets/OFL-alegreya-sans.txt`).
- Everything else here is this example's own.
