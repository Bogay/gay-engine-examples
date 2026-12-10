---
title: Slides in a game engine
author: Lectern
theme: dusk
transition: fade
minutes: 10
---

# Slides in a game engine

A talk about **Lectern**, made with *GAY Engine*

Notes:
Welcome. This deck is the app's own demo: every slide here is
Markdown from decks/lectern.md, laid out while you watch.

Press P to see this screen as the presenter does.

---

## Why a presenter in a game engine?

- A slide is a picture that changes when you press a key
- A game engine already draws pictures and reads keys
+ Transitions are just **tweens**
+ A second screen is just **multiplayer**
+ Exporting is just a **screenshot**

Notes:
The plus-sign bullets are builds: each comes out on its own click.
Go slowly here, this is the whole argument of the talk.

---

<!-- transition: push -->

## Writing a deck

```markdown
---
title: My talk
minutes: 20
---
# Hello
- a bullet
+ a build, one click at a time
Notes:
Only the presenter sees this.
```

Notes:
Slides are split by three dashes, like Marp and reveal.js.
The front matter sets the title, the theme, the transition and
how long the talk should take.

---

<!-- transition: push -->

## What a slide can hold

- Headings, paragraphs, **bold**, *italic* and `code`
- Lists that nest
  - like this one
  - numbered too
- Quotes, code blocks, tables and images
- Two columns, split by a line of `***`

> Everything is plain Markdown, so a deck reads fine on GitHub too.

Notes:
The inline styles become the rich prelude module's tags: [b], [i] and two
custom tags for code and links.

---

## Two columns

**On the left**, the source:

```yaml
defn view(s):
  # the slide at its build
  slide-view(s)
```

***

**On the right**, what it does:

1. Looks the slide up in a cache
2. Keeps the commands of the builds that are out
3. Fades the newest one in
4. Draws the transition, if one is running

Notes:
A slide is laid out once, then kept: laying text out costs a few
milliseconds, drawing it costs almost nothing.

---

<!-- transition: zoom -->

# Transitions

---

## Five kinds of transition

| Name | What it does |
|---|---|
| `fade` | the next slide fades in over this one |
| `push` | both slides slide sideways |
| `cover` | the next slide slides in over this one |
| `zoom` | the next slide grows in, fading |
| `wipe` | the next slide is uncovered from the left |

Set one for the deck in the front matter, or one slide with
`<!-- transition: wipe -->`.

Notes:
Going back plays the same transition backwards.

---

<!-- transition: wipe -->

## How a fade works

The engine has no half-transparent group, so a fade walks every
draw command and sets the **alpha** of each colour in it.

```ys
defn fade-cmd(a cmd):
  cmd =: assoc(cmd "color" fade-color(cmd.color a))
  if contains?(cmd "group"):
    assoc(cmd "group" mapv(partial(fade-cmd a) cmd.group))
```

Notes:
This is friction item 1 in FRICTION.md: a group opacity would make this a
single number.

---

<!-- transition: cover -->

## The presenter's screen

![The presenter's screen](presenter)

Notes:
The notes, the clock and the next slide, drawn with the tui plugin.
The two slides in it are the real slides, scaled into the panels.

---

## Two screens, one deck

- Run a relay: `gay-engine serve`
+ Start Lectern twice in one room
+ Player 1 is the **audience**, player 2 the **presenter**
+ Keys on either screen move both, in lockstep

Notes:
The phone in your pocket can be the presenter: the browser player joins
the same room.

---

## Exporting

- `tools/lectern_export.ys` plays the deck headless
- One PNG per slide with `shot --scale 2`: 2560 x 1440
- Joined into a PDF with ImageMagick

```bash
gay-engine script tools/lectern_export.ys lectern/decks/lectern.md
```

Notes:
shot runs the same app, so the export is exactly what the audience saw.

---

<!-- layout: section -->

# Thank you

Notes:
Questions. B blanks the screen while people talk.
