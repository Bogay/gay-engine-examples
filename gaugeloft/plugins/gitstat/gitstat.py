#!/usr/bin/env python3
"""The gitstat source: one JSON object per line on stdin and stdout.

  {"n": 1, "call": "status", "args": {"dir": "."}}
      -> {"n": 1, "ok": true, "value": {"repo": "gay-engine-examples",
          "branch": "main", "upstream": "origin/main", "ahead": 0, "behind": 2,
          "changed": 3, "untracked": 1,
          "head": {"sha": "1a2b3c4", "title": "...", "at": 1764800000}}}

dir is relative to the game's folder ($GAY_GAME_DIR) and must be inside it;
git finds the checkout it is in. It only reads: git status and git log.
"""
import json
import os
import subprocess
import sys

GAME = os.path.realpath(os.environ.get("GAY_GAME_DIR", "."))


def git(where, *args):
    r = subprocess.run(["git", "-C", where, *args], capture_output=True, text=True, timeout=20)
    if r.returncode != 0:
        raise ValueError((r.stderr.strip().splitlines() or ["git failed"])[-1])
    return r.stdout


def where_of(args):
    name = args.get("dir", ".") if isinstance(args, dict) else "." if args is None else None
    if not isinstance(name, str):
        raise ValueError("args wants a dir, like {dir: .}")
    p = os.path.realpath(os.path.join(GAME, name))
    if os.path.commonpath([p, GAME]) != GAME:
        raise ValueError(f"{name} is outside the game's folder")
    return p


def status(args):
    where = where_of(args)
    try:
        top = git(where, "rev-parse", "--show-toplevel").strip()
    except ValueError:
        raise ValueError("not in a git checkout")
    out = {"repo": os.path.basename(top), "branch": None, "upstream": None,
           "ahead": 0, "behind": 0, "changed": 0, "untracked": 0, "head": None}
    for line in git(where, "status", "--porcelain=v2", "--branch").splitlines():
        if line.startswith("# branch.head "):
            b = line.split(" ", 2)[2]
            out["branch"] = None if b == "(detached)" else b
        elif line.startswith("# branch.upstream "):
            out["upstream"] = line.split(" ", 2)[2]
        elif line.startswith("# branch.ab "):
            a, b = line.split(" ")[2:4]
            out["ahead"], out["behind"] = int(a), -int(b)
        elif line.startswith("? "):
            out["untracked"] += 1
        elif line[:2] in ("1 ", "2 ", "u "):
            out["changed"] += 1
    try:
        sha, title, at = git(where, "log", "-1", "--format=%h%x00%s%x00%ct").rstrip("\n").split("\0")
        out["head"] = {"sha": sha, "title": title, "at": int(at)}
    except ValueError:
        pass  # no commits yet
    return out


CALLS = {"status": status}


def main():
    for raw in sys.stdin:
        try:
            msg = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(msg, dict) or "call" not in msg:
            continue  # gitstat has no streams
        n = msg.get("n")
        try:
            f = CALLS.get(msg["call"])
            if not f:
                raise ValueError(f"gitstat has no call {msg['call']} (it has status)")
            reply = {"n": n, "ok": True, "value": f(msg.get("args"))}
        except (ValueError, OSError, subprocess.TimeoutExpired) as e:
            reply = {"n": n, "ok": False, "error": str(e)}
        sys.stdout.write(json.dumps(reply) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
