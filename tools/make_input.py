#!/usr/bin/env python3
"""Write an input recording for `gay-engine shot --input` / `replay` / `movie`.

Use tools/make_input.ys (`gay-engine script tools/make_input.ys ...`); this copy
stays only for gallery.py and sprout_bot.py, which import it, until they move to YS.

    python3 tools/make_input.py OUT.jsonl "30" "1 enter" "60 right" "20 right+space" ...
    python3 tools/make_input.py --rate 120 OUT.jsonl ...   (a game with tick-rate 120)

Each argument is "TICKS [key+key...] [@X,Y] [wheel=N]": hold those keys for
that many ticks (no keys: idle), with the mouse at X,Y (canvas pixels; it
stays where it was last put). mouse-left / mouse-right are keys too. A key held in a step that wasn't held in the step before is
pressed on its first tick; one held before and not now is released.
"""

import json
import sys

DT = 1 / 60


def main(out, steps, seed=1, dt=DT):
    lines = [json.dumps({"seed": seed})]
    tick = 0
    prev = set()
    mx, my = 0, 0
    for step in steps:
        parts = step.split()
        n = int(parts[0])
        keys = set()
        wheel = 0
        for p in parts[1:]:
            if p.startswith("@"):
                mx, my = (float(v) for v in p[1:].split(","))
            elif p.startswith("wheel="):
                wheel = float(p[6:])
            else:
                keys = set(p.split("+"))
        for i in range(n):
            pressed = (keys - prev) if i == 0 else set()
            released = (prev - keys) if i == 0 else set()
            lines.append(json.dumps({
                "dt": dt, "tick": tick,
                "keys": {k: True for k in sorted(keys)},
                "pressed": {k: True for k in sorted(pressed)},
                "released": {k: True for k in sorted(released)},
                "mouse": {"x": mx, "y": my, "down": "mouse-left" in keys,
                          "pressed": "mouse-left" in pressed, "released": "mouse-left" in released,
                          "wheel": wheel if i == 0 else 0, "wheel-x": 0},
            }))
            tick += 1
            prev = keys
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    args = sys.argv[1:]
    rate = 60
    if args and args[0] == "--rate":
        rate = float(args[1])
        args = args[2:]
    main(args[0], args[1:], dt=1 / rate)
