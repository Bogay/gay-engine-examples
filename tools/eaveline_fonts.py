#!/usr/bin/env python3
"""Eaveline's fonts for the castle town, Venice, Yazd, the turf farm, the shell town, Santa's village and the base on Silica,
eaveline/assets/burg.ttf, riva.ttf, yazd.ttf, farm.ttf, reef.ttf, santa.ttf and planet.ttf.

    python3 tools/eaveline_fonts.py burg Almendra-Bold.ttf
    python3 tools/eaveline_fonts.py riva Cardo-Bold.ttf
    python3 tools/eaveline_fonts.py yazd ArefRuqaa-Bold.ttf
    python3 tools/eaveline_fonts.py farm Cardo-Bold.ttf
    python3 tools/eaveline_fonts.py reef AveriaSerifLibre-Bold.ttf
    python3 tools/eaveline_fonts.py santa BerkshireSwash-Regular.ttf
    python3 tools/eaveline_fonts.py planet Righteous-Regular.ttf
    python3 tools/eaveline_fonts.py kai LXGWWenKaiTC-Bold.ttf

The letters are Almendra's (OFL, https://github.com/google/fonts, ofl/almendra), Cardo's (OFL, ofl/cardo), which
goes back to the type of Aldus Manutius in Venice, and those that Aref Ruqaa (OFL, ofl/arefruqaa) has beside its
Arabic ones, as if written with a broad pen. The shell town's are Averia Serif Libre's (OFL, ofl/averiaseriflibre),
which is the average of many fonts and has corners as if the sea had worn them. The signs of the seals are pictures drawn here, like small woodcuts,
and put where Unicode has a sign for the same thing. Needs fontTools.

kai.ttf is LXGW WenKai TC (OFL, https://github.com/lxgw/LxgwWenKaiTC) with the letters that it has already and those
of the translations in eaveline/lang and eaveline/plugins/*/lang. Run it again after a change to those texts.

    python3 tools/eaveline_fonts.py yuji YujiSyuku-Regular.ttf 江

yuji.ttf is Yuji Syuku (OFL, ofl/yujisyuku) with the letters that it has already and those that are named.

    python3 tools/eaveline_fonts.py check

says which seals of an album or a tool have no sign in their culture's font, and would stay empty.
"""
import math
import re
import subprocess
import sys
from pathlib import Path

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

# How much smaller the small letters of each are than those of the other fonts.
SMALLER = {"burg": 0.88, "riva": 0.98, "yazd": 0.98, "farm": 0.98, "reef": 1.08, "santa": 1.0, "planet": 1.0}
OUT = Path(__file__).resolve().parent.parent / "eaveline" / "assets"


# A sign is a list of outlines on a field of 100 by 100, y up. What is filled goes one way
# round and a hole the other, whichever way it was written down.
def turned(points, way):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    return points if (area < 0) == (way > 0) else points[::-1]


def fill(*points):
    return turned(list(points), 1)


def hole(*points):
    return turned(list(points), -1)


def ring(x, y, r, n=20, a0=0, a1=360, squash=1):
    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + squash * r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (a1 - a0 < 360))]


def disc(x, y, r, **k):
    return fill(*ring(x, y, r, **k))


