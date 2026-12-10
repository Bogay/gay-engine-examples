#!/usr/bin/env python3
"""Build the web gallery: every example's web export, screenshot and friction log in one folder.

    python3 tools/gallery.py [--out out/gallery] [--only sprout,foundry] [--no-shots] [--standalone]
                             [--kind game|app] [--site] [--smoke] [--no-repo-links]
                             [--ge gaugeloft=path/to/gay-engine]

A game is any folder here with a main.ys (folders with an app.yaml are gay-server apps
and are skipped). Its card comes from the folder's gallery.yaml (see README.md); a game
without one still gets a card, named from its config's title. `hidden: true` leaves a
game out.

It runs `gay-engine bundle <game> --web` for each game, so the engine has to find its
wasm packages: run it with the `gay-engine` of an engine checkout after
`scripts/build-web.sh` (GE=path/to/ysengine/target/release/gay-engine), as
`bundle --web` says. Screenshots come from `gay-engine shot` (lavapipe is fine).

Every export holds the same engine files (about 14 MB), so the gallery keeps one copy in
engine/ and each game in games/<name>/ holds only its index.html and game/ (the page's
`ysweb-game` meta points there). A game whose engine files differ (built by another
engine) keeps its whole export. --standalone keeps every export whole.

Serve the folder with any static server (python3 -m http.server -d out/gallery) and
open index.html. --artifact writes the page as a fragment, for claude.ai artifacts.

For the project website (ysengine's Website workflow puts the games at /examples/ and the
apps at /apps/): --kind picks games or apps (gallery.yaml `kind: app`; games by default),
--site adds the site's nav and links between the two, --smoke marks a game whose
screenshot run fails as not playable on this engine (its card stays, without Play), and
--no-repo-links leaves out the links to this repo on GitHub (for while it is private).
--ge NAME=PATH builds one game with another gay-engine (Gaugeloft needs its own, with its
native plugin); its export then keeps its own engine files.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import make_input  # noqa: E402

GE = os.environ.get("GE", "gay-engine")
REPO_URL = "https://github.com/Bogay/gay-engine-examples"


def games(only, kind=None):
    for d in sorted(ROOT.iterdir()):
        if not (d / "main.ys").is_file() or (d / "app.yaml").is_file():
            continue
        if only and d.name not in only:
            continue
        meta = {}
        if (d / "gallery.yaml").is_file():
            meta = yaml.safe_load((d / "gallery.yaml").read_text()) or {}
        if meta.get("hidden"):
            continue
        if kind and meta.get("kind", "game") != kind:
            continue
        if "title" not in meta:
            m = re.search(r"^\s+title:\s*(.+)$", (d / "main.ys").read_text(), re.M)
            meta["title"] = m.group(1).strip().strip("'\"") if m else d.name.title()
        meta["name"] = d.name
        yield d, meta


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, **kw)


def shot(d, meta, out_png, ge=GE):
    """A screenshot after the input in gallery.yaml's `shot` (steps, or a recording)."""
    spec = meta.get("shot") or {}
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [ge, "shot", str(d), "--out", str(out_png), "--saves", str(Path(tmp) / "saves")]
        ticks = spec.get("ticks")
        if spec.get("steps"):
            rec = Path(tmp) / "input.jsonl"
            make_input.main(str(rec), [str(s) for s in spec["steps"]])
            cmd += ["--input", str(rec)]
            ticks = ticks or sum(1 for _ in open(rec)) - 1
        elif spec.get("input"):
            rec = d / spec["input"]
            cmd += ["--input", str(rec)]
            ticks = ticks or sum(1 for line in open(rec) if '"tick"' in line)
        cmd += ["--ticks", str(ticks or 60)]
        r = run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out_png.is_file():
        print(f"  {d.name}: no screenshot\n{r.stderr[-2000:]}", file=sys.stderr)
        return False
    return True


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


# The files of an export that name the game, kept in its own folder.
OWN = ("index.html", "README.txt")


def engine_files(export):
    """Every file of an export outside game/ and the game's own pages, by relative path."""
    out = {}
    for p in sorted(export.rglob("*")):
        rel = p.relative_to(export).as_posix()
        if p.is_file() and rel not in OWN and not rel.startswith("game/"):
            out[rel] = digest(p)
    return out


