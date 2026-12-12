# Mossmere's website: friction log

What building a small game website showed about gay-server, used as an outside developer
would. Engine main c6fb48e, with the markdown, template and html packages, content and
static folders, `gay-server export` (#604, #583, #585, #587, #607, #609). Same machine as
the games: Linux x86_64 cloud container, 4 cores.

## Numbers

| What | Measured |
|---|---|
| Size | 110 lines of YS, 10 templates (133 lines), 43 lines of CSS, a 44-line site.yaml and three posts |
| Export | 9 pages and 4 static files in 0.12 s, 232 KB (the screenshots are 175 KB of it) |
| A page, served | about 1.6 ms for `/press` from `gay-server run` (curl on the same machine) |
| Tests | 12, with a real database (`--db`), in under a second |

## What worked well

- **The whole site is data and templates.** A post is a Markdown file with front matter,
  the press kit is one YAML file, and adding either is a file and nothing else. md-page's
  summary (the first paragraph) made the devlog index and the feed with no extra field.
- **Export just worked.** `export-paths()` lists the pages, the crawler found the
  stylesheet, the screenshots and the feed, and a broken link in the credits (a YAML
  slip, below) came out as `broken: ... (linked from /press): 404` with exit code 1.
- **One app, both ways.** `gay-server dev` serves the same pages that export writes, so
  the guestbook could live next to the static pages. Loading its notes with `hx-get` on
  load means the exported page degrades to "the notes are on the server" with no special
  case in the code.
- **htmx needed no JavaScript of our own.** The form, the list, the error line and the
  no-JS fallback are about 30 lines, copied in spirit from `examples/server/htmx-todo`.

## Friction

1. **Lint doesn't know server apps** (medium)
   ([#640](https://github.com/Bogay/ysengine/issues/640)). `gay-engine lint mossmere-site`
   gives 29 false errors (`html`, `redirect`, `content-file`... are unknown names), and
   gay-server has no lint of its own. Two mistakes then showed up only when the app
   loaded. A top-level value called a defn defined below it ("unknown symbol:
   file-stem"). `page: "post" ...` is a YAML pair whose value starts with a quoted string
   ("did not find expected key"). Workaround: `gay-server export`/`test` as the check.
   *Fixed in ysengine #679 (0.4): `gay-server lint mossmere-site` knows the server's
   names (and `gay-engine lint` points to it). It found one thing: the guestbook's `sign`
   handler shadowed the prelude's `sign`, now `sign-book`. 0 errors, 0 warnings.*
2. **A comma in a YAML flow list** (low, YS/YAML): `[Art, sounds and code, ...]` is four
   items, not three. The template then made a link out of the wrong field, and only
   export's broken-link check caught it. Quoting fixed it.
3. **A feed wants absolute URLs** (low). Atom ids should be absolute, and the export
   doesn't know the site's address (no `--base-url`). Workaround: `tag:` ids and relative
   links, which feed readers accept.
4. **htmx's 4xx answers don't swap** (low, htmx itself). An error line answered with
   422 stays invisible, because htmx 2 doesn't swap error answers by default.
   `examples/server/htmx-todo` already answers htmx with 200 plus `HX-Retarget`, and so does this.
   Plain posts still get the 422.
