#!/usr/bin/env python3
"""Draw Mossmere's tiles, crops, items and people, and make its sounds.

    python3 tools/mossmere_art.py mossmere

Writes assets/tiles.png + tiles.atlas.json (ground, crops, items, props and
people, every region named after what it is), assets/tiles-n.png (its normal
map for the night lights), assets/icon.png, short WAV
sounds and a gentle music loop. Everything is drawn here from code, so the
art can change without an image editor.
"""

import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "mossmere")
RATE = 22050

INK = (34, 28, 36, 255)
CLEAR = (0, 0, 0, 0)
SOIL = (122, 84, 56, 255)
SOIL_D = (92, 60, 40, 255)
SOIL_W = (78, 52, 40, 255)
SOIL_WD = (58, 38, 30, 255)
PATH = (196, 170, 120, 255)
PATH_D = (170, 142, 98, 255)
WATER = (84, 150, 196, 255)
WATER_L = (140, 196, 226, 255)
WATER_D = (60, 112, 160, 255)
ICE = (190, 222, 236, 255)
ICE_L = (232, 246, 252, 255)
WOOD = (150, 98, 60, 255)
WOOD_D = (104, 64, 40, 255)
WOOD_L = (190, 132, 82, 255)
ROOF = (176, 72, 64, 255)
ROOF_D = (126, 48, 48, 255)
WALL = (236, 214, 176, 255)
WALL_D = (200, 172, 132, 255)
GLASS = (70, 70, 92, 255)
STONE = (140, 140, 150, 255)
STONE_D = (100, 100, 112, 255)
SKIN = (240, 200, 160, 255)
SKIN_D = (206, 160, 120, 255)
WHITE = (250, 246, 236, 255)
GOLD = (250, 206, 92, 255)
GOLD_D = (190, 136, 50, 255)

# Grass by season: base, light, dark, flower.
GRASS = {
    "spring": ((112, 178, 84, 255), (146, 206, 104, 255), (84, 144, 70, 255), (250, 190, 220, 255)),
    "summer": ((86, 160, 72, 255), (118, 186, 84, 255), (62, 124, 60, 255), (250, 230, 110, 255)),
    "autumn": ((176, 150, 74, 255), (206, 176, 90, 255), (140, 110, 60, 255), (220, 110, 60, 255)),
    "winter": ((226, 234, 240, 255), (250, 252, 255, 255), (190, 204, 220, 255), (200, 220, 236, 255)),
}
LEAVES = {
    "spring": ((96, 168, 80, 255), (140, 200, 100, 255), (250, 190, 220, 255)),
    "summer": ((60, 132, 64, 255), (92, 164, 76, 255), None),
    "autumn": ((206, 108, 52, 255), (236, 160, 70, 255), (180, 70, 50, 255)),
    "winter": ((214, 228, 238, 255), (250, 252, 255, 255), None),
}

regions = {}
sheet = Image.new("RGBA", (256, 512), CLEAR)
cursor = [0, 0, 0]  # x, y, row height


def put(name, w, h, draw, pivot=None):
    """Draw a w x h region with draw(d) and name it."""
    x, y, rh = cursor
    if x + w > sheet.width:
        x, y, rh = 0, y + rh, 0
    img = Image.new("RGBA", (w, h), CLEAR)
    draw(ImageDraw.Draw(img), img)
    sheet.paste(img, (x, y))
    regions[name] = {"rect": [x, y, w, h], "pivot": pivot} if pivot else [x, y, w, h]
    cursor[:] = [x + w, y, max(rh, h)]


def newline():
    cursor[:] = [0, cursor[1] + cursor[2], 0]


def speckle(d, seed, colors, n, w=16, h=16):
    rnd = random.Random(seed)
    for _ in range(n):
        d.point((rnd.randrange(w), rnd.randrange(h)), fill=rnd.choice(colors))


# --- ground

