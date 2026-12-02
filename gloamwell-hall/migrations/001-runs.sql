-- Every finished run of Gloamwell, best first by: won, deepest floor, gold.
CREATE TABLE runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  names TEXT NOT NULL,
  online INTEGER NOT NULL,
  floor INTEGER NOT NULL,
  won INTEGER NOT NULL,
  gold INTEGER NOT NULL,
  kills INTEGER NOT NULL,
  secs INTEGER NOT NULL,
  at INTEGER NOT NULL
);
CREATE INDEX runs_rank ON runs (won DESC, floor DESC, gold DESC, secs ASC);
