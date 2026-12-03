-- Every change anyone made to a board, in the order the server took them.
-- A board is whatever its changes add up to: clients fold them in seq order.
CREATE TABLE ops (
  seq INTEGER PRIMARY KEY AUTOINCREMENT,
  board TEXT NOT NULL,
  client TEXT NOT NULL,
  cid INTEGER NOT NULL,       -- the client's own number for the change, so a resend is a no-op
  op TEXT NOT NULL,           -- the change as JSON
  at INTEGER NOT NULL,
  UNIQUE (board, client, cid)
);
CREATE INDEX ops_board ON ops (board, seq);

-- Who is looking at a board, and where their pointer is.
CREATE TABLE here (
  board TEXT NOT NULL,
  client TEXT NOT NULL,
  name TEXT NOT NULL,
  color TEXT NOT NULL,
  x REAL NOT NULL,
  y REAL NOT NULL,
  at INTEGER NOT NULL,
  PRIMARY KEY (board, client)
);
