#!/usr/bin/env python3
"""Do Eaveline's rules still name no culture? Looks through eaveline/src for the names of the folders in eaveline/plugins.

    python3 tools/eaveline_names.py

plugins/town, the shader parts that all share, is the one that src/ may name. Comments may
name any. Prints each line that shouldn't, and the exit code is 1 when there is one.
"""
import re
import sys
from pathlib import Path

GAME = Path(__file__).parent.parent / "eaveline"
cultures = sorted(p.name for p in (GAME / "plugins").iterdir() if p.is_dir() and p.name != "town")
if not cultures:
    sys.exit("no culture in eaveline/plugins")
named = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(cultures))
bad = [f"{path.relative_to(GAME.parent)}:{n}: {line.strip()}"
       for path in sorted((GAME / "src").glob("**/*.ys"))
       for n, line in enumerate(path.read_text().splitlines(), 1)
       if named.search(re.sub(r"(^|\s)#(?![0-9a-f]{6}\").*", "", line))]
print("\n".join(bad) or f"eaveline/src names none of: {', '.join(cultures)}")
sys.exit(bool(bad))
