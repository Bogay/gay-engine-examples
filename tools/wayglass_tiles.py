#!/usr/bin/env python3
"""Cut Natural Earth into Wayglass's vector tiles.

Wayglass draws its map from tiles in JSON, cut here from Natural Earth
(public domain, https://www.naturalearthdata.com). This writes:

  wayglass/data/basemap.json         zoom 0-2, bundled with the app (works offline)
  wayglass-atlas/.data/atlas.sqlite  every tile up to --max-zoom, plus the places
                                     the search looks through, for the
                                     wayglass-atlas tile server (gay-server)

A tile is {"z" "x" "y" "land" "hole" "lake" "coast" "river" "border" "place"}.
Coordinates are whole numbers from 0 to EXTENT across the tile, in Web
Mercator, so a tile drawn at 256 px is scaled by 256 / EXTENT. Shapes are
lists of [x y] points; places are [x y name rank population country].
The coastline is not stored again: "coast" lists the stretches of the land
rings that aren't the tile's own cut edge, as [ring from to closed], so the
app draws them from the same points (every [x y] costs Wayglass about 4 KB
of memory, see FRICTION.md).

Needs shapely (pip install shapely). The Natural Earth GeoJSON comes from
github.com/nvkelso/natural-earth-vector and is kept in --cache.

  python3 tools/wayglass_tiles.py                  # max zoom 7 (about 75 s, 18 MB)
  python3 tools/wayglass_tiles.py --max-zoom 4     # quicker, smaller
"""
import argparse, json, math, os, sqlite3, sys, time, urllib.request

import shapely
from shapely import box
from shapely.geometry import LineString, MultiLineString, Polygon, MultiPolygon, GeometryCollection

EXTENT = 512          # tile units across a tile
PAD = 2               # tile units of overlap, so fills meet without hairlines
BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
MAX_LAT = 85.05112878
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# which Natural Earth scale each zoom uses
def scale_for(z):
    return "110m" if z <= 1 else "50m" if z <= 3 else "10m"

LAYERS = {
    "land": "land",
    "lake": "lakes",
    "river": "rivers_lake_centerlines",
    "border": "admin_0_boundary_lines_land",
}


def fetch(cache, name):
    path = os.path.join(cache, name + ".geojson")
    if not os.path.exists(path):
        os.makedirs(cache, exist_ok=True)
        print("downloading", name, file=sys.stderr)
        req = urllib.request.Request(BASE + name + ".geojson", headers={"User-Agent": "wayglass-tiles"})
        with urllib.request.urlopen(req) as r, open(path + ".part", "wb") as f:
            f.write(r.read())
        os.replace(path + ".part", path)
    with open(path) as f:
        return json.load(f)


def merc(coords):
    """lon/lat array (n,2) -> Web Mercator in 0..1 (y down)."""
    import numpy as np
    lon = coords[:, 0]
    lat = np.clip(coords[:, 1], -MAX_LAT, MAX_LAT)
    x = (lon + 180.0) / 360.0
    y = (1.0 - np.log(np.tan(np.radians(lat)) + 1.0 / np.cos(np.radians(lat))) / math.pi) / 2.0
    return np.stack([x, y], axis=1)


def load_layer(cache, scale, layer):
    data = fetch(cache, "ne_%s_%s" % (scale, LAYERS[layer]))
    geoms = []
    for f in data["features"]:
        if f.get("geometry") is None:
            continue
        g = shapely.geometry.shape(f["geometry"])
        g = shapely.transform(g, merc)
        if not g.is_valid:
            g = g.buffer(0)
        if not g.is_empty:
            geoms.append(g)
    return geoms, shapely.STRtree(geoms)


def parts(g):
    if g.is_empty:
        return []
    if isinstance(g, (MultiPolygon, MultiLineString, GeometryCollection)):
        return [p for sub in g.geoms for p in parts(sub)]
    return [g]


def ring(coords):
    out = []
    for x, y in coords:
        p = [int(round(x)), int(round(y))]
        if not out or out[-1] != p:
            out.append(p)
    if len(out) > 1 and out[0] == out[-1]:
        out.pop()
    return out


def on_edge(p, q):
    """Both ends on the same side of the cut (the clip box, PAD outside)."""
    for i in (0, 1):
        for v in (-PAD, EXTENT + PAD):
            if abs(p[i] - v) <= 1 and abs(q[i] - v) <= 1:
                return True
    return False


def coast_runs(i, pts):
    """The ring turned to start after a cut edge, and its coast stretches."""
    n = len(pts)
    edges = [on_edge(pts[k], pts[(k + 1) % n]) for k in range(n)]
    if not any(edges):
        return pts, [[i, 0, n, True]]
    if all(edges):
        return pts, []
    k = edges.index(True)
    rot = (k + 1) % n
    pts = pts[rot:] + pts[:rot]
    edges = edges[rot:] + edges[:rot]
    runs, start = [], None
    for k in range(n):
        if not edges[k] and start is None:
            start = k
        if edges[k] and start is not None:
            runs.append([i, start, k + 1, False])
            start = None
    if start is not None:
        runs.append([i, start, n, False])
    return pts, runs