def grass(season, v):
    base, light, dark, flower = GRASS[season]

    def f(d, _):
        d.rectangle((0, 0, 15, 15), fill=base)
        speckle(d, v * 7 + len(season), [light, dark], 14)
        if season != "winter":
            rnd = random.Random(v)
            for _ in range(3):
                x, y = rnd.randrange(1, 15), rnd.randrange(2, 15)
                d.line((x, y, x, y - 2), fill=dark)
        if v == 2:
            for x, y in ((4, 5), (11, 10), (7, 12)):
                d.point((x, y), fill=flower)
                d.point((x, y - 1), fill=light if season == "winter" else (255, 255, 255, 255))
    return f


def path(season):
    def f(d, _):
        d.rectangle((0, 0, 15, 15), fill=PATH)
        speckle(d, 3, [PATH_D, (210, 188, 140, 255)], 18)
        if season == "winter":
            speckle(d, 9, [WHITE], 22)
    return f


def soil(wet):
    def f(d, _):
        c, cd = (SOIL_W, SOIL_WD) if wet else (SOIL, SOIL_D)
        d.rectangle((1, 1, 14, 14), fill=c)
        for y in (4, 8, 12):
            d.line((2, y, 13, y), fill=cd)
        d.rectangle((1, 1, 14, 14), outline=cd)
    return f


def water(frame, winter):
    def f(d, _):
        if winter:
            d.rectangle((0, 0, 15, 15), fill=ICE)
            d.line((2 + frame, 4, 8 + frame, 4), fill=ICE_L)
            d.line((6, 11, 12, 11), fill=ICE_L)
            return
        d.rectangle((0, 0, 15, 15), fill=WATER)
        for y, x in ((3, 2), (8, 8), (13, 3)):
            xx = (x + frame * 2) % 12
            d.line((xx, y, xx + 3, y), fill=WATER_L)
        d.point(((5 + frame * 3) % 16, 6), fill=WATER_D)
    return f


def fence(d, _):
    d.rectangle((1, 4, 3, 15), fill=WOOD, outline=WOOD_D)
    d.rectangle((12, 4, 14, 15), fill=WOOD, outline=WOOD_D)
    d.rectangle((0, 6, 15, 8), fill=WOOD_L, outline=WOOD_D)
    d.rectangle((0, 11, 15, 13), fill=WOOD_L, outline=WOOD_D)


def tree(season):
    leaf, leaf_l, fruit = LEAVES[season]

    def f(d, _):
        d.rectangle((13, 30, 18, 39), fill=WOOD, outline=WOOD_D)
        d.ellipse((2, 4, 29, 32), fill=leaf, outline=INK)
        d.ellipse((6, 6, 20, 18), fill=leaf_l)
        if fruit:
            for x, y in ((9, 22), (20, 14), (23, 24)):
                d.rectangle((x, y, x + 1, y + 1), fill=fruit)
    return f


def rock(d, _):
    d.ellipse((1, 5, 14, 15), fill=STONE, outline=INK)
    d.line((4, 8, 8, 7), fill=(180, 180, 190, 255))


def bush(season):
    leaf, leaf_l, fruit = LEAVES[season]

    def f(d, _):
        d.ellipse((0, 4, 15, 15), fill=leaf, outline=INK)
        d.ellipse((3, 5, 9, 10), fill=leaf_l)
        if fruit:
            d.point((10, 11), fill=fruit)
    return f


# --- buildings and props

def house(d, _):
    # 64 x 64: roof, wall, door, two windows.
    d.polygon([(0, 26), (32, 2), (63, 26)], fill=ROOF, outline=INK)
    for y in range(8, 26, 5):
        d.line((32 - y, y + 1, 32 + y, y + 1), fill=ROOF_D)
    d.rectangle((4, 26, 59, 63), fill=WALL, outline=INK)
    for y in range(32, 63, 6):
        d.line((5, y, 58, y), fill=WALL_D)
    d.rectangle((26, 44, 37, 63), fill=WOOD, outline=INK)
    d.point((35, 54), fill=GOLD)
    for x in (9, 44):
        d.rectangle((x, 36, x + 10, 46), fill=GLASS, outline=INK)
        d.line((x + 5, 36, x + 5, 46), fill=INK)
        d.line((x, 41, x + 10, 41), fill=INK)
    d.rectangle((44, 6, 50, 16), fill=STONE, outline=INK)


