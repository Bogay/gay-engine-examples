# Siftglass

A data explorer made with GAY Engine, to see how the engine does as a tool rather than a game.
Open a CSV, TSV, JSON or YAML file, filter and sort its rows, read any column's summary, and
chart what's left. It runs turn-based (it only updates when you do something) in a window you
can resize, on the desktop and in the browser.

| | |
|---|---|
| Open a file | click it under **Files**. `data/` ships four made-up datasets; **Open...** takes a file of yours (an upload in the browser), files in the player's folder (`user://`, below) show up by themselves, or paste CSV or TSV text with Ctrl+V |
| See a column | click it under **Columns**, or its header: the right panel shows its count, missing values, min, max, mean, median, quartiles, a small histogram and its most common values |
| Search | type in **Search every column** (Ctrl+F) |
| Filter | pick a column, an op (is, is not, >, >=, <, <=, contains, lacks, starts with, is empty, not empty) and a value, then **Add** (or Enter). Click a chip to drop it. Clicking one of the most common values, a bar or a bin adds the filter that keeps just those rows |
| Sort | click a header: ascending, again for descending, again for the file's order |
| Look at a row | click it: the right panel shows every column of it. Esc lets it go |
| Chart | the **Chart** tab: bars (a count, sum, mean, median, min or max per value of a column, the 14 biggest and the rest as "other"), a line over a date column's days, months or years, a histogram of a number column, or a scatter of two. Hover for the numbers |
| Export | **Export rows (CSV)** writes the rows the filters keep, in their sorted order, to `user://exports/` |

The query (file, filters, search, sort, chart) is kept in a save slot, so the next start opens
where you left off.

## The datasets

All four are invented by `tools/siftglass_data.ys` (seeded, the same bytes every run), with a
few things in them worth finding. The files here came from its earlier Python version, which
drew Python's random numbers; a new run draws different, equally made-up ones.

| File | Rows | What's in it |
|---|---|---|
| `weather.csv` | 2,193 | daily weather for three towns over 2024 and 2025: temperature, low, rain, wind, sky. A storm week in October 2024, and nine days in March 2025 when Saltreach's rain gauge was broken |
| `orchard.json` | 480 | three harvests of 160 apple trees: variety, row, age, kg, picking date, grade. Rows 7 and 8 had a bad 2024 |
| `ferries.yaml` | 52 | an island ferry timetable, written by hand as YAML |
| `trips.csv` | 20,000 | a year of bus trips: stops, hour, km, minutes, fare, how it was paid, rating. Fares went up in July |

`gay-engine script tools/siftglass_data.ys --big 200000` also writes `siftglass/user/trips-big.csv`
(12 MB, 200,000 rows), for timing.

## Your own files

Under `gay-engine run siftglass`, the player's folder is `siftglass/user/` (gitignored): copy
a `.csv`, `.tsv`, `.json`, `.yaml` or `.yml` file there and it shows up under Files (the folder
is watched). In a desktop bundle it is the player's data folder (printed when the app starts),
and in the browser it is the page's private storage, which you can't put files in: use
**Open...** or paste the text instead. Export saves the kept rows as CSV where you choose
(a download in the browser).

JSON and YAML files can hold records (a list of maps), rows (a list of lists, the first one
the names), columns (a map of lists), or a map with the records under one key.

## How it's built

The engine's [`table` native plugin](https://github.com/Bogay/ysengine/blob/main/docs/table.md)
does the data work in Rust, in the same update: `table-csv` reads CSV with the csv crate and
types each column, `table-query` filters, searches and sorts into an index vector, and
`table-page`, `table-stats`, `table-group`, `table-hist`, `table-xy` and `table-csv-out` page,
summarise, chart and export from it. The app is YS (about 1,100 lines) and the prelude's ui
kit: lists, dropdowns, text fields, tabs, scroll views and a status bar.

| File | |
|---|---|
| `main.ys` | config (resizable, turn-based, `requires: [table]`) |
| `src/10-data.ys` | finding files (fs list and watch), reading them (fs read), pasting |
| `src/20-query.ys` | the filters, search and sort; `requery` works out the rows, the column summary and the chart's numbers once per change |
| `src/30-grid.ys` | the table: a header and a scroll view that asks only for the rows in sight |
| `src/40-chart.ys` | bars, line, histogram and scatter, with axes, hover and click-to-filter |
| `src/50-side.ys` | the Files and Columns lists, the column summary, the row |
| `src/60-app.ys` | the layout, keys, export and the saved session |
| `tests/siftglass.ys` | the logic without a window: loading, filters, search, sort, charts, paste, export, the saved session |

## Running it

It needs a GAY Engine with the `table` plugin: main from [e7f3f39](https://github.com/Bogay/ysengine/commit/e7f3f39) on (#483), until it is in a release.

```bash
gay-engine run siftglass
gay-engine test siftglass
gay-engine shot siftglass --out out/siftglass.png
gay-engine bundle siftglass --web --out out/siftglass-web   # from an engine checkout, after scripts/build-web.sh
```

A web export has only the JSON and YAML datasets (`data/` goes to the browser as one
`data.json`, FRICTION.md item 3), so it opens `ferries` first; paste CSV text to bring your own.

Fonts: Outfit (SIL Open Font License, `assets/outfit-OFL.txt`) and JetBrains Mono (SIL Open
Font License, `assets/mono-OFL.txt`).
