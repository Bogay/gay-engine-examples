#!/usr/bin/env python3
"""Reads a git repository for the viewer: one JSON object per line, in and out.

Only reading commands run, and nothing the repository's own config names
(hooks, fsmonitor, external diffs, text filters) is started. Lists come in
pages, {"items": [...], "next": n or null}, as an answer is at most 256 KB.
It needs git 2.31 (--diff-merges).
"""
import json
import os
import re
import subprocess
import sys

MOST = 6000  # commits read
MORE = 1000  # of HEAD, when it is older than those
PAGE = 180_000  # bytes of a page
SAFE = ["-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-c", "core.quotepath=off",
        "-c", "log.showSignature=false", "-c", "protocol.allow=never"]
ENV = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "GIT_NO_LAZY_FETCH": "1",
       # No protocol, so nothing is fetched: this wins over the repository's protocol.*.allow,
       # and gits before 2.45 don't know GIT_NO_LAZY_FETCH.
       "GIT_ALLOW_PROTOCOL": "",
       "GIT_PAGER": "cat", "LC_ALL": "C.UTF-8"}
# A diff inside a submodule would be a git of its own, without these.
PLAIN = ["--no-ext-diff", "--no-textconv", "--no-color", "--submodule=short"]
GAME = os.environ.get("GAY_GAME_DIR", ".")
seen = {}  # (kind, top, heads) -> a whole list, so that a page isn't a new git