def box(x0, y0, x1, y1):
    return fill((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def gap(x0, y0, x1, y1):
    return hole((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def line(points, w, thin=None):
    """A stroke of a broad pen, w wide at its start and `thin` at its end."""
    thin = w if thin is None else thin
    left, right = [], []
    for i, p in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        half = (w + (thin - w) * i / (len(points) - 1)) / 2
        n = (-(b[1] - a[1]) / d * half, (b[0] - a[0]) / d * half)
        left.append((p[0] + n[0], p[1] + n[1]))
        right.append((p[0] - n[0], p[1] - n[1]))
    return fill(*left, *right[::-1])


def wave(y, high=7, x0=6, x1=94, turns=2):
    return [(x0 + (x1 - x0) * i / 24, y + high * math.sin(i / 24 * turns * math.tau)) for i in range(25)]


def spun(outline, a, x=50, y=50):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(x + (px - x) * c - (py - y) * s, y + (px - x) * s + (py - y) * c) for px, py in outline]


def mirror(outline):
    return turned([(100 - x, y) for x, y in outline], 1)


def leaf(x, y, long, wide):
    return fill((x, y), (x + long * .3, y + wide), (x + long * .7, y + wide * .8), (x + long, y), (x + long * .7, y - wide * .8), (x + long * .3, y - wide))


BACK = [line(ring(52, 44, 27, a0=-100, a1=130), 11), fill((8, 62), (44, 88), (40, 40))]
SIGNS = {
    # a gabled house with its beams
    "⌂": [fill((50, 97), (6, 47), (16, 47), (16, 5), (84, 5), (84, 47), (94, 47)), hole((50, 78), (30, 54), (70, 54)), gap(26, 28, 40, 45), gap(60, 28, 74, 45), gap(42, 5, 58, 33)],
    # a way that winds off into the distance
    "⌇": [fill((10, 4), (52, 4), (62, 30), (44, 50), (46, 66), (66, 80), (64, 96), (54, 96), (52, 84), (30, 68), (26, 46), (38, 28))] + [disc(78, 22, 9), disc(18, 66, 7), disc(80, 54, 6)],
    "≈": [line(wave(y), 11) for y in (22, 50, 78)],
    # an ear of grain
    "⚘": [line([(50, 2), (50, 90)], 6)] + [f(spun(leaf(50, y, 30, 8), 52, 50, y)) for y in (30, 46, 62) for f in (lambda o: turned(o, 1), mirror)] + [turned(spun(leaf(50, 74, 24, 8), 90, 50, 74), 1)],
    # stones laid in a wall
    "⌗": [box(4, 6, 46, 26), box(52, 6, 96, 26), box(4, 32, 24, 52), box(30, 32, 70, 52), box(76, 32, 96, 52), box(4, 58, 46, 78), box(52, 58, 96, 78), box(12, 84, 30, 96), box(42, 84, 60, 96), box(72, 84, 90, 96)],
    "♣": [disc(50, 72, 24), disc(29, 50, 21), disc(71, 50, 21), disc(50, 48, 18), fill((44, 48), (56, 48), (58, 14), (68, 4), (32, 4), (42, 14))],
    # a floor put on a floor
    "⇑": [box(18, 4, 82, 24), box(18, 30, 82, 50), fill((50, 98), (16, 66), (38, 66), (38, 56), (62, 56), (62, 66), (84, 66)), gap(28, 10, 38, 18), gap(45, 10, 55, 18), gap(62, 10, 72, 18), gap(28, 36, 38, 44), gap(45, 36, 55, 44), gap(62, 36, 72, 44)],
    "✗": [line([(12, 88), (50, 50), (90, 8)], 20, 11), line([(86, 92), (50, 50), (12, 10)], 11, 20)],
    # a cord drawn aside
    "↭": [line([(18, 14), (30, 14), (44, 24), (54, 48), (64, 74), (80, 84)], 11), fill((98, 86), (74, 100), (78, 66)), disc(16, 14, 13), hole(*ring(16, 14, 5))],
    "♜": [fill((10, 96), (24, 96), (24, 82), (36, 82), (36, 96), (50, 96), (64, 96), (64, 82), (76, 82), (76, 96), (90, 96), (90, 66), (78, 58), (80, 18), (92, 14), (92, 4), (8, 4), (8, 14), (20, 18), (22, 58), (10, 66)),
          hole((42, 96), (58, 96), (58, 84), (42, 84)), hole((40, 4), (40, 24), (50, 34), (60, 24), (60, 4)), gap(45, 44, 55, 62)],
    "▲": [fill((2, 8), (38, 82), (54, 52), (64, 66), (98, 8)), hole((38, 66), (28, 46), (36, 50), (41, 42), (46, 50))],
    "↶": BACK,
    "↷": [mirror(o) for o in BACK],
    # a flower, a sun, a leaf that falls, a flake
    "✿": [turned(spun(ring(50, 76, 18, squash=1.15), a), 1) for a in range(0, 360, 72)] + [disc(50, 50, 14), hole(*ring(50, 50, 9))],
    "☀": [disc(50, 50, 21)] + [turned(spun(fill((42, 76), (58, 76), (50, 99)), a), 1) for a in range(0, 360, 45)],
    "❧": [fill((86, 92), (52, 90), (24, 74), (14, 48), (24, 26), (46, 20), (70, 30), (84, 56)), line([(8, 4), (30, 34), (74, 80)], 7), hole((36, 36), (60, 38), (52, 48)), hole((30, 42), (32, 66), (42, 56)), hole((54, 56), (72, 58), (64, 66))],
    "❄": [turned(spun(o, a), 1) for a in range(0, 360, 60) for o in (line([(50, 50), (50, 97)], 8), line([(50, 72), (36, 86)], 7), line([(50, 72), (64, 86)], 7))],
    "⧗": [box(14, 88, 86, 97), box(14, 3, 86, 12), fill((22, 86), (78, 86), (74, 66), (56, 50), (74, 34), (78, 14), (22, 14), (26, 34), (44, 50), (26, 66)), hole((32, 80), (68, 80), (66, 70), (34, 70)), hole((50, 44), (64, 30), (36, 30))],
    "☾": [fill(*ring(48, 50, 44, a0=50, a1=310), *ring(66, 50, 35, a0=290, a1=70)[1:-1])],
    "☼": [disc(50, 50, 30), hole(*ring(50, 50, 21)), disc(50, 50, 9)] + [turned(spun(box(46, 84, 54, 99), a), 1) for a in range(0, 360, 45)],
    # drops
    "☂": [fill((x, y + 30), (x + 11, y + 6), (x + 8, y - 5), (x, y - 9), (x - 8, y - 5), (x - 11, y + 6)) for x, y in ((24, 60), (62, 66), (44, 16), (82, 24))],
    "☁": [disc(30, 46, 21), disc(54, 58, 27), disc(76, 44, 18), box(28, 25, 78, 44)],
    # a church
    "⛪": [box(47, 78, 53, 99), box(42, 88, 58, 93), fill((50, 82), (32, 56), (32, 4), (68, 4), (68, 56)), fill((68, 4), (68, 40), (82, 40), (96, 24), (96, 4)), fill((32, 4), (32, 40), (18, 40), (4, 24), (4, 4)), hole((42, 4), (42, 20), (50, 28), (58, 20), (58, 4)), hole(*ring(50, 48, 7))],
    # a bare field, with a corner turned
    "❏": [fill((12, 4), (88, 4), (88, 68), (62, 96), (12, 96)), hole((22, 14), (78, 14), (78, 60), (54, 60), (54, 86), (22, 86))],
    # a quill
    "✎": [fill((94, 97), (60, 88), (34, 62), (26, 34), (40, 36), (72, 54), (88, 76)), line([(6, 3), (28, 34), (76, 82)], 7, 5), hole((34, 38), (62, 52), (70, 66))],
    # a picture in its frame: a hill and the sun
    "▣": [box(4, 8, 96, 92), gap(14, 18, 86, 82), fill((18, 22), (42, 60), (56, 40), (64, 50), (82, 22)), disc(68, 68, 8)],
    # somebody in a hood
    "♟": [disc(50, 76, 19), fill((50, 62), (28, 46), (16, 4), (84, 4), (72, 46)), hole(*ring(50, 74, 9))],
    # two footprints
    "⇝": [f for x, y in ((30, 8), (68, 38)) for f in (disc(x, y + 8, 9), fill((x - 11, y + 24), (x - 14, y + 42), (x - 4, y + 54), (x + 9, y + 50), (x + 14, y + 38), (x + 9, y + 24)))],
}


# What Venice has instead: a palace with a pointed window, a gondola's iron, heaps of salt, a cypress and a
# church with a dome.
VENICE = {
    "⌂": [box(10, 4, 90, 78), box(4, 78, 96, 88), hole((38, 4), (38, 36), (44, 48), (50, 62), (56, 48), (62, 36), (62, 4)), gap(18, 48, 30, 66), gap(70, 48, 82, 66), gap(18, 16, 30, 32), gap(70, 16, 82, 32)],
    "♜": [fill((30, 2), (54, 2), (52, 20), (92, 22), (92, 30), (52, 30), (52, 36), (92, 38), (92, 46), (52, 46), (52, 52), (92, 54), (92, 62), (54, 62), (60, 72), (84, 74), (90, 84), (74, 97), (44, 94), (28, 78), (24, 50))],
    "⚘": [fill((2, 10), (30, 62), (38, 62), (66, 10)), fill((58, 10), (70, 32), (74, 44), (80, 44), (98, 10)), line([(50, 14), (84, 90)], 6), line([(72, 92), (96, 82)], 7)],
    "♣": [fill((50, 99), (38, 78), (31, 50), (33, 28), (44, 18), (44, 3), (56, 3), (56, 18), (67, 28), (69, 50), (62, 78))],
    "⛪": [box(16, 4, 84, 46), fill(*ring(50, 46, 27, a0=0, a1=180), (23, 46)), box(46, 72, 54, 86), box(47, 84, 53, 99), box(41, 89, 59, 94), hole((42, 4), (42, 24), (50, 34), (58, 24), (58, 4)), gap(24, 18, 32, 34), gap(68, 18, 76, 34)],
    "⊞": [fill((14, 8), (14, 50), (20, 66), (34, 78), (45, 88), (50, 99), (55, 88), (66, 78), (80, 66), (86, 50), (86, 8)), box(6, 2, 94, 8), hole((24, 16), (24, 50), (46, 50), (46, 16)), hole((54, 16), (54, 50), (76, 50), (76, 16)), hole((26, 57), (46, 57), (46, 76), (38, 70)), hole((54, 57), (74, 57), (62, 70), (54, 76))],
    # What goes on a wall: a balcony, a pot of flowers, a carpet, a round stone and a lamp on an arm.
    "⊓": [box(4, 74, 96, 86), box(4, 22, 96, 34), fill((14, 22), (30, 22), (14, 4)), fill((70, 22), (86, 22), (86, 4))] + [box(x, 34, x + 8, 74) for x in (8, 27, 46, 65, 84)],
    "✾": [fill((30, 4), (24, 34), (76, 34), (70, 4)), box(18, 34, 82, 44), line([(50, 44), (50, 74)], 6), line([(44, 44), (24, 64)], 6), line([(56, 44), (76, 64)], 6), disc(50, 84, 14), disc(20, 70, 13), disc(80, 70, 13)],
    "▤": [box(14, 16, 86, 96), gap(22, 24, 78, 88), box(30, 32, 70, 80), gap(40, 44, 60, 68)] + [box(x, 4, x + 6, 16) for x in (16, 29, 42, 55, 68, 78)],
    "⊕": [disc(50, 50, 46), hole(*ring(50, 50, 36)), box(44, 20, 56, 80), box(20, 44, 80, 56)],
    "⛯": [box(6, 40, 14, 98), box(14, 84, 62, 91), box(55, 70, 61, 84), fill((42, 62), (50, 72), (66, 72), (74, 62)), box(42, 18, 74, 60), gap(49, 24, 67, 54), disc(58, 38, 7), fill((44, 16), (72, 16), (64, 6), (52, 6))],
}


# What Yazd has instead: a dome beside a wind tower, a row of wells, a camel at rest, a cypress, a mosque's gate
# between two minarets and a window of coloured glass.
YAZD = {
    "⌂": [box(4, 4, 96, 40), fill(*ring(33, 40, 23, a0=0, a1=180), (10, 40)), box(66, 38, 90, 88), box(62, 86, 94, 95), gap(70, 58, 75, 82), gap(81, 58, 86, 82), hole((24, 4), (24, 20), (33, 31), (42, 20), (42, 4))],
    "≈": [f for x, y, s in ((22, 8, 1), (50, 38, .8), (76, 64, .62)) for f in (fill(*[(x + dx * s, y + dy * s) for dx, dy in ((-22, 0), (-12, 20), (12, 20), (22, 0))]), hole(*ring(x, y + 16 * s, 8 * s, squash=.45)), disc(x, y + 20 * s, 12 * s, squash=.45), hole(*ring(x, y + 20 * s, 8 * s, squash=.45)))],
    "♜": [fill((4, 6), (4, 22), (12, 38), (22, 48), (32, 66), (40, 72), (48, 66), (58, 46), (66, 36), (72, 40), (76, 58), (74, 78), (78, 86), (88, 86), (98, 78), (96, 72), (86, 72), (88, 52), (84, 28), (74, 16), (86, 14), (86, 6))],
    "♣": [fill((50, 99), (38, 78), (31, 50), (33, 28), (44, 18), (44, 3), (56, 3), (56, 18), (67, 28), (69, 50), (62, 78))],
    "⛪": [fill((24, 4), (24, 72), (76, 72), (76, 4)), box(6, 4, 18, 84), box(82, 4, 94, 84), box(3, 74, 21, 80), box(79, 74, 97, 80), fill((6, 84), (12, 97), (18, 84)), fill((82, 84), (88, 97), (94, 84)), hole((34, 4), (34, 38), (40, 50), (50, 60), (60, 50), (66, 38), (66, 4))],
    "⊞": [fill((14, 4), (14, 56), (22, 76), (36, 90), (50, 98), (64, 90), (78, 76), (86, 56), (86, 4)), gap(26, 14, 46, 32), gap(54, 14, 74, 32), gap(26, 40, 46, 58), gap(54, 40, 74, 58), hole((29, 66), (46, 66), (46, 85), (38, 79)), hole((54, 66), (71, 66), (62, 79), (54, 85))],
    # What goes on a wall: a niche with a jar, a cloth on two sticks and a lamp on an arm.
    "∩": [fill((10, 4), (10, 52), (18, 74), (34, 90), (50, 98), (66, 90), (82, 74), (90, 52), (90, 4)), hole((22, 14), (22, 52), (28, 68), (40, 80), (50, 85), (60, 80), (72, 68), (78, 52), (78, 14)), disc(50, 32, 16), box(43, 44, 57, 58)],
    "⛱": [fill((14, 92), (86, 92), (98, 54), (2, 54)), hole((31, 87), (42, 87), (39, 59), (24, 59)), hole((58, 87), (69, 87), (76, 59), (61, 59)), fill((2, 50), (18, 50), (10, 40)), fill((22, 50), (38, 50), (30, 40)), fill((42, 50), (58, 50), (50, 40)), fill((62, 50), (78, 50), (70, 40)), fill((82, 50), (98, 50), (90, 40)), box(7, 4, 13, 38), box(87, 4, 93, 38)],
    "⛯": [box(6, 40, 14, 98), box(14, 84, 62, 91), box(55, 70, 61, 84), fill((42, 62), (50, 72), (66, 72), (74, 62)), box(42, 18, 74, 60), gap(49, 24, 67, 54), disc(58, 38, 7), fill((44, 16), (72, 16), (64, 6), (52, 6))],
}


# What an Icelandic farm has instead: three gables under one wave of grass, a bare birch, two fish on a rack and a
# church with its bell over the gable.
FARM = {
    "⌂": [f for x in (17, 50, 83) for f in (fill((x - 15, 4), (x - 15, 46), (x, 72), (x + 15, 46), (x + 15, 4)), gap(x - 6, 14, x + 6, 34))] + [line([(1, 44), (17, 74), (33, 50), (50, 74), (67, 50), (83, 74), (99, 44)], 8)],
    "♣": [line([(50, 3), (48, 40), (52, 96)], 9, 4), line([(49, 34), (26, 62), (22, 84)], 6, 3), line([(49, 42), (74, 66), (82, 88)], 6, 3), line([(50, 58), (36, 78), (36, 94)], 5, 3), line([(51, 62), (64, 82), (64, 96)], 5, 3), line([(30, 56), (12, 68)], 4, 3), line([(68, 60), (88, 68)], 4, 3)],
    "♜": [box(4, 86, 96, 95)] + [f for x in (28, 72) for f in (fill((x - 4, 86), (x + 4, 86), (x + 14, 56), (x + 13, 30), (x, 12), (x - 13, 30), (x - 14, 56)), fill((x - 9, 2), (x, 16), (x + 9, 2)), hole(*ring(x, 32, 3.4)))],
    "⛪": [fill((50, 72), (10, 34), (18, 34), (18, 4), (82, 4), (82, 34), (90, 34)), box(47, 72, 53, 99), box(40, 87, 60, 92), hole((42, 4), (42, 26), (58, 26), (58, 4)), gap(26, 14, 34, 28), gap(66, 14, 74, 28), hole(*ring(50, 44, 7))],
}


# What the shell town has instead: a snail's shell, sea grass, a coral with its branches, kelp and a nautilus.
def coil(x, y, r, turns, w, a0=0):
    """A spiral that begins r from its middle and draws in, with a line as wide in keeping."""
    k = [(a0 + 360 * turns * i / 48, r * 0.12 ** (i / 48)) for i in range(49)]
    return line([(x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a))) for a, q in k], w, w * .3)


REEF = {
    "⌂": [fill((6, 30), (10, 14), (26, 4), (74, 4), (92, 14), (95, 32), (82, 46), (82, 58), (70, 66), (68, 77), (58, 84), (52, 99), (44, 84), (34, 78), (32, 66), (20, 58), (19, 46)),
          hole(*ring(68, 24, 17, squash=.85)), hole(*line([(22, 50), (50, 43), (80, 51)], 5)), hole(*line([(33, 69), (50, 64), (68, 70)], 4.5)), hole(*line([(43, 84), (52, 81), (59, 85)], 3.5))],
    "⚘": [line([(x + 7 * math.sin(t / 10 * 5 + x) * t / 10, 4 + t / 10 * high) for t in range(11)], 12, 3) for x, high in ((14, 66), (32, 88), (50, 72), (68, 92), (86, 62))],
    "⌗": [line([(50, 4), (50, 36), (50, 62)], 16, 10), line([(50, 30), (26, 44), (22, 72)], 12, 9), line([(50, 40), (74, 50), (80, 80)], 12, 9), line([(50, 58), (40, 76), (40, 96)], 10, 8),
          line([(50, 58), (60, 74), (60, 94)], 10, 8), line([(25, 52), (10, 62), (8, 82)], 9, 7), line([(78, 64), (92, 70), (94, 88)], 8, 7), box(30, 2, 70, 12)],
    "♣": [line([(50 + 5 * math.sin(i / 3), 3 + i * 6) for i in range(17)], 7, 3)] + [turned(spun(leaf(50, y, 40, 8), a, 50, y), 1) for y, a in ((14, 24), (24, 152), (36, 28), (46, 150), (58, 34), (68, 144), (78, 48))],
    "⛪": [disc(48, 52, 44), hole((92, 52), (98, 40), (92, 10), (60, 4), (62, 26), (74, 40)), fill((62, 8), (92, 14), (94, 40), (78, 38), (66, 26)), hole(*coil(46, 54, 32, 1.9, 7, a0=-30))],
}


# What Santa's village has instead: a hut under a cap of snow, a snowman, a fence of poles, a fir with a star, a string of
# lights between two posts and a present.
SANTA = {
    "⌂": [fill((50, 97), (2, 48), (4, 36), (14, 33), (50, 69), (86, 33), (96, 36), (98, 48)), box(68, 66, 82, 92), fill((18, 4), (18, 30), (50, 61), (82, 30), (82, 4)), hole((40, 4), (40, 24), (44, 31), (50, 34), (56, 31), (60, 24), (60, 4))],
    "⚘": [disc(50, 25, 24), disc(50, 58, 17), disc(50, 82, 12), box(34, 88, 66, 92), box(41, 90, 59, 99), line([(34, 60), (10, 76)], 4, 3), line([(66, 60), (90, 76)], 4, 3), hole(*ring(50, 62, 2.6)), hole(*ring(50, 52, 2.6)), hole(*ring(50, 30, 3))],
    "⌗": [box(x, 4, x + 11, 74) for x in (6, 44, 83)] + [fill((x - 3, 74), (x - 1, 84), (x + 5, 88), (x + 12, 84), (x + 14, 74)) for x in (6, 44, 83)] + [box(1, 22, 99, 31), box(1, 50, 99, 59)],
    "♣": [box(44, 2, 56, 16), fill((50, 46), (12, 14), (88, 14)), fill((50, 66), (18, 36), (82, 36)), fill((50, 86), (26, 58), (74, 58)), fill(*[(50 + r * math.sin(math.radians(a)), 87 + r * math.cos(math.radians(a))) for i in range(10) for r, a in [(12 if i % 2 == 0 else 5, i * 36)]])],
    "♜": [box(6, 2, 13, 92), box(87, 2, 94, 92), line([(9, 88), (30, 70), (50, 64), (70, 70), (91, 88)], 5)] + [f for x, y in ((28, 58), (50, 50), (72, 58)) for f in (box(x - 3, y, x + 3, y + 12), disc(x, y - 6, 9))],
    "⛪": [box(10, 4, 46, 50), box(54, 4, 90, 50), box(5, 54, 46, 70), box(54, 54, 95, 70), line([(50, 70), (30, 92), (18, 84), (26, 74), (50, 70)], 7), line([(50, 70), (70, 92), (82, 84), (74, 74), (50, 70)], 7)],
}

# What the base on Silica has instead: a round cabin with portholes and a mast, two bands of a pipe, a crystal that lies in a
# pan, a solar panel, three trees of glass, a beacon and a planet with a ring.
PLANET = {
    "⌂": [fill((4, 8), (4, 30), (10, 48), (24, 62), (42, 68), (58, 68), (76, 62), (90, 48), (96, 30), (96, 8)), hole(*ring(26, 36, 9)), hole(*ring(50, 40, 9)), hole(*ring(74, 36, 9)), hole((4, 16), (96, 16), (96, 20), (4, 20)), box(48, 66, 52, 92), disc(50, 92, 6)],
    "≈": [box(0, 34, 100, 66), box(12, 26, 24, 74), box(62, 26, 74, 74), hole((32, 44), (54, 44), (54, 56), (32, 56)), box(14, 6, 22, 30), box(64, 6, 72, 30)],
    "⚘": [fill((4, 8), (14, 22), (86, 22), (96, 8)), fill((40, 26), (34, 64), (46, 92), (58, 66), (56, 26)), fill((30, 26), (14, 46), (16, 60), (28, 52), (36, 26)), fill((62, 26), (66, 48), (80, 66), (84, 52), (74, 26))],
    "⌗": [fill((14, 30), (30, 88), (98, 88), (82, 30)), *(hole((14 + k * 68 / 3 - 1.5, 30), (30 + k * 68 / 3 - 1.5, 88), (30 + k * 68 / 3 + 1.5, 88), (14 + k * 68 / 3 + 1.5, 30)) for k in (1, 2)), hole((21, 57), (91, 57), (92, 61), (22, 61)), box(46, 4, 54, 34), box(32, 4, 68, 10)],
    "♣": [fill((44, 4), (36, 60), (50, 98), (64, 62), (56, 4)), fill((36, 4), (12, 34), (10, 62), (24, 54), (40, 4)), fill((60, 4), (72, 46), (88, 74), (92, 52), (68, 4))],
    "♜": [box(45, 2, 55, 62), disc(50, 74, 13), box(30, 2, 70, 9), line([(24, 60), (18, 74), (24, 88)], 6), line([(76, 60), (82, 74), (76, 88)], 6), line([(8, 54), (1, 74), (8, 94)], 6), line([(92, 54), (99, 74), (92, 94)], 6)],
}


def cut(source, letters, out):
    subprocess.run([sys.executable, "-m", "fontTools.subset", source, f"--text={letters}", f"--output-file={out}", "--layout-features=", "--no-hinting"], check=True)


def chinese(source):
    game = OUT.parent
    texts = [f.read_text() for f in [*game.glob("lang/*.yaml"), *game.glob("plugins/*/lang/*.yaml")]]
    more_letters("kai", source, texts)


def more_letters(name, source, texts):
    out = OUT / f"{name}.ttf"
    letters = {chr(c) for c in TTFont(out).getBestCmap()} | {c for text in texts for c in text if c > " "}
    lacks = letters - {chr(c) for c in TTFont(source).getBestCmap()}
    if lacks:
        sys.exit(f"{source} has no {' '.join(sorted(lacks))}")
    cut(source, "".join(sorted(letters)), out)
    print(out, len(letters), "letters,", out.stat().st_size)


def check():
    empty = []
    for culture in sorted((OUT.parent / "plugins").glob("*/90-culture.ys")):
        font = re.search(r'"font" "(\w+)"', culture.read_text()).group(1)
        has = TTFont(OUT / f"{font}.ttf").getBestCmap()
        for name in ("40-finds.ys", "70-words.ys"):
            rows = re.findall(r"^ *- \[([\w-]+), '?([^',]+)'?, ", (culture.parent / name).read_text(), re.M)
            empty += [f"{culture.parent.name}: {sign} of {what} is not in {font}.ttf" for what, sign in rows if any(ord(c) not in has for c in sign)]
    print("\n".join(empty) or "every seal has its sign")
    sys.exit(bool(empty))


def main():
    if sys.argv[1:] == ["check"]:
        check()
    name, source, *texts = sys.argv[1:]
    if name == "kai":
        return chinese(source)
    if name == "yuji":
        return more_letters(name, source, texts)
    signs = SIGNS | {"riva": VENICE, "yazd": YAZD, "farm": FARM, "reef": REEF, "santa": SANTA, "planet": PLANET}.get(name, {})
    # What the font calls itself: family, id, full name, PostScript name.
    title = f"Eaveline {name.capitalize()}"
    called = {1: title, 3: f"{title} Bold", 4: f"{title} Bold", 6: f"{title.replace(' ', '')}-Bold"}
    out = OUT / f"{name}.ttf"
    letters = "".join(map(chr, range(32, 127))) + ("ÁÐÉÍÓÚÝÞÆÖáðéíóúýþæö" if name == "farm" else "")
    cut(source, letters, out)
    font = TTFont(out)
    em = font["head"].unitsPerEm
    # Its small letters are smaller than those of the other fonts.
    font["head"].unitsPerEm = em = round(em * SMALLER[name])
    # The field stands on the line as a capital does and is a little higher.
    size, low = em * 0.88, em * -0.1
    glyphs = {}
    for sign, outlines in signs.items():
        pen = TTGlyphPen(None)
        for outline in outlines:
            points = [(round(em * 0.03 + x / 100 * size), round(low + y / 100 * size)) for x, y in outline]
            pen.moveTo(points[0])
            for p in points[1:]:
                pen.lineTo(p)
            pen.closePath()
        glyph_name = glyphs[ord(sign)] = f"sign{ord(sign):04x}"
        glyph = font["glyf"][glyph_name] = pen.glyph()
        glyph.recalcBounds(font["glyf"])
        font["hmtx"][glyph_name] = (round(em * 0.94), glyph.xMin)
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap.update(glyphs)
    font["maxp"].numGlyphs = len(font.getGlyphOrder())
    if name == "yazd":
        # Its lines are as high as Arabic ones need, and its spaces as narrow.
        high, deep, of = round(em * 1.01), round(em * 0.37), font["OS/2"]
        font["hhea"].ascent, font["hhea"].descent, font["hhea"].lineGap = high, -deep, 0
        of.sTypoAscender, of.sTypoDescender, of.sTypoLineGap, of.usWinAscent, of.usWinDescent = high, -deep, 0, high, deep
        font["hmtx"]["space"] = (round(em * 0.23), 0)
    # "Almendra" is a reserved name: a font made from it must have another (assets/burg-OFL.txt, 3).
    for record in font["name"].names:
        if record.nameID in called:
            record.string = called[record.nameID]
    font["name"].names = [record for record in font["name"].names if record.nameID != 7]
    font.save(out)
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main()
