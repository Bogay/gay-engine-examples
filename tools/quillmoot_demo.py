#!/usr/bin/env python3
"""Write input recordings that draw on a Quillmoot board, for `gay-engine shot --input`,
`replay`, `movie` and `bench --rollback`.

    python3 tools/quillmoot_demo.py quillmoot/demo.jsonl          # the gallery's sketch, alone
    python3 tools/quillmoot_demo.py OUT.jsonl --strokes 2000       # a crowded board, for timing
    python3 tools/quillmoot_demo.py OUT.jsonl --live               # a live room's recording: two players at once

The pointer moves a few pixels a tick, as a hand does, so strokes have their real number
of points. With --live the recording starts on the board (as an online game does), so it
is what `bench --rollback --input` and `shot --input` take: player 1 draws the sketch while
player 2 scribbles strokes over the bottom half.
"""

import json
import math
import sys

DT = 1 / 60


class Rec:
    def __init__(self, seed=1):
        self.lines = [json.dumps({"seed": seed})]
        self.t = 0
        self.held = set()
        self.mx, self.my = 0.0, 0.0

    def tick(self, keys=(), text="", wheel=0, clicks=0, paste=None):
        keys = set(keys)
        pressed = keys - self.held
        released = self.held - keys
        line = {
            "dt": DT, "tick": self.t,
            "keys": {k: True for k in sorted(keys)},
            "pressed": {k: True for k in sorted(pressed)},
            "released": {k: True for k in sorted(released)},
            "mouse": {"x": round(self.mx, 2), "y": round(self.my, 2), "down": "mouse-left" in keys,
                      "pressed": "mouse-left" in pressed, "released": "mouse-left" in released,
                      "wheel": wheel, "wheel-x": 0, "clicks": clicks if "mouse-left" in pressed else 0},
            "text": text,
            "screen": {"width": 1024, "height": 640},
        }
        if paste is not None:
            line["paste"] = paste
        self.lines.append(json.dumps(line))
        self.t += 1
        self.held = keys

    def idle(self, n=1):
        for _ in range(n):
            self.tick()

    def move(self, x, y, n=8, keys=()):
        x0, y0 = self.mx, self.my
        for i in range(1, n + 1):
            self.mx, self.my = x0 + (x - x0) * i / n, y0 + (y - y0) * i / n
            self.tick(keys)

    def click(self, x, y, clicks=1):
        self.move(x, y, 6)
        self.tick({"mouse-left"}, clicks=clicks)
        self.tick()

    def key(self, *keys):
        self.tick(set(keys))
        self.tick()

    def type(self, text):
        for ch in text:
            if ch == "\n":
                self.key("enter")
            else:
                self.tick(text=ch)

    def stroke(self, pts, speed=5.0):
        """Press at the first point, drag through the rest, let go."""
        self.move(*pts[0], 6)
        self.tick({"mouse-left"})
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / speed))
            self.move(x1, y1, n, {"mouse-left"})
        self.tick()

    def save(self, path):
        with open(path, "w") as f:
            f.write("\n".join(self.lines) + "\n")


def wave(x, y, w, h, n=40):
    return [(x + w * i / n, y + h * math.sin(i / n * math.pi * 3)) for i in range(n + 1)]


def sketch(r):
    """A little plan: notes joined by arrows, a frame, a ring, a highlight, a tick and a scribble."""
    r.key("n")
    for (x, y), ink, text in [((200, 170), "4", "Sketch\nthe idea"), ((460, 170), "6", "Build it on\nGAY Engine"),
                              ((720, 170), "5", "Ship it!"), ((330, 330), "2", "Everyone draws\non one board")]:
        r.key(ink)
        r.click(x, y)
        r.type(text)
        r.key("escape")
    r.key("a")
    r.key("1")
    r.stroke([(362, 190), (442, 190)])
    r.stroke([(622, 190), (702, 190)])
    r.stroke([(530, 232), (450, 312)])
    r.key("r")
    r.key("[")
    r.key("2")
    r.stroke([(172, 140), (632, 238)])
    r.key("o")
    r.key("]")
    r.key("5")
    r.stroke([(682, 128), (904, 254)])
    r.key("m")
    r.key("4")
    r.stroke([(318, 412), (500, 412)], 6)
    r.key("p")
    r.key("5")
    r.key("]")
    r.stroke([(760, 330), (790, 365), (850, 290)], 3)
    r.key("7")
    r.key("[")
    r.stroke(wave(560, 480, 340, 16), 3)
    r.key("v")
    r.move(640, 400, 10)
    r.idle(20)


def crowd(r, n):
    """n short wavy strokes over a wide area, then a pan and a zoom out."""
    r.key("p")
    for i in range(n):
        x = 150 + (i * 37) % 820
        y = 80 + (i * 53) % 520
        r.key(str(1 + i % 8)) if i % 50 == 0 else None
        r.stroke(wave(x, y, 40, 6, 8), 8)
    r.idle(30)


def live_room(out):
    a, b = Rec(), Rec()
    sketch(a)
    b.key("7")
    while b.t < a.t:
        i = b.t
        b.stroke(wave(150 + (i * 7) % 600, 380 + (i * 3) % 200, 60, 8, 10), 4)
    n = min(a.t, b.t)
    rows = [json.dumps({"seed": 1, "net": {"me": 0, "players": 2}})]
    for la, lb in zip(a.lines[1:n + 1], b.lines[1:n + 1]):
        ia, ib = json.loads(la), json.loads(lb)
        for x in (ia, ib):
            del x["dt"], x["tick"]
        rows.append(json.dumps({"dt": DT, "tick": len(rows) - 1, "players": [ia, ib]}))
    with open(out, "w") as f:
        f.write("\n".join(rows) + "\n")


def main(argv):
    out = argv[0]
    live = "--live" in argv
    if live:
        return live_room(out)
    r = Rec()
    if not live:
        r.idle(5)
        r.click(381, 247)       # "Open on this computer"
        r.idle(5)
    if "--strokes" in argv:
        crowd(r, int(argv[argv.index("--strokes") + 1]))
    else:
        sketch(r)
    r.save(out)


if __name__ == "__main__":
    main(sys.argv[1:])
