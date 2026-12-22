"""Art and sounds for Bellmarsh (Pillow, numpy). Run from the repo root:

    python3 tools/bellmarsh_art.py

Writes bellmarsh/assets/*.png and *.wav. The regions of the sheets are cut in the scene
editor (its slicer writes the .atlas.json files), so this script draws pixels only; the
layout of each sheet is in the comments here.
"""
import random
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "bellmarsh" / "assets"
T = 16

INK = "#1c2430"
GRASS, GRASS_D, GRASS_L = "#587556", "#4a6550", "#6d8a5f"
WATER, WATER_D, WATER_L = "#2f5560", "#274853", "#4b7a80"
MUD, MUD_D = "#8f7d5c", "#786849"
WOOD, WOOD_D, WOOD_L = "#8a6544", "#654a37", "#a98258"
STONE, STONE_D, STONE_L = "#7b8290", "#585f70", "#9ba3ad"
FLOOR, FLOOR_D = "#5b5f6e", "#4b4f60"
ROOF, ROOF_D, ROOF_L = "#8f4f45", "#6f3b3b", "#ab6a55"
LAMP, BRASS, BRASS_D = "#ffd27a", "#d9a441", "#9a6b2f"
SKIN = "#e3b48c"


def tile(base, dark, light, seed, n=7):
    rng = random.Random(seed)
    im = Image.new("RGBA", (T, T), base)
    for i in range(n):
        x, y = rng.randrange(T), rng.randrange(T)
        im.putpixel((x, y), rgba(dark if i % 2 else light))
        im.putpixel(((x + 1) % T, y), rgba(dark if i % 2 else light))
    return im