def house_lit(d, img):
    house(d, img)
    for x in (9, 44):
        d.rectangle((x + 1, 37, x + 9, 45), fill=(255, 214, 120, 255))
        d.line((x + 5, 36, x + 5, 46), fill=INK)
        d.line((x, 41, x + 10, 41), fill=INK)


def stall(d, _):
    # 48 x 40: a striped awning on posts over a counter of crates.
    for i in range(6):
        d.rectangle((i * 8, 2, i * 8 + 7, 12), fill=(236, 120, 96, 255) if i % 2 == 0 else WHITE)
    d.line((0, 12, 47, 12), fill=INK)
    d.rectangle((0, 1, 47, 12), outline=INK)
    d.rectangle((2, 13, 4, 39), fill=WOOD, outline=WOOD_D)
    d.rectangle((43, 13, 45, 39), fill=WOOD, outline=WOOD_D)
    d.rectangle((0, 26, 47, 39), fill=WOOD_L, outline=INK)
    for x in (8, 22, 36):
        d.rectangle((x, 21, x + 6, 26), fill=WOOD, outline=WOOD_D)
    d.ellipse((9, 18, 13, 22), fill=(236, 90, 70, 255))
    d.ellipse((23, 18, 27, 22), fill=(250, 170, 60, 255))
    d.ellipse((37, 18, 41, 22), fill=(130, 200, 90, 255))


def bin_(d, _):
    d.rectangle((1, 4, 14, 15), fill=WOOD, outline=INK)
    d.rectangle((0, 2, 15, 6), fill=WOOD_L, outline=INK)
    d.line((4, 9, 11, 9), fill=WOOD_D)
    d.line((4, 12, 11, 12), fill=WOOD_D)


def lamp(lit):
    def f(d, _):
        d.rectangle((7, 8, 8, 31), fill=INK)
        d.rectangle((5, 29, 10, 31), fill=INK)
        d.rectangle((4, 1, 11, 9), fill=(250, 224, 140, 255) if lit else (90, 90, 100, 255), outline=INK)
        d.line((3, 0, 12, 0), fill=INK)
    return f


def sign(d, _):
    d.rectangle((7, 8, 8, 15), fill=WOOD_D)
    d.rectangle((1, 2, 14, 9), fill=WOOD_L, outline=INK)
    d.line((3, 5, 12, 5), fill=WOOD_D)


# --- crops (16 x 16, pivot at the bottom middle of the cell)

CROPS = {
    "turnip": ((236, 236, 240, 255), (190, 120, 200, 255)),
    "strawberry": ((226, 60, 70, 255), (250, 230, 120, 255)),
    "tomato": ((230, 70, 50, 255), (250, 140, 90, 255)),
    "sunflower": ((250, 206, 60, 255), (120, 70, 40, 255)),
    "pumpkin": ((236, 136, 40, 255), (200, 100, 30, 255)),
    "snowpea": ((150, 220, 130, 255), (236, 246, 230, 255)),
}
LEAF = (86, 170, 70, 255)
LEAF_D = (50, 120, 50, 255)


