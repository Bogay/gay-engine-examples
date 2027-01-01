# GAY Engine examples

Small, complete games built with [GAY Engine](https://github.com/Bogay/ysengine), used the way an
outside developer would: an installed `gay`, packages through `gay pkg`, and no
changes to the engine itself. Each game keeps a friction log of what was missing, broken or
unclear, and every gap becomes an issue in the engine repository.

## Which engine

The games follow the engine's main branch. When a gap a game worked around is fixed upstream,
the game switches to the engine's version and drops its own copy, so build `gay-engine` from
main (or the rev a game's README names, if newer):

```bash
cargo install --git https://github.com/Bogay/ysengine gay-engine --locked
```

The friction logs keep the gaps as they were found. Beside each `FRICTION.md`, `friction.yaml`
says what became of every gap: `open`, `solved`, `wont-do` or `not-a-gap`, with the engine's
issue or pull request and a line on how. The gallery's page for a game lists its open gaps from
it. Add a row when you add an entry to a log, and change a row's `state` when the engine
answers it; `gay script tools/friction_check.ys` says where the two files differ.

## Checks

`.github/workflows/ci.yml` checks the games and apps a pull request changes, on an engine built from
the engine's main: `gay test`, `gay lint` and a headless `gay shot`, or `gay-server lint` and `test`.
Gaugeloft is left out, as it needs an engine build of its own. The engine's nightly check runs the same
on every folder here. To run it yourself, from an engine checkout after `just build`:

```bash
gay script scripts/examples-check.ys --examples ../gay-engine-examples --only sprout,foundry
```

## Tools

`tools/*.ys` are command-line tools in YS, run from this folder with `gay script`
(the engine's docs/scripts.md): level and map writers, data makers, input recordings.

```bash
gay script tools/make_input.ys out/play.jsonl "30" "1 enter" "60 right"
gay script tools/ys_infix_check.ys nightglow/main.ys nightglow/src/*.ys
gay script --test tools/make_input.ys     # tools/make_input.test.yaml
gay script tools/friction_check.ys        # every friction.yaml against its FRICTION.md
```

A tool that makes a recording runs `tools/make_input.ys` with the `gay` on the PATH, or
`GE=path/to/gay`. The art and sound makers (`tools/*_art.py` and the like, Pillow and
numpy) are still Python.

## The gallery

`tools/gallery.ys` builds a web gallery of every game here: one page with a card per game (a
screenshot, what it tests, its friction log) that plays the chosen game's web export in place.

```bash
# with the gay and gay-server of an engine checkout (cargo build --release -p gay-engine -p gay-server),
# after its scripts/build-web.sh
export GE=../ysengine/target/release/gay
$GE script tools/gallery.ys                   # writes out/gallery
$GE server static out/gallery                 # open http://localhost:8787
```

A new game shows up by itself (any folder with a `main.ys`; gay-server apps, with an
`app.yaml`, are left out). Give it a `gallery.yaml` for its card:

```yaml
title: Sprout                 # the default is the config's title
genre: Platformer
blurb: One line on what the game is.
tests: One line on what part of the engine it tests.
controls: One line on the keys, shown above the game.
order: 1                      # place in the gallery (games without one go last, by name)
# packs: {to: game/booths, games: [sprout, foundry]}   # these games as packages beside the page,
                              # for a game that hosts them with host-open-pack (Stallrow)
# kind: app                  # an app, not a game: on the website's /apps/ page (--kind app)
                              # (kind: shader: a shader-* example, on /shaders/, --kind shader)
# online: relay              # its online mode uses the relay's lobby: on the website it is
                              # started with ?relay=<the relay in the site's /servers.json>
# servers: [gloamwell-hall]  # config `http: servers:` names the website runs: each one /servers.json
                              # has is passed as ?server.NAME=URL
shot:                         # the screenshot: `gay shot` after this input
  steps: ["30", "1 enter", "120 right"]    # tools/make_input.ys's steps, or
  # input: demos/play.jsonl                # a recording (ticks: N to stop earlier)
# hidden: true                # leave it out of the gallery
```

The games share one copy of the engine's files (about 14 MB) in `engine/`; each game's folder
holds only its page and `game/`.

The project website (ysengine's Website workflow) builds two of these: `--kind game --site`
at `/examples/` and `--kind app --site` at `/apps/`. `--site` writes the cards as `gallery.json`
in place of `index.html`: the site draws the pages with its own layout (a card per game, and a
page per game with its frame, **Open in studio** for all but `--ge` games, and its friction log). `--smoke`
takes Play away from a game whose screenshot run fails on that engine (with a note on its
card), `--no-repo-links` leaves out the GitHub links while this repo is private, and
`--ge gaugeloft=PATH` builds Gaugeloft with its own engine (`gaugeloft/native/build-engine.sh`).

`--artifact` writes the page without its `<html>`, `<head>` and `<body>` wrapper, for hosts such as
claude.ai artifacts that wrap a page in their own document.

## The shader gallery

The `shader-*` folders are one stylized shader each, for the website's `/shaders/` page
(`--kind shader --site`): its card also carries the shader's code (the top-level blocks of
`main.ys` that hold a `defshader`) and its `PROVENANCE.md`, which says where the technique
came from and under what licence. Each draws the same test scene with a slider per param from
`plugins/shader-stage`, a copy of `tools/shader-stage/`: change that copy, then run
`gay script tools/shader_stage.ys` to copy it into every shader (`--check` only compares).

Provenance rules: write from papers and published techniques where possible; port code only
when it is MIT or CC0, with its credit and licence; a shader without such a licence (most of
Shadertoy) is used only through a clean room, where one person (or agent) reads it and writes
a prose `SPEC.md` with no code, and another who never saw it implements from that spec.

What the shaders ran into in the engine (and their workarounds) is tracked in the engine's
issue #970, "Shader gallery gaps".

## License

The code is under the [MIT License](LICENSE). Assets that came from elsewhere keep their own
licences: each font's licence file (most are SIL Open Font License) sits next to it in the game's
`assets/`, Gearyard's `robot.glb` is CC0, Celmere's `shibu.glb` is made from VRoid's CC0 sample avatar "Sendagaya Shibu" and its `moves.glb` from Quaternius' CC0 Universal Animation Library (see its README). The rest of the art and sound is made by this repo's `tools/` scripts and falls under the
MIT License with the code.
