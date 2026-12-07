# Mossmere's website

The website a small game would have, built with GAY Engine's server, `gay-server`, for
[Mossmere](../mossmere/). It has four parts:

- a **devlog** from Markdown posts;
- a **press kit** from one YAML file;
- an **Atom feed**;
- a **guestbook**.

It runs as a server, and `gay-server export` also writes it as static files that any
static host can serve. Only the guestbook needs the server.

```bash
gay-server dev mossmere-site              # http://127.0.0.1:8791, reloads on save
gay-server export mossmere-site           # the site as files, in mossmere-site/dist/site
gay-server test mossmere-site --db        # 13 checks
gay-server lint mossmere-site             # 0 errors, 0 warnings
python3 tools/mossmere_site_shots.py      # retake the screenshots (GE=path/to/gay-engine)
```

| Page | From |
|---|---|
| `/` | the night screenshot, the pitch and the three newest posts |
| `/devlog/`, `/devlog/<name>` | `content/posts/<name>.md`: front matter (`title`, `date`, `shot`), then Markdown |
| `/press` | `content/site.yaml`: facts, features, screenshots, the crop table, credits |
| `/feed.xml` | the posts as Atom, from the `content/views/feed.xml` template |
| `/guestbook` | a form and a list that htmx fills from `/guestbook/notes` |

## What it uses

- **`md-page`** (the markdown package) turns each post into HTML, a title, a summary
  (the first paragraph) and an outline. Its front matter goes through `yaml/load`. With
  `{"md-links" ""}`, a link to `the-people.md` becomes `the-people`. That works both on
  GitHub and on the site.
- **Templates** (the html package, built on template): `content/views/*.html` with a
  layout and blocks, parsed once at load. The feed is the same template language with an
  XML escaper, so the posts' titles and summaries are escaped in it too.
- **`content:` and `static:`** in app.yaml. Posts, views and site.yaml are read when the
  app loads. `public/` (the stylesheet and the screenshots) is served before the routes,
  with ETags.
- **`gay-server export`** requests every page in `export-paths()` and follows their links.
  It writes `index.html`, `devlog/index.html`, `devlog/night-lights.html`, `feed.xml`, `404.html` and the
  rest, in about 0.1 s. The guestbook page is exported too. Its notes are loaded with
  `hx-get` on load, which export doesn't follow, so a static copy shows the form and
  a line saying that the notes come from the live server.
- **htmx and SQL** for the guestbook. A note posts with `hx-post`, and the answer is
  one escaped `<li>` that htmx puts at the top. An empty note answers into `#error`
  instead (`htmx-retarget`, `htmx-reswap`). Without JavaScript, the form posts and
  redirects back. Notes live in SQLite (`migrations/001-guestbook.sql`).

The screenshots are real ones: `tools/mossmere_site_shots.py` runs `gay-engine shot
mossmere` on three recordings (a morning, 10:37 pm, and the game in Chinese) and scales
them up 2x.