def crop(kind, stage):
    c1, c2 = CROPS[kind]

    def f(d, _):
        if stage == 0:
            for x, y in ((5, 10), (9, 8), (10, 12)):
                d.point((x, y), fill=(220, 200, 150, 255))
            return
        if stage == 1:
            d.line((8, 14, 8, 10), fill=LEAF_D)
            d.point((7, 10), fill=LEAF)
            d.point((9, 9), fill=LEAF)
            return
        if stage == 2:
            d.line((8, 15, 8, 7), fill=LEAF_D)
            d.ellipse((3, 7, 8, 11), fill=LEAF, outline=LEAF_D)
            d.ellipse((8, 5, 13, 9), fill=LEAF, outline=LEAF_D)
            return
        # 3 = grown, 4 = ripe
        if kind == "sunflower":
            d.line((8, 15, 8, 5), fill=LEAF_D, width=2)
            d.ellipse((2, 9, 7, 12), fill=LEAF, outline=LEAF_D)
            d.ellipse((9, 10, 14, 13), fill=LEAF, outline=LEAF_D)
            if stage == 4:
                d.ellipse((3, 0, 13, 9), fill=c1, outline=INK)
                d.ellipse((6, 3, 10, 6), fill=c2)
            else:
                d.ellipse((5, 1, 11, 7), fill=LEAF, outline=LEAF_D)
            return
        if kind == "pumpkin":
            d.ellipse((1, 2, 7, 8), fill=LEAF, outline=LEAF_D)
            d.ellipse((9, 1, 15, 7), fill=LEAF, outline=LEAF_D)
            if stage == 4:
                d.ellipse((2, 6, 14, 15), fill=c1, outline=INK)
                d.line((8, 7, 8, 14), fill=c2)
                d.line((5, 8, 5, 13), fill=c2)
                d.line((11, 8, 11, 13), fill=c2)
                d.rectangle((7, 4, 8, 6), fill=LEAF_D)
            else:
                d.ellipse((4, 9, 11, 15), fill=(160, 190, 90, 255), outline=LEAF_D)
            return
        if kind in ("tomato", "snowpea"):
            d.line((4, 15, 4, 1), fill=WOOD)
            d.line((8, 15, 8, 3), fill=LEAF_D)
            for x, y in ((5, 5), (9, 8), (5, 11)):
                d.ellipse((x, y, x + 5, y + 3), fill=LEAF, outline=LEAF_D)
            if stage == 4:
                for x, y in ((10, 4), (5, 8), (10, 11)):
                    if kind == "tomato":
                        d.ellipse((x, y, x + 3, y + 3), fill=c1, outline=INK)
                    else:
                        d.rectangle((x, y, x + 1, y + 4), fill=c1, outline=LEAF_D)
            return
        # turnip, strawberry
        d.ellipse((2, 4, 8, 10), fill=LEAF, outline=LEAF_D)
        d.ellipse((8, 3, 14, 9), fill=LEAF, outline=LEAF_D)
        d.ellipse((5, 6, 11, 12), fill=LEAF, outline=LEAF_D)
        if stage == 4:
            if kind == "turnip":
                d.ellipse((4, 10, 12, 16), fill=c1, outline=INK)
                d.line((5, 12, 11, 12), fill=c2)
            else:
                for x, y in ((3, 11), (10, 10), (7, 13)):
                    d.ellipse((x, y, x + 3, y + 3), fill=c1, outline=INK)
                    d.point((x + 1, y + 1), fill=c2)
    return f


def dead(d, _):
    d.line((8, 15, 8, 8), fill=(120, 100, 60, 255))
    d.line((8, 10, 5, 7), fill=(120, 100, 60, 255))
    d.line((8, 9, 11, 6), fill=(120, 100, 60, 255))


# --- items (16 x 16 icons)

def item_crop(kind):
    c1, c2 = CROPS[kind]

    def f(d, _):
        if kind == "turnip":
            d.ellipse((3, 5, 12, 14), fill=c1, outline=INK)
            d.line((4, 8, 11, 8), fill=c2)
            d.line((7, 1, 7, 5), fill=LEAF_D, width=2)
        elif kind == "strawberry":
            d.polygon([(3, 5), (12, 5), (8, 14)], fill=c1, outline=INK)
            d.rectangle((5, 3, 10, 5), fill=LEAF)
            for x, y in ((6, 7), (9, 8), (7, 10)):
                d.point((x, y), fill=c2)
        elif kind == "tomato":
            d.ellipse((2, 4, 13, 14), fill=c1, outline=INK)
            d.point((5, 7), fill=c2)
            d.rectangle((6, 2, 9, 4), fill=LEAF)
        elif kind == "sunflower":
            d.ellipse((1, 1, 14, 14), fill=c1, outline=INK)
            d.ellipse((5, 5, 10, 10), fill=c2)
        elif kind == "pumpkin":
            d.ellipse((1, 4, 14, 14), fill=c1, outline=INK)
            d.line((7, 5, 7, 13), fill=c2)
            d.rectangle((6, 1, 8, 4), fill=LEAF_D)
        elif kind == "snowpea":
            d.ellipse((2, 5, 13, 10), fill=c1, outline=LEAF_D)
            for x in (4, 7, 10):
                d.point((x, 7), fill=c2)
    return f


