#!/usr/bin/env python3
"""Draw weftwork/assets/icon.png: a 64 x 64 scrap of woven tartan (no dependencies)."""
import struct, sys, zlib
from pathlib import Path

N = 64
NAVY, RED, TEAL = (29, 53, 87), (193, 18, 31), (42, 157, 143)

def band(i):  # every 16 px: 5 px of colour
    return (i % 16) < 5

def pixel(x, y):
    warp = RED if band(x) else NAVY
    weft = TEAL if band(y + 8) else NAVY
    over = (x + y) % 4 < 2  # a 2/2 twill: which thread is on top
    r, g, b = warp if over else weft
    if (x + y) % 4 in (1, 3):
        r, g, b = r * 0.85, g * 0.85, b * 0.85
    return bytes((int(r), int(g), int(b), 255))

rows = b"".join(b"\0" + b"".join(pixel(x, y) for x in range(N)) for y in range(N))
def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) \
    + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")
out = Path(sys.argv[1] if len(sys.argv) > 1 else "weftwork") / "assets" / "icon.png"
out.write_bytes(png)
print(out)
