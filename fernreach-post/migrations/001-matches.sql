-- A match: who plays Moss (who opened it) and Ember (who joined it), its
-- map, and where it stands. Turns are kept one row each, in order.
CREATE TABLE matches (
  id INTEGER PRIMARY KEY,
  map TEXT NOT NULL,
  moss INTEGER NOT NULL,
  moss_name TEXT NOT NULL,
  ember INTEGER,
  ember_name TEXT,
  status TEXT NOT NULL,          -- open, playing, done
  winner TEXT,                   -- Moss, Ember or draw; null while not over
  created INTEGER NOT NULL,
  updated INTEGER NOT NULL
);

CREATE TABLE turns (
  match INTEGER NOT NULL,
  n INTEGER NOT NULL,            -- 0, 1, 2 ...: Moss plays the even ones
  actions TEXT NOT NULL,         -- the turn's actions, as JSON
  sum TEXT NOT NULL,             -- the match after the turn, as the player's game saw it
  at INTEGER NOT NULL,
  PRIMARY KEY (match, n)
);

CREATE INDEX matches_status ON matches (status, updated);
