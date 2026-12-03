-- Wayglass's atlas: vector tiles and the places the search looks through.
-- tools/wayglass_tiles.py fills both from Natural Earth (public domain).
CREATE TABLE IF NOT EXISTS tiles (
  z INTEGER NOT NULL,
  x INTEGER NOT NULL,
  y INTEGER NOT NULL,
  body TEXT NOT NULL,
  PRIMARY KEY (z, x, y)
);
CREATE TABLE IF NOT EXISTS places (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  ascii TEXT NOT NULL,      -- lower case, for the search
  country TEXT NOT NULL,
  lat REAL NOT NULL,
  lon REAL NOT NULL,
  pop INTEGER NOT NULL,
  rank REAL NOT NULL,       -- the zoom the place shows from
  capital INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS places_ascii ON places (ascii);
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT NOT NULL);
