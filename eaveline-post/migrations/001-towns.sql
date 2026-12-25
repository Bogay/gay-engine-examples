-- A town as the game writes it (eaveline/src/46-short.ys), under its code. The server never changes the text.
CREATE TABLE towns (
  code TEXT PRIMARY KEY,
  town TEXT NOT NULL,
  created INTEGER NOT NULL
);

-- How many letters all towns have together, in one row, as adding them up would read the whole table.
CREATE TABLE totals (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  letters INTEGER NOT NULL
);
INSERT INTO totals (id, letters) VALUES (1, 0);