def seeds(kind):
    c1, _ = CROPS[kind]

    def f(d, _):
        d.rectangle((3, 2, 12, 14), fill=(232, 216, 176, 255), outline=INK)
        d.rectangle((3, 2, 12, 4), fill=WOOD_L, outline=INK)
        d.ellipse((5, 7, 10, 12), fill=c1, outline=INK)
    return f


def hoe(d, _):
    d.line((3, 14, 11, 4), fill=WOOD, width=2)
    d.polygon([(9, 2), (14, 2), (14, 6), (11, 5)], fill=STONE, outline=INK)


def can(d, _):
    d.rectangle((3, 6, 11, 14), fill=(90, 150, 190, 255), outline=INK)
    d.line((11, 8, 15, 4), fill=INK, width=2)
    d.arc((4, 1, 10, 9), 180, 360, fill=INK)


def cake(d, _):
    d.rectangle((2, 7, 13, 13), fill=(240, 200, 150, 255), outline=INK)
    d.rectangle((2, 5, 13, 8), fill=(250, 240, 240, 255), outline=INK)
    d.rectangle((7, 2, 8, 5), fill=(226, 60, 70, 255))


def coin(d, _):
    d.ellipse((3, 3, 12, 12), fill=GOLD, outline=GOLD_D)
    d.line((7, 5, 7, 10), fill=GOLD_D)


def heart(full):
    def f(d, _):
        c = (232, 80, 100, 255) if full else (90, 70, 80, 255)
        d.ellipse((1, 3, 7, 9), fill=c)
        d.ellipse((7, 3, 13, 9), fill=c)
        d.polygon([(1, 7), (13, 7), (7, 13)], fill=c)
    return f


def drop(d, _):
    d.polygon([(4, 0), (7, 5), (1, 5)], fill=WATER_L)
    d.ellipse((1, 3, 7, 9), fill=WATER_L)


# --- people (16 x 24, pivot at the feet)

def person(hair, shirt, pants, facing, frame, hat=None, extra=None):
    def f(d, _):
        step = (0, 1)[frame] if facing != "up" else 0
        # legs
        if facing in ("left", "right"):
            d.rectangle((6, 18, 7, 23 - step), fill=pants)
            d.rectangle((9, 18, 10, 22 + step), fill=pants)
        else:
            d.rectangle((5, 18, 7, 23 - step), fill=pants)
            d.rectangle((9, 18, 11, 23 - (1 - step) * frame), fill=pants)
        # body
        d.rectangle((4, 11, 12, 18), fill=shirt, outline=INK)
        # head
        d.rectangle((4, 2, 12, 10), fill=SKIN, outline=INK)
        if facing == "up":
            d.rectangle((4, 2, 12, 9), fill=hair, outline=INK)
        else:
            d.rectangle((4, 2, 12, 4), fill=hair)
            if facing == "down":
                d.point((6, 7), fill=INK)
                d.point((10, 7), fill=INK)
                d.point((5, 8), fill=(240, 150, 150, 255))
                d.point((11, 8), fill=(240, 150, 150, 255))
            elif facing == "left":
                d.rectangle((8, 2, 12, 7), fill=hair)
                d.point((5, 7), fill=INK)
            else:
                d.rectangle((4, 2, 8, 7), fill=hair)
                d.point((11, 7), fill=INK)
        if hat:
            d.rectangle((2, 1, 14, 2), fill=hat, outline=INK)
            d.rectangle((5, 0, 11, 1), fill=hat)
        if extra:
            extra(d)
    return f


def rod(d):
    d.line((13, 13, 15, 0), fill=WOOD_D)


def apron(d):
    d.rectangle((6, 12, 10, 18), fill=WHITE)


