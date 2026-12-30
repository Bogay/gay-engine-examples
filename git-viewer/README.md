# Git viewer

A tool made with the engine, not a game. It reads a git repository on your machine and shows its
log with the branch graph, its files as packed circles, what each commit changed, and a replay of
its history. It never writes to the repository.

```bash
gay run git-viewer --param dir=PATH/TO/A/REPOSITORY
```

It needs `git` 2.31 or newer and `python3`. Without `dir` it opens the last repository again. In a browser, and
in `gay shot`, no program can run, so it shows a small made-up repository from
`data/sample.json`.

| Key | Does |
|---|---|
| up, down, page-up, page-down, home, end, wheel, click | goes along the log |
| left, right, or a click on a file or its circle | picks one of the commit's files |
| F | folds merged branches into their merge |
| B | shows only what this branch has, or all branches |
| space | plays the history; a click on the line under it goes there |
| O | opens another repository |

## How it works

- `plugins/git/` is a source plugin: `git.py` runs beside the viewer and answers with JSON lines.
  An answer may be 256 KB, so the log, the files and what each commit touched come in pages.
- `src/10-load.ys` asks for those one after the other, and keeps an answer only when it belongs to
  the repository and the commit on screen.
- `src/20-lanes.ys` gives each commit a row and each branch a lane; `src/30-pack.ys` packs the
  circles. `src/40-play.ys` has the keys and the replay, and the last three files draw.
- `git.py` runs only commands that read. A repository's own settings can name programs, so it
  turns off hooks, the file system monitor, external diffs, text filters, diffs inside submodules
  and every fetch, and it takes a commit only as a full hash.

The look is a transport map. The straight lanes follow pvigier's article on
[commit graph drawing](https://pvigier.github.io/2019/05/06/commit-graph-drawing-algorithms.html),
the folding follows [Githru](https://arxiv.org/abs/2009.03115), and the circles follow GitHub
Next's [repo visualization](https://githubnext.com/projects/repo-visualization/). No code is
taken from them.

## Limits

- It reads the newest 6,000 commits, with 1,000 more of the checked out one when that is older, and shows up to 400 files of a commit on the map.
- A merge is compared with its first parent.
- It has no search, no blame and no uncommitted changes.
- It has run on Linux only.

## Tests

```bash
gay test git-viewer                              # the graph, the circles, loading, the keys
python3 git-viewer/plugins/git/test_git.py       # git.py on repositories the test makes
python3 tools/git_viewer_sample.py git-viewer/data/sample.json     # makes the sample again
```

`test_git.py` first sets off each trap with a plain git. It skips the test when that git is a wrapper
that drops such settings, so run it where `git` is git itself (a `python:3.12-bookworm` container has
one).

`gay run git-viewer --record out/v.jsonl` keeps git's answers in the recording, so
`gay shot git-viewer --input out/v.jsonl` draws your own repository.

The fonts are Outfit and JetBrains Mono, with their licences beside them in `assets/`.