def git(top, *args):
    r = subprocess.run(["git", "--no-pager", *SAFE, "-C", top, *args], capture_output=True, timeout=28,
                       env=ENV, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        lines = r.stderr.decode("utf-8", "replace").strip().splitlines()
        raise ValueError((lines or ["git failed"])[0][:300])
    return r.stdout.decode("utf-8", "replace")


def top_of(args):
    where = args.get("dir") or GAME
    if not isinstance(where, str) or "\0" in where:
        raise ValueError("dir is a folder's path")
    where = os.path.join(GAME, os.path.expanduser(where))
    if not os.path.isdir(where):
        raise ValueError(f"there is no folder {where}")
    if git(where, "rev-parse", "--is-bare-repository").strip() == "true":
        return where
    return git(where, "rev-parse", "--show-toplevel").rstrip("\n")


def hash_of(args):
    h = args.get("hash")
    if not isinstance(h, str) or not re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", h):
        raise ValueError("hash is a commit's whole hash")
    return h


def page(items, start):
    out, size, i = [], 0, start if isinstance(start, int) and start >= 0 else 0
    while i < len(items):
        size += len(json.dumps(items[i])) + 1
        if size > PAGE and out:
            return {"items": out, "next": i, "total": len(items)}
        out.append(items[i])
        i += 1
    return {"items": out, "next": None, "total": len(items)}


def kept(kind, top, make):
    key = (kind, top, git(top, "for-each-ref", "--format=%(objectname)"), git(top, "rev-parse", "HEAD"))
    if key not in seen:
        for old in [k for k in seen if k[:2] == key[:2]]:
            del seen[old]
        seen[key] = make()
    return seen[key]


def logged(top, *how):
    """git log of the newest commits, and of HEAD's own when it is older than all of them."""
    text = git(top, "log", "--topo-order", f"--max-count={MOST}", *how, "HEAD", "--branches", "--remotes", "--tags")
    if git(top, "rev-parse", "HEAD").strip() not in text:
        text += git(top, "log", "--topo-order", f"--max-count={MORE}", *how, "HEAD")
    return text


def op_open(args):
    top = top_of(args)
    try:
        head = git(top, "rev-parse", "--verify", "HEAD").strip()
    except ValueError:
        raise ValueError("this repository has no commit yet")
    refs = []
    for line in git(top, "for-each-ref", "--count=2000", "--format=%(refname)%00%(objectname)%00%(*objectname)",
                    "refs/heads", "refs/remotes", "refs/tags").split("\n")[:-1]:
        name, h, peeled = line.split("\0")
        _, kind, short = name.split("/", 2)
        if not short.endswith("/HEAD"):
            refs.append({"kind": kind, "name": short, "hash": peeled or h})
    branch = git(top, "rev-parse", "--abbrev-ref", "HEAD").strip()
    return {"top": top, "name": os.path.basename(top), "head": head,
            "branch": None if branch == "HEAD" else branch, "refs": page(refs[:1500], 0)["items"]}


def op_log(args):
    top = top_of(args)

    def make():
        out = []
        for line in logged(top, "--format=%H%x00%P%x00%an%x00%cs%x00%s").split("\n")[:-1]:
            h, parents, who, at, title = line.split("\0", 4)
            out.append([h, parents.split()[:60], who[:60], at, title[:140]])
        return out
    return page(kept("log", top, make), args.get("from"))


def files(top):
    out = []
    for row in git(top, "ls-tree", "-r", "-l", "-z", "HEAD").split("\0"):
        if row:
            meta, path = row.split("\t", 1)
            size = meta.split()[3]
            out.append([path, int(size) if size.isdigit() else 0])
    return out


def op_files(args):
    top = top_of(args)
    return page(kept("files", top, lambda: files(top)), args.get("from"))


def op_touches(args):
    top = top_of(args)

    def make():
        place = {f[0]: i for i, f in enumerate(kept("files", top, lambda: files(top)))}
        out = []
        for word in logged(top, "--no-renames", "--name-only", "-z", *PLAIN, "--format=%x01%H").split("\0"):
            word = word.lstrip("\n")
            if re.fullmatch(r"\x01[0-9a-f]{40,64}", word):
                out.append([])
            elif word in place and len(out[-1]) < 400:
                out[-1].append(place[word])
        return out
    return page(kept("touches", top, make), args.get("from"))


def op_commit(args):
    top, h = top_of(args), hash_of(args)
    who, at, body = git(top, "show", "-s", "--date=format:%Y-%m-%d %H:%M", "--format=%an%x00%cd%x00%B", h).split("\0", 2)
    rows, changed = git(top, "show", "--format=", "--diff-merges=first-parent", "--no-renames", "--numstat", "-z",
                        *PLAIN, h).split("\0"), []
    for row in rows:
        if row.count("\t") >= 2:
            a, d, path = row.lstrip("\n").split("\t", 2)
            changed.append({"path": path, "add": -1 if a == "-" else int(a), "del": -1 if d == "-" else int(d)})
    return {"hash": h, "who": who, "at": at, "body": body.strip()[:4000], "count": len(changed),
            "add": sum(max(0, c["add"]) for c in changed), "del": sum(max(0, c["del"]) for c in changed),
            "files": page(changed[:800], 0)["items"]}


def op_diff(args):
    top, h, path = top_of(args), hash_of(args), args.get("path")
    if not isinstance(path, str) or "\0" in path:
        raise ValueError("path is a file's")
    text = git(top, "--literal-pathspecs", "show", "--format=", "--diff-merges=first-parent", "--no-renames", "-U3",
               *PLAIN, h, "--", path)
    out, old, new, on = [], 0, 0, False
    for line in text.split("\n"):
        line = line.rstrip("\r")
        m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@ ?(.*)", line)
        if m:
            old, new, on = int(m[1]), int(m[2]), True
            out.append(["@", old, new, m[3][:200]])
        elif on and line[:1] in ("+", "-", " "):
            out.append([line[0], old, new, line[1:301].expandtabs(4)])
            old += line[0] != "+"
            new += line[0] != "-"
        elif line.startswith("Binary files"):
            out.append(["@", 0, 0, "a binary file"])
        if len(out) >= 1200:
            out.append(["@", 0, 0, "and more, not shown"])
            break
    return {"hash": h, "path": path, "lines": page(out, 0)["items"]}


CALLS = {"open": op_open, "log": op_log, "files": op_files, "touches": op_touches, "commit": op_commit,
         "diff": op_diff}


def main():
    for raw in sys.stdin:
        try:
            msg = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(msg, dict) or "call" not in msg:
            continue
        try:
            args = msg.get("args") or {}
            if msg["call"] not in CALLS or not isinstance(args, dict):
                raise ValueError(f"git has no call {msg['call']}")
            reply = {"n": msg.get("n"), "ok": True, "value": CALLS[msg["call"]](args)}
        except subprocess.TimeoutExpired:
            reply = {"n": msg.get("n"), "ok": False, "error": "git took too long"}
        except (ValueError, OSError) as e:
            reply = {"n": msg.get("n"), "ok": False, "error": str(e)}
        sys.stdout.write(json.dumps(reply) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