def write_tiles():
    for season in GRASS:
        for v in range(3):
            put(f"grass-{season}-{v}", 16, 16, grass(season, v))
        put(f"path-{season}", 16, 16, path(season))
    newline()
    put("soil", 16, 16, soil(False))
    put("soil-wet", 16, 16, soil(True))
    for fr in range(2):
        put(f"water-{fr}", 16, 16, water(fr, False))
    for fr in range(2):
        put(f"ice-{fr}", 16, 16, water(fr, True))
    put("fence", 16, 16, fence)
    put("rock", 16, 16, rock, [0.5, 1])
    for season in GRASS:
        put(f"bush-{season}", 16, 16, bush(season), [0.5, 1])
    put("bin", 16, 16, bin_, [0.5, 1])
    put("sign", 16, 16, sign, [0.5, 1])
    put("dead", 16, 16, dead, [0.5, 1])
    newline()
    for kind in CROPS:
        for st in range(5):
            put(f"{kind}-{st}", 16, 16, crop(kind, st), [0.5, 1])
    newline()
    for kind in CROPS:
        put(f"item-{kind}", 16, 16, item_crop(kind))
        put(f"seeds-{kind}", 16, 16, seeds(kind))
    put("hoe", 16, 16, hoe)
    put("can", 16, 16, can)
    put("cake", 16, 16, cake)
    put("coin", 16, 16, coin)
    put("heart", 16, 16, heart(True))
    put("heart-empty", 16, 16, heart(False))
    put("drop", 8, 10, drop)
    newline()
    for season in GRASS:
        put(f"tree-{season}", 32, 40, tree(season), [0.5, 0.95])
    put("lamp", 16, 32, lamp(False), [0.5, 1])
    put("lamp-lit", 16, 32, lamp(True), [0.5, 1])
    newline()
    put("house", 64, 64, house, [0.5, 1])
    put("house-lit", 64, 64, house_lit, [0.5, 1])
    put("stall", 48, 40, stall, [0.5, 1])
    newline()
    people = {
        "farmer": ((120, 80, 50, 255), (90, 150, 210, 255), (70, 80, 110, 255), (220, 190, 110, 255), None),
        "wren": ((60, 40, 40, 255), (190, 90, 120, 255), (90, 60, 70, 255), None, apron),
        "bram": ((200, 200, 210, 255), (110, 140, 90, 255), (90, 80, 70, 255), (110, 90, 60, 255), rod),
        "pip": ((240, 170, 60, 255), (240, 200, 80, 255), (80, 110, 160, 255), None, None),
    }
    for name, (hair, shirt, pants, hat, extra) in people.items():
        facings = ("down", "up", "left", "right") if name in ("farmer", "pip") else ("down",)
        for facing in facings:
            for fr in range(2):
                put(f"{name}-{facing}-{fr}", 16, 24, person(hair, shirt, pants, facing, fr, hat, extra), [0.5, 1])
        newline()
    used_h = cursor[1] + cursor[2]
    out = sheet.crop((0, 0, 256, used_h))
    (GAME / "assets").mkdir(parents=True, exist_ok=True)
    out.save(GAME / "assets" / "tiles.png")
    with open(GAME / "assets" / "tiles.atlas.json", "w") as f:
        json.dump({"regions": regions}, f, indent=0, sort_keys=True)
        f.write("\n")
    icon = Image.new("RGBA", (32, 32), CLEAR)
    tile = Image.new("RGBA", (16, 16), CLEAR)
    crop("turnip", 4)(ImageDraw.Draw(tile), tile)
    icon.paste(tile.resize((32, 32), Image.NEAREST), (0, 0))
    icon.save(GAME / "assets" / "icon.png")


# --- normal map

# How each region's surface is shaped for the lights at night: ground tiles
# take their bumps from their own shading; props, crops and people are also
# rounded off at their outline, a few pixels in, so a lamp catches their rims.
FLAT_GROUND = ("grass-", "path-", "soil", "water-", "ice-", "fence")


def rim(alpha, depth):
    """How far each pixel is inside the outline, 0..1 over depth pixels."""
    inside = alpha > 0.5
    d = np.zeros(alpha.shape, np.float32)
    cur = inside.copy()
    for _ in range(depth):
        d += cur
        p = np.pad(cur, 1, constant_values=False)
        cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return np.sqrt(d / depth)


