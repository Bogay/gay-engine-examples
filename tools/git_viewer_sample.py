#!/usr/bin/env python3
"""Make git-viewer's sample: a small made-up repository, as the git plugin reads it.

    python3 tools/git_viewer_sample.py git-viewer/data/sample.json [FOLDER]

The page in a browser, `gay shot` and the tests run no git, so they show this one.
FOLDER keeps the repository itself, to open it in the viewer (it must not exist yet).
"""
import json
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "git-viewer/plugins/git"))
import git as plugin  # noqa: E402

KINDS = {"src/ui": "js", "src/net": "rs", "src/map": "rs", "docs": "md", "tests": "py", "assets": "png",
         "tools": "py", "src/ui/icons": "png"}
PEOPLE = ["Mika", "Ines", "Taro", "Ola"]
WORK = ["login page", "map tiles", "offline mode", "快取搜尋結果", "dark theme", "sound effects", "save slots",
        "drag and drop", "tide clock", "printing", "深色主題", "faster start"]
WORDS = "tide lamp map route draw load store wave gate reed sort key page tile sound slot".split()


class Maker:
    def __init__(self, folder):
        self.dir, self.time, self.dice = folder, 1790000000, random.Random(4)
        self.git("init", "-q", "-b", "main")

    def git(self, *args, who="Mika"):
        self.time += self.dice.randint(4000, 40000)
        env = {"PATH": os.environ["PATH"], "HOME": self.dir, "GIT_CONFIG_NOSYSTEM": "1"}
        for role in ("AUTHOR", "COMMITTER"):
            env |= {f"GIT_{role}_NAME": who, f"GIT_{role}_EMAIL": f"{who.lower()}@example.org",
                    f"GIT_{role}_DATE": f"{self.time} +0800"}
        subprocess.run(["git", "-C", self.dir, *args], check=True, env=env, capture_output=True)

    def line(self, kind):
        a, b, c = (self.dice.choice(WORDS) for _ in range(3))
        return {"js": f"  {a}.{b}({c}, {self.dice.randint(1, 90)});", "rs": f"    let {a} = {b}.{c}()?;",
                "py": f"    {a} = {b}({c})", "md": f"The {a} keeps the {b} of each {c}.", "png": f"{a}{b}{c}"}[kind]

    def work(self, title, who, where=None, files=2):
        for _ in range(files):
            place = where or self.dice.choice(list(KINDS))
            kind = KINDS[place]
            path = Path(self.dir, place, f"{self.dice.choice(WORDS)}{self.dice.choice(['', '-old', '2'])}.{kind}")
            path.parent.mkdir(parents=True, exist_ok=True)
            lines = path.read_text().splitlines() if path.exists() else []
            for _ in range(self.dice.randint(2, 9)):
                if len(lines) > 4 and self.dice.random() < 0.3:
                    lines.pop(self.dice.randrange(len(lines)))
                lines.insert(self.dice.randint(0, len(lines)), self.line(kind))
            path.write_text("\n".join(lines) + "\n")
        self.git("add", "-A", who=who)
        self.git("commit", "-q", "-m", title, who=who)

    def merge(self, title, *branches, who="Mika"):
        self.git("merge", "--no-ff", "-m", title, *branches, who=who)

    def history(self):
        for i in range(6):
            self.work(f"Lay the ground, part {i + 1}", "Mika", files=4)
        waiting = []
        for i, name in enumerate(WORK):
            branch, who, where = f"feature/{name.replace(' ', '-')}", PEOPLE[i % 4], list(KINDS)[i % 8]
            self.git("checkout", "-q", "-b", branch, "main" if i % 4 else "HEAD~1")
            for k in range(self.dice.randint(2, 5)):
                self.work(f"{name}: step {k + 1}", who, where)
            if i in (4, 8):
                self.git("checkout", "-q", "-b", f"{branch}-try")
                self.work(f"{name}: another way", PEOPLE[(i + 1) % 4], where)
                self.git("checkout", "-q", branch)
                self.work(f"{name}: tests", who, "tests")
                self.merge("Take the other way", f"{branch}-try", who=who)
            waiting.append((name, branch))
            self.git("checkout", "-q", "main")
            if len(waiting) > 2:
                done, its = waiting.pop(0)
                self.merge(f"Merge: {done}", its)
            if i % 3 == 0:
                self.work("Fix a typo", PEOPLE[(i + 2) % 4], "docs", 1)
            if i == 6:
                self.git("tag", "v1.0")
        for arm, who, where in (("one", "Ines", "docs"), ("two", "Taro", "tools")):
            self.git("checkout", "-q", "-b", f"arm-{arm}", "main")
            self.work(f"A small thing, {arm}", who, where)
        self.git("checkout", "-q", "main")
        self.merge("Merge two at once", "arm-one", "arm-two")


def every(op, folder):
    page = op({"dir": folder})
    items = page["items"]
    while page["next"] is not None:
        page = op({"dir": folder, "from": page["next"]})
        items += page["items"]
    return {"items": items, "next": None, "total": len(items)}


def sample(folder):
    out = {"open": plugin.op_open({"dir": folder}) | {"top": "", "name": "tide-map"}}
    out |= {k: every(plugin.CALLS[k], folder) for k in ("log", "files", "touches")}
    out["commit"] = {c[0]: plugin.op_commit({"dir": folder, "hash": c[0]}) for c in out["log"]["items"]}
    out["diff"] = {h: {f["path"]: plugin.op_diff({"dir": folder, "hash": h, "path": f["path"]})["lines"]
                       for f in c["files"]} for h, c in out["commit"].items()}
    return out


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as tmp:
        folder = sys.argv[2] if len(sys.argv) == 3 else os.path.join(tmp, "tide-map")
        os.makedirs(folder)
        folder = os.path.abspath(folder)
        Maker(folder).history()
        text = json.dumps(sample(folder), ensure_ascii=False, separators=(",", ":"))
    Path(sys.argv[1]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[1]).write_text(text + "\n")
    print(f"{sys.argv[1]}: {len(text.encode()) // 1024} KB")


if __name__ == "__main__":
    main()
