#!/usr/bin/env python3
"""python3 git-viewer/plugins/git/test_git.py: the plugin on repositories made here."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import git as plugin  # noqa: E402


class Git(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = os.path.realpath(self.tmp.name) + "/repo"
        os.makedirs(self.dir)
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        who = {f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "Ann"), ("EMAIL", "a@example.org"))}
        env = {"PATH": os.environ["PATH"], "HOME": self.tmp.name, "GIT_CONFIG_NOSYSTEM": "1", **who}
        return subprocess.run(["git", "-C", self.dir, *args], check=True, capture_output=True, text=True, env=env).stdout

    def put(self, title, **files):
        for name, text in files.items():
            Path(self.dir, name.replace("__", ".")).write_text(text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", title)
        return self.git("rev-parse", "HEAD").strip()

    def test_reads_a_history(self):
        a = self.put("one", x__txt="1\n2\n")
        self.git("checkout", "-q", "-b", "side")
        b = self.put("two\n\nwith words", y__txt="y\n")
        self.git("checkout", "-q", "main")
        c = self.put("three", x__txt="1\n3\n")
        self.git("merge", "-q", "--no-ff", "-m", "join", "side")
        at = {"dir": self.dir}
        opened = plugin.op_open(at)
        self.assertEqual((opened["branch"], sorted(r["name"] for r in opened["refs"])), ("main", ["main", "side"]))
        log = plugin.op_log(at)["items"]
        self.assertEqual([r[4] for r in log][0], "join")
        self.assertEqual(log[0][1], [c, b])
        self.assertEqual(plugin.op_files(at)["items"], [["x.txt", 4], ["y.txt", 2]])
        touched = {r[0]: t for r, t in zip(log, plugin.op_touches(at)["items"])}
        self.assertEqual((touched[a], touched[b], touched[c], touched[log[0][0]]), ([0], [1], [0], []))
        self.assertEqual(plugin.op_commit(at | {"hash": b})["body"], "two\n\nwith words")
        merged = plugin.op_commit(at | {"hash": log[0][0]})
        self.assertEqual([f["path"] for f in merged["files"]], ["y.txt"])
        lines = plugin.op_diff(at | {"hash": c, "path": "x.txt"})["lines"]
        self.assertEqual(lines, [["@", 1, 1, ""], [" ", 1, 1, "1"], ["-", 2, 2, "2"], ["+", 3, 2, "3"]])

    def test_odd_names(self):
        title = "a\u2028b\x0cc"
        h = self.put(title, **{"\x01e \u00e9*": "1\n", "plain": "2\n"})
        at = {"dir": self.dir}
        self.assertEqual([r[4] for r in plugin.op_log(at)["items"]], [title])
        files = [f[0] for f in plugin.op_files(at)["items"]]
        self.assertEqual(sorted(plugin.op_touches(at)["items"][0]), [0, 1])
        odd = next(f for f in files if f != "plain")
        self.assertEqual(plugin.op_diff(at | {"hash": h, "path": odd})["lines"][1], ["+", 0, 1, "1"])

    def test_runs_nothing_the_repository_names(self):
        ran = Path(self.tmp.name, "ran")
        h = self.put("one", x__txt="1\n", __gitattributes="*.txt diff=evil\n")
        for key in ("core.fsmonitor", "diff.external", "diff.evil.textconv", "diff.evil.command", "core.pager",
                    "gpg.program", "core.editor"):
            self.git("config", key, f"touch {ran}; true")
        self.git("config", "log.showSignature", "true")
        at = {"dir": self.dir}
        for op in ("open", "log", "files", "touches"):
            plugin.CALLS[op](at)
        plugin.op_commit(at | {"hash": h})
        self.assertEqual(len(plugin.op_diff(at | {"hash": h, "path": "x.txt"})["lines"]), 2)
        self.assertFalse(ran.exists())

    def test_refuses(self):
        self.put("one", x="1\n")
        for op, args in (("commit", {"hash": "--output=x"}), ("commit", {"hash": "HEAD"}), ("diff", {"hash": "0" * 40, "path": None})):
            with self.assertRaises(ValueError):
                plugin.CALLS[op]({"dir": self.dir} | args)
        for folder in (self.tmp.name, self.dir + "/none", 5):
            with self.assertRaises(ValueError):
                plugin.op_open({"dir": folder})

    def test_pages(self):
        items = [["x" * 1000] for _ in range(500)]
        got, start = [], 0
        while start is not None:
            page = plugin.page(items, start)
            got, start = got + page["items"], page["next"]
        self.assertEqual(got, items)


if __name__ == "__main__":
    unittest.main()