def normals(height, strength):
    h = np.pad(height, 1, mode="edge")
    dx = (h[1:-1, 2:] - h[1:-1, :-2]) / 2.0
    dy = (h[2:, 1:-1] - h[:-2, 1:-1]) / 2.0
    n = np.stack([-dx * strength, dy * strength, np.ones_like(height)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return np.round((n * 0.5 + 0.5) * 255).astype(np.uint8)


def write_normals():
    """assets/tiles-n.png, laid out like tiles.png (OpenGL style: green up)."""
    img = np.asarray(Image.open(GAME / "assets" / "tiles.png").convert("RGBA"), np.float32) / 255.0
    out = np.zeros(img.shape[:2] + (3,), np.uint8)
    out[...] = (128, 128, 255)
    for name, r in json.load(open(GAME / "assets" / "tiles.atlas.json"))["regions"].items():
        x, y, w, h = r["rect"] if isinstance(r, dict) else r
        px = img[y:y + h, x:x + w]
        lum = px[..., :3].mean(axis=-1)
        if name.startswith(FLAT_GROUND):
            height, strength = lum, 1.5
        else:
            # Buildings are mostly flat walls facing the path: only a soft rim.
            depth = 2 if max(w, h) <= 16 else 4
            strength = 2.5 if max(w, h) <= 40 else 1.0
            height = 0.7 * rim(px[..., 3], depth) + 0.3 * lum
        n = normals(height, strength)
        n[px[..., 3] < 0.5] = (128, 128, 255)
        out[y:y + h, x:x + w] = n
    Image.fromarray(out, "RGB").save(GAME / "assets" / "tiles-n.png")


# --- sounds

def write_wav(name, samples):
    with wave.open(str(GAME / "assets" / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def tone(f0, f1, secs, vol=0.25, kind="sine"):
    n = int(secs * RATE)
    out, ph = [], 0.0
    for i in range(n):
        k = i / n
        ph += (f0 + (f1 - f0) * k) / RATE
        if kind == "noise":
            v = random.uniform(-1, 1)
        elif kind == "tri":
            v = 4 * abs((ph % 1) - 0.5) - 1
        else:
            v = math.sin(2 * math.pi * ph)
        out.append(vol * v * (1 - k) * min(1, i / 60))
    return out


def pluck(f, secs, vol=0.12):
    n = int(secs * RATE)
    return [vol * math.exp(-4 * i / n) * (math.sin(2 * math.pi * f * i / RATE)
            + 0.3 * math.sin(4 * math.pi * f * i / RATE)) for i in range(n)]


def write_sounds():
    random.seed(5)
    write_wav("till", tone(220, 90, 0.12, 0.3, "noise"))
    write_wav("water", tone(1400, 700, 0.25, 0.08, "noise"))
    write_wav("plant", tone(500, 700, 0.08, 0.2, "tri"))
    write_wav("harvest", tone(600, 900, 0.07, 0.2) + tone(900, 1200, 0.1, 0.2))
    write_wav("coin", tone(1300, 1300, 0.05, 0.12) + tone(1750, 1750, 0.12, 0.12))
    write_wav("blip", tone(700, 700, 0.03, 0.08, "tri"))
    write_wav("sleep", tone(523, 392, 0.3, 0.15, "tri") + tone(392, 262, 0.6, 0.15, "tri"))
    write_wav("nope", tone(220, 180, 0.12, 0.15, "tri"))
    write_wav("splash", tone(800, 200, 0.3, 0.15, "noise"))
    # A gentle loop: a pentatonic tune over a slow bass, 16 s.
    notes = [0, 2, 4, 7, 9, 7, 4, 2, 0, 4, 7, 9, 12, 9, 7, 4]
    bass = [0, -5, -3, -7]
    out = [0.0] * (16 * RATE)
    for i, n in enumerate(notes):
        f = 392 * 2 ** (n / 12)
        p = pluck(f, 0.9, 0.08)
        start = i * RATE
        for j, v in enumerate(p):
            if start + j < len(out):
                out[start + j] += v
        if i % 2 == 0:
            p2 = pluck(f * 1.5, 0.5, 0.03)
            start = i * RATE + RATE // 2
            for j, v in enumerate(p2):
                if start + j < len(out):
                    out[start + j] += v
    for i in range(len(out)):
        t = i / RATE
        f = 98 * 2 ** (bass[int(t // 4) % 4] / 12)
        env = math.sin(math.pi * ((t % 4) / 4)) ** 2
        out[i] += 0.05 * env * math.sin(2 * math.pi * f * t)
    write_wav("meadow", out)


if __name__ == "__main__":
    write_tiles()
    write_normals()
    write_sounds()
    print("wrote art and sounds under", GAME)