def rgba(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def edges(inner, outer, lip, mask):
    """One tile of a sides-4x4 terrain: `inner`, with `outer` at each side not in `mask`."""
    im = inner.copy()
    px, ox = im.load(), outer.load()
    n, e, s, w = (mask & b for b in (1, 2, 4, 8))
    wob = [3, 3, 2, 3, 4, 4, 3, 3, 2, 2, 3, 4, 3, 3, 4, 3]
    for y in range(T):
        for x in range(T):
            d = 99
            if not n:
                d = min(d, y - wob[x])
            if not s:
                d = min(d, T - 1 - y - wob[(x + 5) % T])
            if not w:
                d = min(d, x - wob[y])
            if not e:
                d = min(d, T - 1 - x - wob[(y + 5) % T])
            if d < 0:
                px[x, y] = ox[x, y]
            elif d == 0:
                px[x, y] = rgba(lip)
    return im


def tiles():
    """8 x 6 tiles: water (sides-4x4) at 0,0; path (sides-4x4) at 4,0; then
    row 4: grass, tuft, flowers, reeds, boards, boards-v, floor, floor-cracked
    row 5: wall, wall-face, wall-moss, stair, rubble, rug, void, puddle"""
    im = Image.new("RGBA", (8 * T, 6 * T))
    grass = tile(GRASS, GRASS_D, GRASS_L, 1)
    water = tile(WATER, WATER_D, WATER_L, 2, 5)
    mud = tile(MUD, MUD_D, "#a08e6b", 3)
    for m in range(16):
        im.paste(edges(water, grass, "#3d5a48", m), (m % 4 * T, m // 4 * T))
        im.paste(edges(mud, grass, MUD_D, m), ((4 + m % 4) * T, m // 4 * T))

    def put(i, row, t):
        im.paste(t, (i * T, row * T))

    put(0, 4, grass)
    t = tile(GRASS, GRASS_D, GRASS_L, 11)
    d = ImageDraw.Draw(t)
    for x, y in ((3, 6), (10, 11)):
        d.line([(x, y), (x, y - 3)], fill=GRASS_L)
        d.line([(x + 2, y), (x + 3, y - 4)], fill=GRASS_L)
        d.point([(x + 1, y), (x + 1, y - 1)], fill=GRASS_D)
    put(1, 4, t)
    t = tile(GRASS, GRASS_D, GRASS_L, 12)
    d = ImageDraw.Draw(t)
    for x, y, c in ((3, 4, "#d8c9e8"), (11, 6, "#e8d28c"), (6, 12, "#d8c9e8")):
        d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=c)
        d.point((x, y), fill=BRASS)
    put(2, 4, t)
    t = water.copy()
    d = ImageDraw.Draw(t)
    for x, h in ((2, 10), (5, 13), (8, 9), (11, 12), (13, 8)):
        d.line([(x, 15), (x, 15 - h)], fill="#7f8f56")
        d.line([(x, 15 - h), (x, 13 - h + 4)], fill="#6b4a35")
    put(3, 4, t)
    t = Image.new("RGBA", (T, T), WOOD)
    d = ImageDraw.Draw(t)
    for x in range(0, T, 4):
        d.line([(x, 0), (x, 15)], fill=WOOD_D)
        d.point([(x + 2, 2), (x + 2, 13)], fill=WOOD_D)
        d.line([(x + 1, 5), (x + 1, 9)], fill=WOOD_L)
    d.line([(0, 0), (15, 0)], fill=WOOD_L)
    d.line([(0, 15), (15, 15)], fill=INK)
    put(4, 4, t)
    put(5, 4, t.transpose(Image.Transpose.ROTATE_90))
    for i, seed in ((6, 21), (7, 22)):
        t = tile(FLOOR, FLOOR_D, "#666b7b", seed, 5)
        d = ImageDraw.Draw(t)
        d.line([(0, 15), (15, 15)], fill=FLOOR_D)
        d.line([(15, 0), (15, 15)], fill=FLOOR_D)
        d.line([(7, 0), (7, 7)], fill=FLOOR_D)
        d.line([(0, 7), (15, 7)], fill=FLOOR_D)
        if i == 7:
            d.line([(3, 9), (6, 11), (5, 14)], fill=INK)
            d.line([(6, 11), (10, 10)], fill=INK)
        put(i, 4, t)
    t = Image.new("RGBA", (T, T), "#343a4a")
    d = ImageDraw.Draw(t)
    d.rectangle([1, 1, 14, 14], fill="#3e4557")
    d.line([(1, 1), (14, 1)], fill="#4c5468")
    put(0, 5, t)

    def bricks():
        t = Image.new("RGBA", (T, T), STONE)
        d = ImageDraw.Draw(t)
        for r in range(4):
            y = r * 4
            d.line([(0, y + 3), (15, y + 3)], fill=STONE_D)
            for x in range(3 + (r % 2) * 4, T, 8):
                d.line([(x, y), (x, y + 3)], fill=STONE_D)
            d.line([(0, y), (15, y)], fill=STONE_L if r == 0 else STONE)
        d.line([(0, 15), (15, 15)], fill=INK)
        return t
    put(1, 5, bricks())
    t = bricks()
    d = ImageDraw.Draw(t)
    for x, h in ((1, 6), (2, 8), (3, 5), (10, 4), (11, 7), (12, 3)):
        d.line([(x, 15), (x, 15 - h)], fill="#5c7a55")
    put(2, 5, t)
    t = Image.new("RGBA", (T, T), INK)
    d = ImageDraw.Draw(t)
    for r in range(4):
        d.rectangle([r, r * 4, 15 - r, r * 4 + 2], fill=(STONE_L, STONE, STONE_D, "#3e4557")[r])
    put(3, 5, t)
    t = im.crop((6 * T, 4 * T, 7 * T, 5 * T))
    d = ImageDraw.Draw(t)
    for x, y, r in ((4, 5, 3), (11, 9, 4), (5, 12, 2)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=STONE_D, outline=INK)
        d.point((x - 1, y - 1), fill=STONE_L)
    put(4, 5, t)
    t = Image.new("RGBA", (T, T), "#7c3d48")
    d = ImageDraw.Draw(t)
    d.rectangle([0, 0, 1, 15], fill=BRASS_D)
    d.rectangle([14, 0, 15, 15], fill=BRASS_D)
    d.polygon([(8, 4), (11, 8), (8, 12), (5, 8)], outline="#a65a5e")
    put(5, 5, t)
    put(6, 5, Image.new("RGBA", (T, T), "#12151d"))
    t = im.crop((6 * T, 4 * T, 7 * T, 5 * T))
    d = ImageDraw.Draw(t)
    d.ellipse([2, 4, 13, 12], fill=WATER_D, outline=FLOOR_D)
    d.line([(5, 6), (9, 6)], fill=WATER_L)
    put(7, 5, t)
    im.save(OUT / "tiles.png")


def person(d, x, y, face, step, coat, coat_d, hair, hat=None):
    """A 16 x 24 figure in the cell at x, y. face: down, up, side. step: 0 stand, 1, 2 walk."""
    lift = 1 if step else 0
    y -= 0
    d.ellipse([x + 3, y + 21, x + 12, y + 23], fill=(20, 28, 36, 110))
    legs = {0: ((5, 21), (9, 21)), 1: ((5, 20), (9, 22)), 2: ((5, 22), (9, 20))}[step]
    if face == "side":
        legs = {0: ((6, 21), (8, 21)), 1: ((4, 21), (10, 21)), 2: ((6, 21), (8, 21))}[step]
    for lx, ly in legs:
        d.rectangle([x + lx, y + 18, x + lx + 1, y + ly], fill=INK)
    t = y - lift
    d.rectangle([x + 3, t + 10, x + 12, t + 19], fill=coat, outline=INK)
    d.line([(x + 4, t + 18), (x + 11, t + 18)], fill=coat_d)
    if face == "down":
        d.line([(x + 7, t + 11), (x + 7, t + 17)], fill=coat_d)
        d.rectangle([x + 4, t + 11, x + 11, t + 11], fill=BRASS)
    if face == "side":
        d.rectangle([x + 6, t + 12, x + 8, t + 16], fill=coat_d)
        d.point((x + 8, t + 17), fill=SKIN)
    d.rectangle([x + 3, t + 2, x + 12, t + 10], fill=SKIN if face != "up" else hair, outline=INK)
    d.rectangle([x + 4, t + 2, x + 11, t + 4], fill=hair)
    if face == "down":
        d.point([(x + 5, t + 7), (x + 10, t + 7)], fill=INK)
        d.point([(x + 4, t + 5), (x + 11, t + 5)], fill=hair)
    if face == "side":
        d.rectangle([x + 4, t + 3, x + 6, t + 8], fill=hair)
        d.point((x + 10, t + 7), fill=INK)
    if hat:
        d.rectangle([x + 2, t + 2, x + 13, t + 3], fill=hat, outline=None)
        d.rectangle([x + 4, t - 1 + lift, x + 11, t + 2], fill=hat)


def folk():
    """16 x 24 cells, 9 across. Row 0: the hero (down 0-2, up 3-5, side 6-8), row 1: Orla,
    Tam and Brother Wren facing down, two frames each."""
    im = Image.new("RGBA", (9 * 16, 2 * 24))
    d = ImageDraw.Draw(im, "RGBA")
    for f, face in enumerate(("down", "up", "side")):
        for s in range(3):
            person(d, (f * 3 + s) * 16, 0, face, s, "#c8793f", "#9c5631", "#4a3327")
    who = (("#3f6d86", "#2f5068", "#b9b4ac", "#2a3a4c"), ("#8a9a4a", "#6a7738", "#c9793f", None),
           ("#6a5a7c", "#4f4362", "#7a7468", None))
    for i, (c, cd, h, hat) in enumerate(who):
        for s in range(2):
            person(d, (i * 2 + s) * 16, 24, "down", 0, c, cd, h, hat)
        # the second frame blinks
        x = (i * 2 + 1) * 16
        d.point([(x + 5, 24 + 7), (x + 10, 24 + 7)], fill="#b98a68")
    im.save(OUT / "folk.png")


def things():
    """160 x 160. house 0,0 64x64; chapel 64,0 80x80; tree 0,64 32x48; willow 32,80 48x48;
    post 80,80 32x48 (the bell post); then 16 px cells from 0,128: key, rope, lantern,
    clapper, sign, crate, lever-off, lever-on; 0,144: gate, gate-open, well (32,144 24x16),
    barrel, candle, rope-bell; boat 112,80 48x24; prompt 112,104 16x16"""
    im = Image.new("RGBA", (160, 160))
    d = ImageDraw.Draw(im, "RGBA")
    # house
    d.rectangle([5, 30, 58, 62], fill="#b7a88c", outline=INK)
    for x in (5, 23, 40, 57):
        d.rectangle([x, 30, x + 1, 62], fill=WOOD_D)
    d.polygon([(0, 34), (10, 8), (53, 8), (63, 34)], fill=ROOF, outline=INK)
    for r in range(4):
        y = 13 + r * 6
        d.line([(9 - r * 2, y), (54 + r * 2, y)], fill=ROOF_D)
        for x in range(12 - r * 2 + (r % 2) * 3, 54 + r * 2, 7):
            d.line([(x, y - 4), (x, y)], fill=ROOF_L)
    d.rectangle([44, 2, 50, 12], fill=STONE, outline=INK)
    d.rectangle([26, 42, 37, 62], fill=WOOD, outline=INK)
    d.line([(31, 43), (31, 61)], fill=WOOD_D)
    d.point((35, 53), fill=BRASS)
    for x in (11, 45):
        d.rectangle([x, 42, x + 8, 51], fill=LAMP, outline=INK)
        d.line([(x + 4, 42), (x + 4, 51)], fill=INK)
    # chapel
    ox = 64
    d.rectangle([ox + 8, 34, ox + 71, 78], fill=STONE, outline=INK)
    for y in range(38, 78, 5):
        d.line([(ox + 9, y), (ox + 70, y)], fill=STONE_D)
        for x in range(12 + (y // 5 % 2) * 5, 70, 10):
            d.line([(ox + x, y), (ox + x, y + 4)], fill=STONE_D)
    d.polygon([(ox + 3, 38), (ox + 14, 22), (ox + 65, 22), (ox + 76, 38)], fill="#4f5a70", outline=INK)
    for x in range(12, 72, 6):
        d.line([(ox + x, 26), (ox + x - 2, 36)], fill="#657189")
    d.rectangle([ox + 29, 10, ox + 50, 78], fill=STONE_L, outline=INK)
    for y in range(34, 56, 5):
        d.line([(ox + 30, y), (ox + 49, y)], fill=STONE)
    d.polygon([(ox + 26, 12), (ox + 39, 0), (ox + 40, 0), (ox + 53, 12)], fill="#4f5a70", outline=INK)
    d.rectangle([ox + 34, 16, ox + 45, 30], fill=INK)
    d.polygon([(ox + 39, 18), (ox + 40, 18), (ox + 44, 27), (ox + 35, 27)], fill=BRASS)
    d.pieslice([ox + 32, 52, ox + 47, 68], 180, 360, fill=WOOD_D, outline=INK)
    d.rectangle([ox + 32, 60, ox + 47, 78], fill=WOOD_D, outline=INK)
    d.line([(ox + 39, 54), (ox + 39, 78)], fill=INK)
    for x in (15, 58):
        d.rectangle([ox + x, 48, ox + x + 6, 62], fill="#86b0b8", outline=INK)
        d.line([(ox + x + 3, 48), (ox + x + 3, 62)], fill=INK)

    def crown(cx, cy, w, h, c, cl, cd, seed):
        rng = random.Random(seed)
        d.ellipse([cx - w, cy - h, cx + w, cy + h], fill=c, outline=INK)
        for _ in range(18):
            a, r = rng.uniform(0, 6.28), rng.uniform(0, .75)
            x, y = cx + np.cos(a) * r * w, cy + np.sin(a) * r * h
            d.line([(x, y), (x + 2, y)], fill=cl if y < cy else cd)
    # tree
    d.ellipse([6, 104, 25, 111], fill=(20, 28, 36, 90))
    d.rectangle([13, 94, 18, 109], fill=WOOD_D, outline=INK)
    crown(16, 82, 14, 16, "#47684f", "#628562", "#38543f", 5)
    # willow
    d.ellipse([40, 119, 70, 127], fill=(20, 28, 36, 90))
    d.line([(56, 125), (55, 108), (58, 100)], fill=WOOD_D, width=5)
    crown(56, 96, 22, 14, "#6b8158", "#8b9d6c", "#546a4c", 8)
    for i, x in enumerate(range(36, 78, 4)):
        d.line([(x, 98), (x - 1, 112 + (i * 5) % 9)], fill="#7d9163")
        d.line([(x + 1, 98), (x + 1, 108 + (i * 7) % 9)], fill="#546a4c")
    # bell post
    d.ellipse([82, 121, 109, 127], fill=(20, 28, 36, 90))
    for x in (84, 105):
        d.rectangle([x, 88, x + 3, 125], fill=WOOD, outline=INK)
    d.rectangle([81, 84, 111, 89], fill=WOOD_L, outline=INK)
    d.rectangle([95, 89, 96, 94], fill=INK)
    d.polygon([(93, 94), (98, 94), (101, 106), (103, 109), (88, 109), (90, 106)], fill=BRASS, outline=INK)
    d.line([(93, 97), (92, 106)], fill=LAMP)
    d.rectangle([94, 109, 97, 111], fill=BRASS_D)
    # boat
    d.polygon([(113, 88), (158, 88), (152, 101), (119, 101)], fill=WOOD, outline=INK)
    d.line([(116, 92), (155, 92)], fill=WOOD_L)
    d.line([(118, 97), (153, 97)], fill=WOOD_D)
    d.rectangle([134, 82, 135, 92], fill=WOOD_D)
    # prompt
    d.rounded_rectangle([113, 105, 126, 115], 3, fill="#f1e9d6", outline=INK)
    d.polygon([(117, 115), (122, 115), (119, 119)], fill="#f1e9d6")
    for x in (116, 119, 122):
        d.rectangle([x, 109, x + 1, 110], fill=INK)

    def cell(i, row):
        return i * 16, 128 + row * 16
    x, y = cell(0, 0)  # key
    d.ellipse([x + 2, y + 5, x + 7, y + 10], outline=BRASS, width=2)
    d.line([(x + 8, y + 7), (x + 14, y + 7)], fill=BRASS, width=2)
    d.rectangle([x + 11, y + 8, x + 13, y + 11], fill=BRASS_D)
    x, y = cell(1, 0)  # rope
    for r in range(3):
        d.ellipse([x + 2, y + 3 + r * 3, x + 13, y + 9 + r * 3], outline=("#d2b98a", "#b89c6c", "#8f774f")[r], width=2)
    x, y = cell(2, 0)  # lantern
    d.arc([x + 4, y + 0, x + 11, y + 8], 180, 360, fill=INK)
    d.rectangle([x + 4, y + 4, x + 11, y + 14], fill=INK)
    d.rectangle([x + 5, y + 6, x + 10, y + 12], fill=LAMP)
    d.rectangle([x + 7, y + 8, x + 8, y + 11], fill="#fff3cf")
    x, y = cell(3, 0)  # clapper
    d.line([(x + 8, y + 1), (x + 8, y + 10)], fill=STONE_D, width=2)
    d.ellipse([x + 4, y + 8, x + 11, y + 15], fill=STONE, outline=INK)
    x, y = cell(4, 0)  # sign
    d.rectangle([x + 7, y + 8, x + 8, y + 15], fill=WOOD_D)
    d.rectangle([x + 1, y + 2, x + 14, y + 9], fill=WOOD_L, outline=INK)
    d.line([(x + 4, y + 5), (x + 11, y + 5)], fill=WOOD_D)
    d.line([(x + 4, y + 7), (x + 9, y + 7)], fill=WOOD_D)
    x, y = cell(5, 0)  # crate
    d.rectangle([x + 1, y + 2, x + 14, y + 15], fill=WOOD, outline=INK)
    d.rectangle([x + 3, y + 4, x + 12, y + 13], outline=WOOD_D)
    d.line([(x + 4, y + 12), (x + 11, y + 5)], fill=WOOD_L)
    for i, dx in ((6, -5), (7, 5)):  # levers
        x, y = cell(i, 0)
        d.line([(x + 8, y + 12), (x + 8 + dx, y + 3)], fill=WOOD_L, width=2)
        d.ellipse([x + 6 + dx, y + 1, x + 10 + dx, y + 5], fill="#b8483f" if i == 6 else "#7fae5b", outline=INK)
        d.rectangle([x + 3, y + 11, x + 12, y + 15], fill=STONE, outline=INK)
    x, y = cell(0, 1)  # gate
    d.rectangle([x, y + 1, x + 15, y + 15], fill=None)
    for bx in range(0, 16, 4):
        d.rectangle([x + bx + 1, y, x + bx + 2, y + 15], fill=STONE_L, outline=None)
        d.line([(x + bx, y), (x + bx, y + 15)], fill=INK)
    for by in (4, 11):
        d.rectangle([x, y + by, x + 15, y + by + 1], fill=STONE_D)
    x, y = cell(1, 1)  # gate open: the spikes' ends
    for bx in range(0, 16, 4):
        d.rectangle([x + bx + 1, y, x + bx + 2, y + 2], fill=STONE_D)
    x, y = 32, 144  # well
    d.ellipse([x, y + 4, x + 23, y + 15], fill=STONE_D, outline=INK)
    d.ellipse([x, y + 1, x + 23, y + 10], fill=STONE, outline=INK)
    d.ellipse([x + 4, y + 3, x + 19, y + 8], fill=WATER_D, outline=INK)
    x, y = 64, 144  # barrel
    d.ellipse([x + 2, y + 1, x + 13, y + 15], fill=WOOD, outline=INK)
    d.rectangle([x + 2, y + 5, x + 13, y + 6], fill=STONE_D)
    d.rectangle([x + 2, y + 10, x + 13, y + 11], fill=STONE_D)
    x, y = 80, 144  # candle
    d.rectangle([x + 6, y + 6, x + 9, y + 14], fill="#efe3c4", outline=INK)
    d.ellipse([x + 6, y + 0, x + 9, y + 6], fill=LAMP)
    d.rectangle([x + 4, y + 14, x + 11, y + 15], fill=BRASS_D)
    x, y = 96, 144  # pew
    d.rectangle([x, y + 4, x + 31, y + 13], fill=WOOD, outline=INK)
    d.rectangle([x, y + 4, x + 31, y + 7], fill=WOOD_L, outline=INK)
    im.save(OUT / "things.png")


def icon():
    im = Image.open(OUT / "things.png").crop((80, 80, 112, 112)).resize((64, 64), Image.Resampling.NEAREST)
    bg = Image.new("RGBA", (64, 64), WATER)
    bg.alpha_composite(im)
    bg.save(OUT / "icon.png")


def fog():
    """A soft sheet of fog, 256 x 128, that tiles both ways."""
    rng = np.random.default_rng(7)
    h, w = 128, 256
    fy, fx = np.meshgrid(np.fft.fftfreq(h) * h, np.fft.rfftfreq(w) * w, indexing="ij")
    k = np.hypot(fx / 2, fy)
    spec = np.fft.rfft2(rng.normal(size=(h, w))) * np.exp(-(k / 3.2) ** 2)
    a = np.fft.irfft2(spec, (h, w))
    a = np.clip((a - a.min()) / (a.max() - a.min()) * 1.5 - .2, 0, 1)
    a = np.round(a * 10) / 10  # steps, so it sits with the pixel art
    im = np.zeros((h, w, 4), np.uint8)
    im[..., :3] = (184, 200, 206)
    im[..., 3] = a * 235
    Image.fromarray(im).save(OUT / "fog.png")


RATE = 22050


def save(name, a):
    a = np.clip(a, -1, 1)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((a * 32000).astype("<i2").tobytes())


def bell(f, secs):
    t = np.arange(int(RATE * secs)) / RATE
    out = np.zeros_like(t)
    for k, amp, dec in ((0.5, .5, .5), (1, 1, .9), (1.19, .5, 1.3), (1.5, .35, 1.6), (2, .45, 1.8), (2.74, .2, 3), (4.1, .1, 5)):
        out += amp * np.sin(2 * np.pi * f * k * t) * np.exp(-dec * t)
    return out * .28 * np.minimum(1, t * 400)


def sounds():
    rng = np.random.default_rng(4)
    save("bell", bell(262, 3.5))
    save("bell-high", bell(392, 3))
    save("bell-low", bell(174, 4))
    # Two notes, each faded in and out over 5 ms so neither the change nor the end clicks.
    t = np.arange(int(RATE * .35)) / RATE
    first = np.clip(t / .005, 0, 1) * np.clip((.12 - t) / .005, 0, 1)
    second = np.clip((t - .12) / .005, 0, 1) * np.clip((t[-1] - t) / .01, 0, 1)
    save("take", .4 * (np.sin(2 * np.pi * 660 * t) * first + np.sin(2 * np.pi * 990 * (t - .12)) * second) * np.exp(-6 * t))
    t = np.arange(int(RATE * .4)) / RATE
    save("lever", (.5 * rng.uniform(-1, 1, t.size) * np.exp(-40 * t) + .5 * np.sin(2 * np.pi * 90 * t) * np.exp(-12 * np.abs(t - .15))) * .7)
    save("door", .4 * np.sin(2 * np.pi * (110 - 60 * t) * t) * np.exp(-9 * t) + .15 * rng.uniform(-1, 1, t.size) * np.exp(-25 * t))
    save("locked", .4 * np.sign(np.sin(2 * np.pi * 120 * t)) * ((t < .06) | ((t > .12) & (t < .18))))
    # Wind over the marsh: noise through a slow low-pass, faded so that it loops.
    n = RATE * 8
    spec = np.fft.rfft(rng.normal(size=n))
    f = np.fft.rfftfreq(n, 1 / RATE)
    a = np.fft.irfft(spec * np.exp(-((f - 320) / 260) ** 2), n)
    a /= np.abs(a).max()
    tt = np.arange(n) / n
    save("wind", .3 * a * (.65 + .35 * np.sin(2 * np.pi * 2 * tt)))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    tiles()
    folk()
    things()
    fog()
    icon()
    sounds()
