#!/usr/bin/env python3
"""The desk source: where the windows on the desktop are, one JSON object per line.

  {"n": 1, "open": "windows", "id": "w"}
      -> {"id": "w", "event": [{"id", "x", "y", "w", "h", "focus", "full"}, ...]}
  {"close": "w"}

The windows are the ones one can see, front first, in the desktop's logical pixels. Hyprland and
Sway are asked over their sockets. Neither says when a window is being dragged, so they are asked
three times a second and only a change is sent.
"""
import glob
import json
import os
import socket
import struct
import sys
import threading

EVERY = 0.3
lock = threading.Lock()


def send(msg):
    with lock:
        sys.stdout.write(json.dumps(msg) + "\n")
        sys.stdout.flush()


def sockets(pattern):
    """The compositors' sockets, the newest first: an old one may be left from a crash."""
    # The engine hands a source few variables, so XDG_RUNTIME_DIR is mostly not there.
    base = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    found = glob.glob(os.path.join(glob.escape(base), pattern))
    return sorted(found, key=os.path.getmtime, reverse=True)


def connect(path):
    s = socket.socket(socket.AF_UNIX)
    s.settimeout(1)
    s.connect(path)
    return s


def hypr_ask(path, what):
    with connect(path) as s:
        s.sendall(what.encode())
        got = b""
        while part := s.recv(65536):
            got += part
    return json.loads(got)


def hypr(path):
    return hypr_windows(hypr_ask(path, "j/monitors"), hypr_ask(path, "j/clients"))


def hypr_windows(monitors, clients):
    """A workspace is known by its name: since 0.57 only numbered ones have an id."""
    special = {m.get("specialWorkspace", {}).get("name") for m in monitors} - {"", None}
    shown = special | {m.get("activeWorkspace", {}).get("name") for m in monitors}

    def space(c):
        return c.get("workspace", {}).get("name")

    seen = [c for c in clients if c.get("mapped", True) and not c.get("hidden") and (c.get("pinned") or space(c) in shown)]
    # A fullscreen or maximised window covers the others of its workspace.
    over = {space(c) for c in seen if c.get("fullscreen")}
    seen = [c for c in seen if c.get("fullscreen") or c.get("pinned") or space(c) not in over]
    seen.sort(key=lambda c: (space(c) not in special, not c.get("floating"), c.get("focusHistoryID", 0)))
    return [
        {
            "id": c["address"], "x": c["at"][0], "y": c["at"][1], "w": c["size"][0], "h": c["size"][1],
            "focus": c.get("focusHistoryID") == 0, "full": c.get("fullscreen", 0) >= 2,
        }
        for c in seen
    ]


def sway(path):
    with connect(path) as s:
        s.sendall(b"i3-ipc" + struct.pack("=II", 0, 4))
        f = s.makefile("rb")
        size = struct.unpack("=II", f.read(14)[6:])[0]
        return sway_windows(json.loads(f.read(size)))


def sway_windows(tree):
    out = []

    def walk(node, floating):
        if node.get("pid") and node.get("visible"):
            # Its title bar is above its rect.
            r, bar = node["rect"], node.get("deco_rect", {}).get("height", 0)
            full = node.get("fullscreen_mode", 0) > 0
            bar = 0 if full else bar
            out.append((not full, not floating, not node.get("focused"), {
                "id": str(node["id"]), "x": r["x"], "y": r["y"] - bar, "w": r["width"], "h": r["height"] + bar,
                "focus": bool(node.get("focused")), "full": full,
            }))
        for n in node.get("nodes", []):
            walk(n, floating)
        for n in node.get("floating_nodes", []):
            walk(n, True)

    walk(tree, False)
    return [w for *_, w in sorted(out, key=lambda o: o[:3])]


def find():
    """How to ask the compositor that runs: a function that gives its windows."""
    for pattern, ask in (("hypr/*/.socket.sock", hypr), ("sway-ipc.*.sock", sway)):
        for path in sockets(pattern):
            try:
                ask(path)
                return lambda: ask(path)
            except (OSError, ValueError, KeyError, struct.error):
                continue
    return None


def follow(sid, stop):
    ask = find()
    if not ask:
        send({"id": sid, "error": "neither Hyprland nor Sway runs here"})
        return
    last = None
    while True:
        try:
            now = ask()
        except (OSError, ValueError, KeyError, struct.error) as e:
            send({"id": sid, "error": f"the compositor stopped answering: {e}"})
            return
        if now != last:
            send({"id": sid, "event": now})
            last = now
        if stop.wait(EVERY):
            return


def main():
    open_streams = {}
    for line in sys.stdin:
        msg = json.loads(line)
        if msg.get("open") == "windows":
            stop = open_streams[msg["id"]] = threading.Event()
            threading.Thread(target=follow, args=(msg["id"], stop), daemon=True).start()
        elif "close" in msg:
            if stop := open_streams.pop(msg["close"], None):
                stop.set()
        elif "n" in msg:
            send({"n": msg["n"], "ok": False, "error": f"desk has no {msg.get('call') or msg.get('open')}"})


if __name__ == "__main__":
    main()
