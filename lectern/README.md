# Lectern

A slide deck presenter, made with GAY Engine as a test of how it does as an application
rather than a game. Write a talk in Markdown, pick it, and present it: transitions,
builds, an overview of every slide, a laser pointer and a pen, a clock, presenter notes
on a second screen, and an export to PNG and PDF.

| | |
|---|---|
| Next build or slide | Right, Space, PgDn, Down, Enter, click |
| The one before | Left, PgUp, Up, Backspace, right click |
| First / last slide | Home / End |
| Go to slide 12 | type 12, then Enter |
| Overview of every slide | O or Tab (arrows and Enter, or a click, to jump) |
| Presenter view (notes, next slide, clock) | P |
| Black screen | B or `.` |
| Light or dark theme | T |
| Laser pointer / pen / clear the ink | L / D / C |
| Restart the clock | R |
| Fullscreen | F (or F11) |
| Back (overview, presenter view, deck picker) | Esc |

## Writing a deck

A deck is a Markdown file in `decks/`. Slides are split by a line of three dashes, and a
front matter block (Marp's form) at the top sets the deck's title, theme (`dusk` or
`paper`), transition and length in minutes. `decks/lectern.md` is a talk about Lectern
itself and uses everything:

```markdown
---
title: My talk
theme: dusk
transition: fade
minutes: 20
---

# My talk

By **me**

---

<!-- transition: push -->

## Agenda

- Bullets, **bold**, *italic*, `code` and [links](https://example.com)
  - nested ones
+ a build: comes out on its own click
1. numbered

Notes:
Only the presenter sees this.
```

| Markdown | On the slide |
|---|---|
| `#`, `##`, `###` | headings; a slide's first `#` or `##` is its title |
| `- item`, `1. item`, indented two spaces deeper to nest | lists |
| `+ item` | a build: a bullet that appears on the next click, fading in |
| `> text` | a quote |
| a fenced code block | mono text on a panel, comments dimmed and strings coloured |
| `\| a \| b \|` rows | a table; its first row is the header |
| `![alt](name)` | the image `assets/name.png`, filling the space left |
| `***` on its own line | the next column |
| `<!-- transition: wipe -->`, `<!-- layout: section -->`, `<!-- bg: #223 -->` | settings for this slide |
| `Notes:` (or `???`) on its own line | everything after it is the presenter's notes |

Transitions are `fade`, `push`, `cover`, `zoom`, `wipe` and `none`. Layouts are worked out
(a first slide of a heading and a line is a `title`, a lone heading a `section`, a lone image
`image`) and can be set. A slide whose text doesn't fit is laid out again at smaller sizes
until it does.

Saving the file while it is open updates the slides at once, on the same slide.

A deck can also be YAML, in `data/` (`data/standup.yaml`): a `slides` list of `title`,
`body` (Markdown), `notes` and the settings above, or a whole Markdown deck as one string
under `markdown:`. Online, and in a web export on a static host, only these are there
(Bogay/ysengine#466).

## Two screens

The engine draws one window per game, so the presenter's screen is a second copy of
Lectern in the same online room (Bogay/ysengine#467):

```bash
gay-engine serve --host 127.0.0.1                                   # the relay
gay-engine run lectern --net ws://127.0.0.1:7878/talk --players 2   # player 1: the slides
gay-engine run lectern --net ws://127.0.0.1:7878/talk --players 2   # player 2: the presenter
```

Player 1 shows the slides, player 2 the presenter's screen, and keys on either move both.
The presenter can be a browser (`index.html?net=ws://HOST:7878/talk&players=2` on the web
export): a desktop audience screen and a Chromium presenter shared a room here without a desync. Alone, P
shows the presenter's screen in place of the slides, to rehearse.

## Exporting

```bash
GE=path/to/gay-engine gay-engine script tools/lectern_export.ys lectern [--scale 2] [--theme paper]
```

plays the deck headless with `gay-engine shot`: it picks the deck, goes to each slide,
brings out every build, waits for the transition and saves the frame, at `--scale 2` by
default (2560 x 1440). The PNGs and a PDF of them (with ImageMagick) go to `out/lectern-<deck>/`.

## How it is made

- **Markdown** (`src/10-md.ys`): a reduce over the lines, one small state machine (body,
  code, notes). Inline Markdown becomes the rich prelude module's BBCode-style tags, with
  two custom tags for code and links. Nothing is copied from another presenter: the format
  borrows only the common `---` separators and front matter.
- **Layout** (`src/20-slide.ys`): blocks flow down one or more columns; text is laid out by
  `rich-layout` with real fonts (DejaVu Sans and Sans Bold for text, Outfit for headings,
  JetBrains Mono for code). Each command is tagged with its build. A laid out slide is
  kept in a cache by slide and theme, so a frame only draws.
- **Showing** (`src/30-show.ys`): the transition draws both slides in groups (moved,
  scaled, clipped); fades set the alpha of every colour, since a group has no opacity
  (Bogay/ysengine#462).
- **The presenter's screen** (`src/40-presenter.ys`): a `tui` layout in JetBrains Mono,
  with the real current and next slides scaled into its empty panels (their places come
  from the tui result's `areas`) and the notes in a proportional font.
- **Overview and picker** (`src/50-screens.ys`): thumbnails are the slides themselves in
  scaled, clipped groups.

## Running and checking

```bash
gay-engine run lectern                 # pick a deck and present
gay-engine test lectern                # 34 checks: the parser, moving through a deck, the presenter's screen, the pen
gay-engine script tools/lectern_export.ys lectern   # PNGs and a PDF of the demo talk
```

Fonts: DejaVu Sans (`assets/dejavu-LICENSE.txt`), Outfit (`assets/outfit-OFL.txt`) and
JetBrains Mono (`assets/mono-LICENSE.txt`), unmodified. `assets/presenter.png` is a
screenshot of the presenter's screen, for the demo talk.
