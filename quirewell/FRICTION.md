# Quirewell: friction log

What building Quirewell showed about GAY Engine as a toolkit for a **text-heavy
application**, used the way an outside developer would, with one exception: Markdown
needed a native plugin, and native plugins live in the engine (#489), so
`crates/gay-markdown` (pulldown-cmark) was added to Bogay/ysengine alongside this example ([#514](https://github.com/Bogay/ysengine/pull/514)).
Engine 0.2.0 from Bogay/ysengine main at a590ad0 (that plugin merged). The questions: can a
game engine carry a notes app with CJK text, how does its text input hold up as an IME and
text stress test, and how fast is the editor on a long note? Linux x86_64 cloud container,
4 cores, no GPU (lavapipe).

## The short answer

Yes for reading, searching and editing, no for typing CJK. The preview (rich text, wrapping
between CJK characters, tables, quotes, task boxes) and the search came together quickly once
Markdown was native data. The editor works, and Chinese and Japanese text in it displays,
pastes, edits and saves correctly after one engine fix (text areas mismeasured CJK in big
fonts, fixed in the plugin's PR). But a player can't type Chinese or Japanese at all: there
is no input method support on the desktop or in the browser (#413), so CJK comes only from
pasting. That is the one gap that stops this app being real for its own audience.

## Numbers

| What | Measured |
|---|---|
| Size | 914 lines of YS in 5 files, 77 lines of tests, three seed notes in `data/seed.yaml`; the `markdown` plugin in the engine is 973 lines of Rust |
| Load to first frame, headless (`shot`) | 0.98 s, 263 MB peak RSS (Huninn is a 4.5 MB font) |
| Native plugin | `md-parse` of a 1,000-line note about 6 ms, `md-search` over it under 1 ms (desktop, release build) |
| A keystroke in the 1,000-line stress note (13,720 CJK characters) | about 12 ms: parse, layout of the changed block only, draw. Laying out the whole preview again took about 100 ms, so each block's layout is kept by its text and width |
| Window under Xvfb, stress note open | 7.4 ms a tick, 55 frames a second; RSS 362 MB idle, 376 MB with the stress note, 381 MB after typing in it |
| Replaying the tour (`shot --input demos/tour.jsonl`, 598 updates) | 2.4 ms an update |
| Web export (`bundle --web`) | 20 MB. Headless Chromium, WebGL2: notes ready in 1.7 s; opening a note, typing, ticking tasks and searching all work, and the notes are in OPFS. WebGPU wasn't checked: in this container its device is lost on the first frame shown (see the engine's CLAUDE.md) |
| Tests | 24 checks (`gay-engine test quirewell`) |

## What worked well

- **A native plugin was the right tool.** pulldown-cmark is fast, complete (tables, task lists,
  footnotes, alerts, wiki links, front matter) and the plugin API made it about a day's work,
  with a fuzz case for free. Returning flat blocks of spans, instead of a tree, made the
  preview a simple loop.
- **`rich-layout` wraps CJK correctly** (between characters, no full-width punctuation at the
  start of a line) and keeps the span keys it doesn't know on each piece, so links and code
  spans could be found again for underlines, backgrounds and clicks.
- **`fs` with `watch`.** Notes are real files the player can edit with another program, and the
  app sees their changes. The same code works in the browser (OPFS) with no change.
- **ui prelude widgets** gave the search box, buttons, rename field and the editor itself
  (`ui-text-area` with line numbers and the new public cursor functions from #459).
- **`group` with `clip`** made the scrolling preview cheap: each block is laid out once at y = 0
  and placed with a group, and only groups on screen are drawn.
- **Recordings replay `fs` answers**, so the gallery's screenshot comes from a recorded tour,
  files and all.

## Friction

Severity as in Sprout's log: **high** blocks or badly slows an app of this kind,
**medium** costs real time or needs a workaround in every app, **low** is polish.

1. **No input method (IME)** (high for a CJK app, known:
   [#413](https://github.com/Bogay/ysengine/issues/413)). The desktop never enables winit's IME
   events and the browser reads only `keydown`, so Chinese, Japanese and Korean can't be typed,
   only pasted. Everything after the text arrives (display, cursor, saving, search) works.
2. **Text areas mismeasured CJK in big fonts** (high, **fixed** in the plugin's ysengine PR).
   `ui-text-area` measured every non-Latin-1 character of a font with more than 1,024 glyphs as
   the missing glyph, so the cursor, selection and clicks drifted and lines drew past the box.
3. **Ctrl+letter shortcuts are typed into the focused field** (medium,
   [#505](https://github.com/Bogay/ysengine/issues/505)). Ctrl+F put an "f" in the editor.
   Quirewell drops `input.text` while Ctrl or Super is held.
4. **No soft wrap in `ui-text-area`** (medium,
   [#506](https://github.com/Bogay/ysengine/issues/506)). A paragraph is one long line, so the
   editor scrolls sideways; the preview wraps, the editor can't.
5. **No font fallback** (medium, [#507](https://github.com/Bogay/ysengine/issues/507)). The code
   font has no CJK, so a code span with CJK in it switches to the main font; Huninn has no
   Hangul, so Korean shows boxes everywhere.
6. **Native plugins must live in the engine** (medium for apps, known:
   [#489](https://github.com/Bogay/ysengine/issues/489), #101). The Markdown plugin had to be an
   engine PR, so this example can't run on a released engine until that merges.
7. **A web export leaves out the game's other folders** (medium,
   [#508](https://github.com/Bogay/ysengine/issues/508)). Seed notes in `seed/*.md` read fine on
   the desktop and answered "not found" in the browser; they moved to `data/seed.yaml`.
8. **No way to open a link** (low, [#509](https://github.com/Bogay/ysengine/issues/509)). Links
   are copied to the clipboard instead. **Fixed** (#571): a click on a link sends
   `{"open" href}`, which opens the browser (or a new tab on the web).
9. **No public hit test for rich text** (low, [#510](https://github.com/Bogay/ysengine/issues/510)).
   Clickable links read the layout's undocumented units.
10. **No files from the player** (low here, known:
    [#480](https://github.com/Bogay/ysengine/issues/480)). Exports land in `user://export/`, which
    the player can't reach in the browser; images in notes can only be game assets, so the
    preview shows an image's alt text. **Export fixed** (#574): Ctrl+E saves the HTML where
    the player chooses (`fs-save-as`: a dialog, or a download). Images from the player are
    still out of reach.
11. **Smaller things, not filed.** `fs` lists give no modification time, so notes can't be sorted
    by "last edited"; the F1 state view shows CJK as `????` (like #249 in the editor);
    `clojure.string/replace-first` is missing in ysc; under Xvfb, `xdotool type` with CJK
    dropped characters and a Ctrl release now and then, so the tour's search text was put into
    the recording by hand (a test-tool problem, not the engine's).
12. **YAMLScript traps met again** (low, known: #357, #383, #415, #469). ` #` anywhere in a line
    starts a YAML comment, so `#"regex"` and `#{set}` had to be `re-pattern(...)` and `set([...])`;
    a mapping value starting with `{` or `[` is YAML flow, not code; a block that ends with a
    plain expression needs `=>:`; `(f(x))` inside a list calls the result; infix inside call
    arguments needs its own parentheses. The table plugin's `table-row` arrived on main while
    this was built and shadowed the app's own `table-row`; the lint's shadow warning caught it.

## Scored against the readiness audit (v2)

| Audit item | Seen in Quirewell |
|---|---|
| Non-game apps | a complete notes app; the gaps are text input (#413, #505, #506) and fonts (#507), not layout |
| Speed on ysc | 12 ms a keystroke on a 1,000-line note, with the per-block layout cache |
| Saves and files | `user://` files, autosave and watching work on desktop and web; getting files out does not (#480) |
| Web export | WebGL2 works with notes in OPFS; non-code folders are dropped (#508) |
| Native plugins | easy to write, but only inside the engine (#489) |
| Tests | 24 checks; a recorded tour replays with its file answers |
