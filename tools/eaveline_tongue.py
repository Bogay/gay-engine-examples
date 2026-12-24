#!/usr/bin/env python3
"""Whether Eaveline's own texts (main.ys, src/ and what plugins draw themselves) and its translations agree.

    python3 tools/eaveline_tongue.py

Lists for each language the texts in the code that have no translation, and the translations whose English text is
nowhere in the game any more. What the tables of a culture say is checked by eaveline/tests/tongue.ys.
"""
import re
import sys
from pathlib import Path

import yaml

GAME = Path(__file__).resolve().parent.parent / "eaveline"
# What is no text for a player: how a copied town begins, and what lies in it.
NOT_SAID = {"Eaveline town ", "Archline town "}


def flat(table, before=""):
    for key, value in table.items():
        if isinstance(value, dict):
            yield from flat(value, f"{before}{key}.")
        else:
            yield f"{before}{key}"


def main():
    rules = [GAME / "main.ys", *GAME.glob("src/*.ys")]
    plugins = list(GAME.glob("plugins/*/*.ys"))
    code = {f: re.sub(r"^\s*#.*$", "", f.read_text(), flags=re.M) for f in rules + plugins}
    said = {text for f in code for text in re.findall(r'spoken\("([^"]+)"', code[f])}
    # A sentence, or a few words that begin like one.
    said |= {text for f in rules for text in re.findall(r'"([A-Z][a-z]* [^"]*)"', code[f])} - NOT_SAID
    everything = "\n".join(code.values())
    names = [d.parent.name for d in GAME.glob("plugins/*/lang")]
    wrong = 0
    for table in sorted(GAME.glob("lang/*.yaml")):
        if table.stem == "en":
            continue
        own = set(flat(yaml.safe_load(table.read_text())))
        for text in sorted(said - own):
            wrong += 1
            print(f"{table.stem} lacks: {text}")
        keys = {k for k in own if not k.startswith("lang.")}
        for name in names:
            its = GAME / "plugins" / name / "lang" / table.name
            keys |= {k.removeprefix(f"{name}.") for k in flat(yaml.safe_load(its.read_text()))} if its.exists() else set()
        for text in sorted(k for k in keys if k not in everything and k.replace("'", "''") not in everything):
            wrong += 1
            print(f"{table.stem} has what nobody says: {text}")
    print("the translations agree with the game" if not wrong else f"{wrong} to look at")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
