#!/usr/bin/env python3
"""Write a big Tidecairn save, to time loading a world with many edits.

    python3 tools/tidecairn_bigsave.py OUT_DIR CHUNKS EDITS_PER_CHUNK [SEED] [--in-slot]

Writes OUT_DIR/main.json (the save slot) and tidecairn/user/world-SEED.json
(the edits): CHUNKS edited chunks in a square around the start, each with
EDITS_PER_CHUNK edits (blocks set to timber), the way the game saves them:
[cx cz [index block index block ...]]. With --in-slot the edits go in the slot
too, under "edits" (how the game first saved them; to measure that). Use it
with `gay-engine shot tidecairn --saves OUT_DIR ...`.
"""

import json
import math
import random
import sys
from pathlib import Path

CS, CH = 16, 32


def main(out, chunks, per, seed=42, in_slot=False):
    random.seed(1)
    side = math.ceil(math.sqrt(chunks))
    edits = []
    for n in range(chunks):
        cx, cz = n % side - side // 2, n // side - side // 2
        idx = random.sample(range(CS * CS * CH), per)
        flat = []
        for i in sorted(idx):
            flat += [i, 6]
        edits.append([cx, cz, flat])
    save = {"seed": seed, "pos": [8.5, 30, 8.5], "yaw": 0.6, "inv": [0] * 7, "lit": [], "t": 0}
    if in_slot:
        save["edits"] = edits
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "main.json").write_text(json.dumps(save))
    world = Path(__file__).resolve().parent.parent / "tidecairn" / "user" / f"world-{seed}.json"
    world.parent.mkdir(exist_ok=True)
    world.write_text(json.dumps(edits))
    print(f"{world}: {world.stat().st_size / 1e6:.1f} MB, {chunks * per} edits")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--in-slot"]
    main(args[0], int(args[1]), int(args[2]), *(int(a) for a in args[3:4]), in_slot="--in-slot" in sys.argv)
