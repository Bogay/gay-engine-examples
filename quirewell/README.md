# Quirewell

An original Markdown notes app, made with GAY Engine to see how it does as an application
and to stress its text: Chinese and Japanese in the editor, wrapping in the preview, search
across notes. Notes are plain `.md` files in the player's folder (`user://notes/`). Write on
the left and read the rendered note on the right; search every note at once, follow
`[[wiki links]]` between notes, tick tasks in the preview, export a note as HTML.

| | |
|---|---|
| Notes | click one in the sidebar; **+ New note** or Ctrl+N; click the title to rename it; Delete asks "Sure?" first |
| Write | type in the editor; it saves by itself a second after you stop (Ctrl+S saves now); a dot in the sidebar marks a note with unsaved changes |
| Read | Ctrl+1 write only, Ctrl+2 write and read, Ctrl+3 read only (or the buttons at the top right) |
| Search | Ctrl+F or the box at the top left: every word must be in the note or its name; click a hit to put the cursor on it |
| Links | click a `[[wiki link]]` in the preview to open that note (or make it, if there is none); other links open in your browser |
| Tasks | click a box in the preview to tick or untick it in the text |
| Outline | click a heading in the sidebar, or any block of the preview, to move the editor there |
| Export | Ctrl+E saves the note as HTML where you choose (a download in the browser) |
| Stress | the **Stress** button makes a 1,000-line note in three scripts, for timing |

The first run copies three notes from `data/seed.yaml` into the folder: a welcome note that
shows every kind of block, a Chinese note (tasks, nested quotes, a table, full-width text)
and a Japanese one. Notes changed by another program while Quirewell runs (an editor, `git
pull`) are read again; the note open in the editor keeps unsaved edits.

```bash
gay-engine run quirewell
gay-engine test quirewell
gay-engine bundle quirewell --web --out out/quirewell-web
```

It needs the engine's `markdown` native plugin (`requires: [markdown]`), which comes with the
engine from [ysengine #514](https://github.com/Bogay/ysengine/pull/514) on.

## How it is made

- **Markdown is parsed natively.** The engine's `markdown` plugin wraps
  [pulldown-cmark](https://github.com/pulldown-cmark/pulldown-cmark): `md-parse` gives a flat
  list of blocks (headings, paragraphs, list items with their bullets and task boxes, quotes and
  GitHub alerts, code, tables, front matter, footnotes) of styled spans, each with its source
  line; `md-search` finds every word of a query across all notes, folding case and full-width
  forms, with the line, column and a snippet for each hit; `md-words` counts words (each CJK
  character is one) and `md-html` writes the export. A game repository can't ship a native
  plugin (#489), so the plugin lives in the engine.
- **The notes** (`src/10-notes.ys`): every note's text is in the state, so search and backlinks
  see them all. Files go through the `fs` effect: a `list` at the start, a `read` per note, a
  `write` a second after the last edit, and a `watch` on the folder.
- **The preview** (`src/20-preview.ys`): each block becomes spans for `rich-layout` (which wraps
  between CJK characters), plus the decorations Markdown needs: code backgrounds, link
  underlines, strikethrough, quote bars, task boxes, table grids. Each block's layout is kept by
  its text and width, so a keystroke lays out only the block it changed (12 ms instead of 100 ms
  a keystroke in a 1,000-line note). Only blocks on screen are drawn.
- **The sidebar** (`src/30-side.ys`): the notes, the open note's outline and the notes that link
  to it (an `md-search` for `"[[name"`), or the search's hits with the match marked.
- **The app** (`src/40-app.ys`): the editor is a `ui-text-area` with line numbers; the bars,
  buttons and search box are ui prelude widgets; clicks in the preview map back to source lines.

Fonts: [Huninn](https://github.com/justfont/Huninn) (OFL 1.1, Chinese and Japanese) and
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (OFL 1.1) for code; their licences
are in `assets/`.

`tests/quirewell.ys` checks the first-run copy, reading notes on a later run (an unreadable one doesn't stop the start), typing and the
autosave a second later, ticking tasks, following and making wiki links, CJK search and its hit
positions, the preview's click targets, that an edit reuses the other blocks' layouts, name
cleaning and backlinks. See [FRICTION.md](FRICTION.md) for what building it showed.