def cut(layers, z, x, y):
    n = 2 ** z
    pad = PAD / EXTENT / n
    x0, y0 = x / n, y / n
    clip = (x0 - pad, y0 - pad, x0 + 1 / n + pad, y0 + 1 / n + pad)
    area = box(*clip)
    k = EXTENT * n
    tile = {}
    for name, (geoms, tree) in layers.items():
        out = []
        for i in tree.query(area):
            g = shapely.clip_by_rect(geoms[i], *clip)
            if g.is_empty:
                continue
            g = shapely.transform(g, lambda c: (c - (x0, y0)) * k)
            g = g.simplify(1.0, preserve_topology=name in ("land", "lake"))
            for p in parts(g):
                if isinstance(p, Polygon):
                    pts = ring(p.exterior.coords)
                    if len(pts) >= 3:
                        if name == "land":
                            pts, runs = coast_runs(len(out), pts)
                            if runs:
                                tile.setdefault("coast", []).extend(runs)
                        out.append(pts)
                    if name == "land":
                        for hole in p.interiors:
                            h = ring(hole.coords)
                            if len(h) >= 3:
                                tile.setdefault("hole", []).append(h)
                elif isinstance(p, LineString):
                    pts = [[int(round(a)), int(round(b))] for a, b in p.coords]
                    if len(pts) >= 2:
                        out.append(pts)
        if out:
            tile[name] = out
    return tile


def load_places(cache):
    data = fetch(cache, "ne_10m_populated_places_simple")
    import numpy as np
    places = []
    for f in data["features"]:
        p = f["properties"]
        lon, lat = p["longitude"], p["latitude"]
        mx, my = merc(np.array([[lon, lat]]))[0]
        places.append({
            "name": p["name"], "ascii": p["nameascii"] or p["name"], "country": p["adm0name"] or "",
            "lat": round(lat, 5), "lon": round(lon, 5), "mx": mx, "my": my,
            "pop": int(p["pop_max"] or 0), "min_zoom": float(p["min_zoom"]),
            "rank": int(p["scalerank"]), "capital": int(p["adm0cap"] or 0),
        })
    places.sort(key=lambda q: (q["min_zoom"], -q["pop"]))
    return places


def tile_places(places, z, x, y, limit=40):
    n = 2 ** z
    out = []
    for q in places:
        if q["min_zoom"] > z + 1.5:
            continue
        tx, ty = q["mx"] * n - x, q["my"] * n - y
        if 0 <= tx < 1 and 0 <= ty < 1:
            # rank: 0 for capitals, else the zoom the place shows from
            rank = 0 if q["capital"] else max(1, int(q["min_zoom"]))
            out.append([int(tx * EXTENT), int(ty * EXTENT), q["name"], rank, q["pop"], q["country"]])
            if len(out) >= limit:
                break
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max-zoom", type=int, default=7)
    ap.add_argument("--cache", default=os.path.join(ROOT, "out", "natural-earth"))
    ap.add_argument("--db", default=os.path.join(ROOT, "wayglass-atlas", ".data", "atlas.sqlite"))
    ap.add_argument("--basemap", default=os.path.join(ROOT, "wayglass", "data", "basemap.json"))
    ap.add_argument("--basemap-zoom", type=int, default=2)
    args = ap.parse_args()

    t0 = time.time()
    places = load_places(args.cache)
    by_scale = {}
    os.makedirs(os.path.dirname(args.db), exist_ok=True)
    if os.path.exists(args.db):
        os.remove(args.db)
    db = sqlite3.connect(args.db)
    db.executescript(open(os.path.join(ROOT, "wayglass-atlas", "migrations", "001_atlas.sql")).read())
    db.executemany(
        "INSERT INTO places (name, ascii, country, lat, lon, pop, rank, capital) VALUES (?,?,?,?,?,?,?,?)",
        [(q["name"], q["ascii"].lower(), q["country"], q["lat"], q["lon"], q["pop"], q["min_zoom"], q["capital"])
         for q in places])

    basemap = []
    count, size = 0, 0
    todo = [(0, 0, 0)]
    while todo:
        z, x, y = todo.pop()
        sc = scale_for(z)
        if sc not in by_scale:
            by_scale[sc] = {name: load_layer(args.cache, sc, name) for name in LAYERS}
        tile = cut(by_scale[sc], z, x, y)
        pl = tile_places(places, z, x, y)
        if pl:
            tile["place"] = pl
        if not tile:
            continue          # open sea: nothing here or below
        tile = {"z": z, "x": x, "y": y, **tile}
        body = json.dumps(tile, separators=(",", ":"), ensure_ascii=False)
        db.execute("INSERT INTO tiles (z, x, y, body) VALUES (?,?,?,?)", (z, x, y, body))
        count += 1
        size += len(body)
        if z <= args.basemap_zoom:
            basemap.append(tile)
        if z < args.max_zoom:
            for dx in (0, 1):
                for dy in (0, 1):
                    todo.append((z + 1, 2 * x + dx, 2 * y + dy))
    db.execute("INSERT INTO meta (k, v) VALUES ('max_zoom', ?), ('extent', ?), ('source', ?)",
               (str(args.max_zoom), str(EXTENT), "Natural Earth (public domain)"))
    db.commit()
    db.close()
    basemap.sort(key=lambda t: (t["z"], t["y"], t["x"]))
    os.makedirs(os.path.dirname(args.basemap), exist_ok=True)
    with open(args.basemap, "w") as f:
        gazetteer = [[q["name"], q["country"], q["lat"], q["lon"], q["pop"], q["capital"] == 1]
                     for q in sorted(places, key=lambda q: (-q["capital"], -q["pop"])) if q["min_zoom"] < 6]
        json.dump({"extent": EXTENT, "max-zoom": args.basemap_zoom, "tiles": basemap, "places": gazetteer}, f,
                  separators=(",", ":"), ensure_ascii=False)
    print("%d tiles, %.1f MB of JSON, %d places, basemap %d tiles (%.0f KB), %.0f s" % (
        count, size / 1e6, len(places), len(basemap), os.path.getsize(args.basemap) / 1e3, time.time() - t0))


if __name__ == "__main__":
    main()