def share_engine(export, dest, engine_dir, shared):
    """Move an export's game into dest, with its page loading the engine from engine_dir.

    Returns False (and leaves the export whole) when its engine files differ from the
    shared copy."""
    files = engine_files(export)
    if not shared:
        engine_dir.mkdir(parents=True)
        for rel in files:
            (engine_dir / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(export / rel, engine_dir / rel)
        shared.update(files)
    elif files != shared:
        return False
    page = (export / "index.html").read_text()
    up = os.path.relpath(engine_dir, dest).replace(os.sep, "/")
    # play.js reads ysweb-game relative to the engine's root (its own folder).
    game_from_engine = os.path.relpath(dest / "game", engine_dir).replace(os.sep, "/") + "/"
    page = page.replace('<meta name="ysweb-game" content="game/">',
                        f'<meta name="ysweb-game" content="{game_from_engine}">', 1)
    page = page.replace('src="play.js"', f'src="{up}/play.js"', 1)
    if f'src="{up}/play.js"' not in page or game_from_engine not in page:
        raise SystemExit(f"{export}/index.html: the player page changed; update tools/gallery.py")
    dest.mkdir(parents=True)
    (dest / "index.html").write_text(page)
    shutil.move(str(export / "game"), str(dest / "game"))
    if (export / "README.txt").is_file():
        shutil.copy2(export / "README.txt", dest / "README.txt")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(ROOT / "out" / "gallery"))
    ap.add_argument("--only", default="", help="comma-separated game folders")
    ap.add_argument("--no-shots", action="store_true", help="keep the screenshots already in --out")
    ap.add_argument("--standalone", action="store_true", help="keep each export whole")
    ap.add_argument("--artifact", action="store_true",
                    help="write index.html as a fragment (no <html>/<head>/<body>), for hosts such as claude.ai "
                         "artifacts that wrap the page in their own document")
    ap.add_argument("--kind", choices=("game", "app"), help="only games, or only apps (gallery.yaml kind: app)")
    ap.add_argument("--site", action="store_true",
                    help="for the project website: its nav, and links between /examples/ and /apps/")
    ap.add_argument("--smoke", action="store_true",
                    help="a game whose screenshot run fails gets no Play button and a note")
    ap.add_argument("--no-repo-links", action="store_true", help="no links to this repo on GitHub")
    ap.add_argument("--ge", action="append", default=[], metavar="NAME=PATH",
                    help="build this game with another gay-engine")
    a = ap.parse_args()
    if a.artifact and a.site:
        ap.error("--artifact and --site don't go together")
    ges = {}
    for spec in a.ge:
        name, sep, path = spec.partition("=")
        if not sep or not name or not path:
            ap.error(f"--ge {spec!r}: give NAME=PATH")
        # A path is resolved here: its bundle runs from another folder.
        ges[name] = str(Path(path).resolve()) if os.sep in path else path
    out = Path(a.out).resolve()
    only = set(filter(None, a.only.split(",")))

    old_shots = {}
    if a.no_shots and (out / "shots").is_dir():
        old_shots = {p.name: p.read_bytes() for p in (out / "shots").iterdir()}
    if out.exists():
        shutil.rmtree(out)
    (out / "games").mkdir(parents=True)
    (out / "shots").mkdir()
    (out / "friction").mkdir()
    shared = {}
    cards, failed, broken = [], [], []
    for d, meta in games(only, a.kind):
        name = d.name
        ge = ges.get(name, GE)
        print(f"== {name}", flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            export = Path(tmp) / name
            # bundle looks for web/engine/pkg in the working folder first, then beside
            # its own binary: run another engine from a folder with no web/, so it
            # takes its own wasm module, not the one of the engine checkout we're in.
            r = run([ge, "bundle", str(d), "--web", "--out", str(export)], cwd=tmp if name in ges else None)
            if r.returncode != 0:
                failed.append(name)
                continue
            dest = out / "games" / name
            # A game on another engine (--ge) never becomes the shared copy: the
            # rest would all differ from it (Gaugeloft sorts first among the apps).
            if a.standalone or name in ges or not share_engine(export, dest, out / "engine", shared):
                if name in ges:
                    print(f"  {name}: built with its own engine; kept whole")
                elif not a.standalone:
                    print(f"  {name}: its engine files differ from the shared ones; kept whole")
                shutil.copytree(export, dest)
        card = {k: meta.get(k) for k in ("name", "title", "genre", "blurb", "tests", "controls", "online", "servers")}
        card["order"] = meta.get("order", 1000)
        card["play"] = f"games/{name}/"
        if not a.no_repo_links:
            card["source"] = f"{REPO_URL}/tree/main/{name}"
        png = out / "shots" / f"{name}.png"
        if a.no_shots:
            if f"{name}.png" in old_shots:
                png.write_bytes(old_shots[f"{name}.png"])
        elif not shot(d, meta, png, ge) and a.smoke:
            card["broken"] = True
            broken.append(name)
        if png.is_file():
            card["shot"] = f"shots/{name}.png"
        if (d / "FRICTION.md").is_file():
            shutil.copy2(d / "FRICTION.md", out / "friction" / f"{name}.md")
            card["friction"] = f"friction/{name}.md"
            if not a.no_repo_links:
                card["friction_url"] = f"{REPO_URL}/blob/main/{name}/FRICTION.md"
        cards.append(card)

    cards.sort(key=lambda c: (c["order"], c["name"]))
    engine = run([GE, "--version"], capture_output=True, text=True).stdout.strip()
    page = (HERE / "gallery.html").read_text()
    rev = run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    data = json.dumps({"games": cards, "engine": engine, "examples": rev or None,
                       "kind": a.kind or "game", "site": a.site}, indent=1).replace("</", "<\\/")
    page = page.replace("/*GALLERY*/null", data, 1)
    if a.artifact:
        page = re.sub(r"(?im)^(<!doctype html>|</?html[^>]*>|</?head>|</?body>|<meta (charset|name=\"viewport\")[^>]*>)\n", "", page)
    (out / "index.html").write_text(page)
    size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    print(f"\n{len(cards)} {'apps' if a.kind == 'app' else 'games'} in {out} ({size / 1e6:.1f} MB)"
          + (f"; failed to export: {', '.join(failed)}" if failed else "")
          + (f"; no Play (didn't start headless): {', '.join(broken)}" if broken else ""))
    print(f"serve it: python3 -m http.server -d {out} 8000")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
