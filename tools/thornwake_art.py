#!/usr/bin/env python3
"""Draw Thornwake's art and sounds.

    python3 tools/thornwake_art.py thornwake

Writes, under assets/:
  icons.png (+ atlas): 16 px icons for intents, statuses, the HUD, map nodes
      and relics, and a 48x28 picture for each card (art-<card id>);
  foes.png (+ atlas): the witch and the foes, pivot at the feet;
  wood.png: the fight's backdrop; parchment.png: the map's, repeating;
  icon.png; short WAV sounds and a music loop.
The Outfit font (assets/outfit.ttf, SIL OFL) is copied from the engine's samples.
"""

import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "thornwake")
OUT = GAME / "assets"

CLEAR = (0, 0, 0, 0)
INK = (20, 16, 22, 255)
BARK = (110, 76, 52, 255)
BARK_D = (70, 46, 34, 255)
LEAF = (92, 168, 88, 255)
LEAF_D = (48, 104, 60, 255)
LEAF_L = (160, 220, 130, 255)
GOLD = (255, 206, 84, 255)
GOLD_D = (196, 134, 40, 255)
RED = (214, 72, 84, 255)
RED_D = (130, 36, 52, 255)
BLUE = (110, 170, 240, 255)
BLUE_D = (56, 96, 170, 255)
VIOLET = (170, 110, 230, 255)
VIOLET_D = (100, 60, 150, 255)
BONE = (236, 226, 200, 255)
GREY = (130, 130, 140, 255)
GREY_D = (80, 80, 92, 255)
TOAD = (120, 150, 70, 255)
TOAD_D = (74, 96, 44, 255)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3],)


# --- 16 px icons

def sword(d, col=BONE):
    d.line((3, 12, 12, 3), fill=col, width=2)
    d.line((2, 10, 5, 13), fill=GOLD_D, width=2)
    d.point((13, 2), fill=col)


def shield(d, col=BLUE, dark=BLUE_D):
    d.polygon([(3, 2), (12, 2), (12, 8), (7, 14), (3, 8)], fill=col, outline=INK)
    d.line((7, 3, 7, 12), fill=dark)


def arrow_up(d, col):
    d.polygon([(7, 1), (13, 8), (10, 8), (10, 14), (5, 14), (5, 8), (2, 8)], fill=col, outline=INK)


def arrow_down(d, col):
    d.polygon([(7, 14), (13, 7), (10, 7), (10, 1), (5, 1), (5, 7), (2, 7)], fill=col, outline=INK)


def drop(d, col, dark):
    d.polygon([(7, 1), (12, 9), (7, 14), (3, 9)], fill=col, outline=INK)
    d.ellipse((3, 6, 12, 14), fill=col, outline=INK)
    d.point((6, 8), fill=(255, 255, 255, 200))


def spike(d):
    for x in (2, 7, 12):
        d.polygon([(x - 2, 14), (x + 2, 14), (x, 3)], fill=LEAF_D, outline=INK)


def crack(d, col):
    d.ellipse((2, 2, 13, 13), fill=col, outline=INK)
    d.line((5, 4, 8, 8, 6, 12), fill=INK)


def heart_icon(d):
    d.polygon([(7, 14), (1, 7), (1, 4), (4, 1), (7, 4), (10, 1), (13, 4), (13, 7)], fill=RED, outline=INK)
    d.point((4, 4), fill=(255, 200, 200, 255))


def coin(d):
    d.ellipse((2, 2, 13, 13), fill=GOLD, outline=GOLD_D)
    d.ellipse((5, 5, 10, 10), outline=GOLD_D)


def orb(d):
    d.ellipse((1, 1, 14, 14), fill=(250, 180, 60, 255), outline=INK)
    d.ellipse((4, 3, 8, 7), fill=(255, 240, 180, 255))


def deck_icon(d):
    d.rectangle((5, 1, 13, 12), fill=GREY_D, outline=INK)
    d.rectangle((2, 3, 10, 14), fill=BONE, outline=INK)
    d.line((4, 6, 8, 6), fill=GREY_D)
    d.line((4, 9, 8, 9), fill=GREY_D)


def map_icon(d):
    d.polygon([(1, 3), (5, 1), (10, 3), (14, 1), (14, 12), (10, 14), (5, 12), (1, 14)], fill=BONE, outline=INK)
    d.line((5, 1, 5, 12), fill=GREY)
    d.line((10, 3, 10, 14), fill=GREY)
    d.point((7, 7), fill=RED)
    d.point((8, 7), fill=RED)


def ember_icon(d):
    d.polygon([(7, 1), (12, 8), (11, 12), (7, 14), (3, 12), (2, 8)], fill=(255, 120, 50, 255), outline=INK)
    d.polygon([(7, 6), (10, 10), (7, 13), (4, 10)], fill=GOLD)


def skull(d, col=BONE):
    d.ellipse((2, 1, 13, 11), fill=col, outline=INK)
    d.rectangle((5, 10, 10, 14), fill=col, outline=INK)
    d.rectangle((4, 5, 6, 7), fill=INK)
    d.rectangle((9, 5, 11, 7), fill=INK)


def fire(d):
    d.polygon([(7, 1), (12, 8), (12, 12), (3, 12), (3, 8)], fill=(255, 140, 60, 255), outline=INK)
    d.polygon([(7, 5), (10, 9), (10, 12), (5, 12), (5, 9)], fill=GOLD)
    d.line((2, 14, 13, 14), fill=BARK, width=2)


def cart(d):
    d.rectangle((2, 4, 13, 10), fill=BARK, outline=INK)
    d.ellipse((3, 10, 7, 14), fill=GREY_D, outline=INK)
    d.ellipse((9, 10, 13, 14), fill=GREY_D, outline=INK)
    d.rectangle((4, 2, 11, 4), fill=GOLD, outline=INK)


def question(d):
    d.ellipse((1, 1, 14, 14), fill=VIOLET_D, outline=INK)
    d.arc((5, 3, 10, 8), 180, 90, fill=BONE, width=2)
    d.line((8, 8, 8, 10), fill=BONE, width=2)
    d.point((8, 12), fill=BONE)


def chest(d):
    d.rectangle((2, 5, 13, 13), fill=BARK, outline=INK)
    d.rectangle((2, 5, 13, 8), fill=BARK_D, outline=INK)
    d.rectangle((6, 7, 9, 10), fill=GOLD, outline=INK)


def boss_icon(d):
    d.ellipse((1, 2, 14, 14), fill=RED_D, outline=INK)
    for a in range(0, 360, 60):
        x = 7.5 + 7 * math.cos(math.radians(a))
        y = 8 + 7 * math.sin(math.radians(a))
        d.line((7.5, 8, x, y), fill=LEAF_D, width=1)
    d.ellipse((5, 6, 10, 11), fill=RED, outline=INK)


def elite_icon(d):
    skull(d, (230, 180, 120, 255))
    d.polygon([(1, 2), (4, 6), (2, 7)], fill=BONE)
    d.polygon([(14, 2), (11, 6), (13, 7)], fill=BONE)


def leafy(d, col=LEAF, dark=LEAF_D):
    d.ellipse((3, 2, 12, 13), fill=col, outline=INK)
    d.line((4, 12, 11, 3), fill=dark)


# Relics
def r_ember(d):
    ember_icon(d)


def r_shell(d):
    d.ellipse((2, 3, 14, 14), fill=(200, 160, 110, 255), outline=INK)
    d.arc((5, 6, 11, 12), 0, 300, fill=BARK_D)
    d.point((8, 9), fill=BARK_D)


def r_feather(d):
    d.polygon([(13, 1), (10, 8), (4, 13), (2, 12), (7, 6)], fill=(200, 140, 90, 255), outline=INK)
    d.line((2, 14, 12, 2), fill=BARK_D)


def r_honey(d):
    for (x, y) in ((4, 4), (10, 4), (7, 9)):
        d.regular_polygon((x, y, 3), 6, fill=GOLD, outline=GOLD_D)


def r_rue(d):
    d.line((7, 14, 7, 4), fill=LEAF_D)
    for y in (4, 7, 10):
        d.ellipse((2, y - 2, 6, y + 1), fill=LEAF, outline=INK)
        d.ellipse((8, y - 2, 12, y + 1), fill=LEAF, outline=INK)


def r_clover(d):
    for (x, y) in ((4, 4), (10, 4), (4, 10), (10, 10)):
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=LEAF, outline=INK)
    d.point((7, 7), fill=LEAF_L)


def r_sickle(d):
    d.arc((2, 1, 14, 13), 200, 30, fill=GREY, width=2)
    d.line((4, 10, 2, 14), fill=BARK, width=2)


def r_vial(d):
    d.rectangle((6, 1, 9, 4), fill=BONE, outline=INK)
    d.ellipse((3, 4, 12, 14), fill=(160, 220, 255, 200), outline=INK)
    d.ellipse((5, 8, 10, 13), fill=RED)


def r_toad(d):
    d.ellipse((2, 5, 13, 14), fill=TOAD, outline=INK)
    d.ellipse((2, 3, 6, 7), fill=TOAD, outline=INK)
    d.ellipse((9, 3, 13, 7), fill=TOAD, outline=INK)
    d.point((4, 5), fill=INK)
    d.point((11, 5), fill=INK)


def r_lantern(d):
    d.arc((5, 0, 10, 4), 180, 0, fill=GREY)
    d.rectangle((4, 3, 11, 13), fill=(90, 70, 50, 255), outline=INK)
    d.ellipse((6, 5, 9, 11), fill=GOLD)


def r_dice(d):
    d.rectangle((2, 2, 13, 13), fill=BONE, outline=INK)
    for (x, y) in ((5, 5), (10, 10), (7, 7)):
        d.rectangle((x - 1, y - 1, x, y), fill=INK)


def r_pouch(d):
    d.ellipse((2, 4, 13, 14), fill=(150, 100, 60, 255), outline=INK)
    d.rectangle((5, 2, 10, 5), fill=(150, 100, 60, 255), outline=INK)
    d.point((7, 9), fill=GOLD)
    d.point((8, 9), fill=GOLD)


ICONS = [
    ("i-attack", lambda d: sword(d)),
    ("i-block", lambda d: shield(d)),
    ("i-buff", lambda d: arrow_up(d, GOLD)),
    ("i-debuff", lambda d: arrow_down(d, VIOLET)),
    ("s-vuln", lambda d: crack(d, (230, 140, 90, 255))),
    ("s-weak", lambda d: arrow_down(d, (160, 160, 200, 255))),
    ("s-str", lambda d: sword(d, (255, 120, 90, 255))),
    ("s-poison", lambda d: drop(d, (130, 220, 80, 255), LEAF_D)),
    ("s-thorns", spike),
    ("s-regrow", lambda d: leafy(d)),
    ("s-bloom", lambda d: leafy(d, (200, 120, 220, 255), VIOLET_D)),
    ("heart", heart_icon),
    ("gold", coin),
    ("energy", orb),
    ("deck", deck_icon),
    ("map", map_icon),
    ("ember", ember_icon),
    ("n-fight", lambda d: sword(d)),
    ("n-elite", elite_icon),
    ("n-rest", fire),
    ("n-shop", cart),
    ("n-event", question),
    ("n-chest", chest),
    ("n-boss", boss_icon),
    ("r-ember", r_ember),
    ("r-shell", r_shell),
    ("r-feather", r_feather),
    ("r-honey", r_honey),
    ("r-rue", r_rue),
    ("r-clover", r_clover),
    ("r-sickle", r_sickle),
    ("r-vial", r_vial),
    ("r-toad", r_toad),
    ("r-lantern", r_lantern),
    ("r-dice", r_dice),
    ("r-pouch", r_pouch),
]

# --- card pictures, 48x28: a sky by card type and a motif per card

SKY = {
    "attack": ((120, 50, 50), (60, 24, 30)),
    "skill": ((50, 80, 120), (24, 36, 62)),
    "power": ((110, 70, 140), (50, 30, 74)),
    "curse": ((60, 60, 60), (20, 20, 24)),
}


def m_vine(d, rnd):
    pts = [(2 + i * 4, 18 + int(5 * math.sin(i * 0.9))) for i in range(12)]
    d.line(pts, fill=LEAF_D, width=2)
    for (x, y) in pts[1::2]:
        d.polygon([(x, y - 1), (x + 2, y - 6), (x + 3, y - 1)], fill=BONE)


def m_bark(d, rnd):
    d.polygon([(14, 4), (34, 4), (34, 16), (24, 26), (14, 16)], fill=BARK, outline=INK)
    for x in (18, 23, 28):
        d.line((x, 6, x + 1, 18), fill=BARK_D)


def m_nettle(d, rnd):
    for x in (12, 24, 36):
        d.line((x, 27, x, 10), fill=LEAF_D, width=2)
        d.polygon([(x, 8), (x - 6, 14), (x, 13)], fill=LEAF)
        d.polygon([(x, 8), (x + 6, 14), (x, 13)], fill=LEAF)


def m_volley(d, rnd):
    for i in range(3):
        y = 7 + i * 7
        d.line((6 + i * 4, y, 40 + i * 2, y - 3), fill=BONE, width=1)
        d.polygon([(40 + i * 2, y - 5), (44 + i * 2, y - 3), (40 + i * 2, y - 1)], fill=LEAF_D)


def m_sweep(d, rnd):
    d.arc((6, -6, 42, 30), 20, 160, fill=LEAF_L, width=3)
    for x in range(10, 40, 6):
        d.line((x, 4, x + 3, 12), fill=LEAF)


def m_pinecone(d, rnd):
    d.ellipse((18, 6, 30, 24), fill=BARK, outline=INK)
    for y in range(9, 23, 4):
        d.line((19, y, 29, y), fill=BARK_D)


def m_spores(d, rnd):
    d.rectangle((22, 14, 26, 27), fill=BONE, outline=INK)
    d.pieslice((12, 4, 36, 24), 180, 360, fill=RED, outline=INK)
    for _ in range(14):
        x, y = rnd.randrange(4, 44), rnd.randrange(2, 14)
        d.point((x, y), fill=(180, 240, 120, 255))


def m_moss(d, rnd):
    for _ in range(40):
        x, y = rnd.randrange(2, 46), rnd.randrange(14, 27)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=rnd.choice([LEAF, LEAF_D, LEAF_L]))


def m_thistle(d, rnd):
    d.line((24, 27, 24, 12), fill=LEAF_D, width=2)
    d.ellipse((18, 8, 30, 18), fill=LEAF_D, outline=INK)
    for a in range(200, 340, 20):
        x = 24 + 9 * math.cos(math.radians(a))
        y = 10 + 9 * math.sin(math.radians(a))
        d.line((24, 10, x, y), fill=VIOLET, width=1)


def m_root(d, rnd):
    for i in range(5):
        d.line((24, 4, 6 + i * 9, 26), fill=BARK, width=2)
    d.ellipse((18, 2, 30, 10), fill=(200, 200, 120, 255), outline=INK)


def m_harvest(d, rnd):
    d.arc((10, 2, 38, 26), 200, 340, fill=GREY, width=3)
    for x in range(8, 42, 5):
        d.line((x, 27, x, 18), fill=GOLD_D)
        d.ellipse((x - 1, 15, x + 1, 19), fill=GOLD)


def m_mulch(d, rnd):
    for _ in range(30):
        x, y = rnd.randrange(4, 44), rnd.randrange(12, 27)
        d.rectangle((x, y, x + 2, y + 1), fill=rnd.choice([BARK, BARK_D, (90, 60, 40, 255)]))
    d.ellipse((20, 6, 28, 14), fill=LEAF)


def m_crow(d, rnd):
    d.polygon([(10, 16), (22, 10), (34, 12), (40, 8), (38, 14), (30, 18), (18, 20)], fill=INK)
    d.point((34, 11), fill=GOLD)


def m_hornets(d, rnd):
    for _ in range(6):
        x, y = rnd.randrange(6, 40), rnd.randrange(4, 22)
        d.ellipse((x, y, x + 5, y + 3), fill=GOLD, outline=INK)
        d.line((x + 1, y + 1, x + 1, y + 3), fill=INK)


def m_blight(d, rnd):
    d.line((24, 27, 24, 8), fill=BARK_D, width=2)
    d.line((24, 14, 14, 6), fill=BARK_D)
    d.line((24, 12, 34, 4), fill=BARK_D)
    for _ in range(12):
        x, y = rnd.randrange(6, 42), rnd.randrange(4, 26)
        d.point((x, y), fill=(160, 230, 90, 255))


def m_wall(d, rnd):
    for y in range(6, 27, 6):
        for x in range((y // 6) % 2 * 5, 48, 10):
            d.ellipse((x, y - 3, x + 10, y + 5), fill=LEAF_D, outline=INK)


def m_bargain(d, rnd):
    d.ellipse((14, 6, 34, 22), outline=GOLD, width=2)
    d.ellipse((20, 11, 24, 15), fill=GOLD)
    d.ellipse((26, 11, 30, 15), fill=GOLD)
    d.line((19, 19, 29, 19), fill=RED)


def m_bind(d, rnd):
    for i in range(4):
        d.arc((4 + i * 2, 2 + i * 3, 44 - i * 2, 26 - i * 3), i * 40, 200 + i * 40, fill=BARK, width=2)


def m_seeds(d, rnd):
    for _ in range(9):
        x, y = rnd.randrange(6, 42), rnd.randrange(3, 24)
        d.ellipse((x, y, x + 3, y + 4), fill=(220, 190, 120, 255), outline=INK)


def m_grow(d, rnd):
    d.line((24, 27, 24, 6), fill=LEAF_D, width=3)
    for (x, y, s) in ((16, 10, 1), (32, 14, -1), (18, 20, 1)):
        d.ellipse((x - 6, y - 3, x + 6, y + 3), fill=LEAF, outline=INK)


def m_fungal(d, rnd):
    for (x, h) in ((12, 10), (24, 16), (36, 8)):
        d.rectangle((x - 1, 27 - h, x + 1, 27), fill=BONE)
        d.pieslice((x - 7, 22 - h, x + 7, 32 - h), 180, 360, fill=(200, 120, 220, 255), outline=INK)


def m_mail(d, rnd):
    shield(d, LEAF_D, INK)
    for (x, y) in ((22, 8), (26, 12), (22, 16)):
        d.polygon([(x, y), (x + 3, y + 2), (x, y + 4)], fill=BONE)


def m_wildgrowth(d, rnd):
    for i in range(7):
        x = 4 + i * 6
        d.line((x, 27, x + rnd.randrange(-3, 4), 8 + rnd.randrange(0, 8)), fill=LEAF, width=2)


def m_oak(d, rnd):
    d.rectangle((21, 14, 27, 27), fill=BARK, outline=INK)
    d.ellipse((8, 1, 40, 20), fill=LEAF_D, outline=INK)
    d.ellipse((14, 4, 26, 12), fill=LEAF)


def m_hunt(d, rnd):
    d.ellipse((30, 3, 40, 13), fill=BONE)
    for i in range(3):
        x = 6 + i * 10
        d.polygon([(x, 24), (x + 8, 18), (x + 10, 12), (x + 12, 18), (x + 14, 24)], fill=INK)


def m_heartwood(d, rnd):
    for r in range(12, 0, -3):
        d.ellipse((24 - r * 2, 14 - r, 24 + r * 2, 14 + r), outline=shade(BARK, 0.6 + r / 30), width=2)
    d.ellipse((21, 12, 27, 16), fill=RED)


def m_surge(d, rnd):
    for i in range(5):
        d.line((24, 27, 4 + i * 10, 2), fill=LEAF_L, width=1)
    d.ellipse((18, 18, 30, 27), fill=GOLD)


def m_plague(d, rnd):
    for _ in range(25):
        x, y = rnd.randrange(2, 46), rnd.randrange(2, 26)
        d.ellipse((x, y, x + 3, y + 3), fill=rnd.choice([(150, 230, 90, 180), (200, 120, 220, 180)]))


def m_tangle(d, rnd):
    for _ in range(8):
        d.arc((rnd.randrange(0, 30), rnd.randrange(0, 14), rnd.randrange(20, 48), rnd.randrange(14, 28)),
              rnd.randrange(0, 360), rnd.randrange(0, 360), fill=BARK_D, width=2)


def m_regret(d, rnd):
    d.ellipse((16, 4, 32, 20), fill=(90, 90, 110, 255), outline=INK)
    d.line((20, 10, 22, 12), fill=INK)
    d.line((28, 10, 26, 12), fill=INK)
    d.line((22, 17, 26, 16), fill=INK)
    d.point((21, 14), fill=BLUE)


CARD_ART = {
    "lash": ("attack", m_vine), "bark": ("skill", m_bark), "nettle": ("attack", m_nettle),
    "volley": ("attack", m_volley), "sweep": ("attack", m_sweep), "pinecone": ("attack", m_pinecone),
    "spores": ("skill", m_spores), "mossbed": ("skill", m_moss), "thistle": ("skill", m_thistle),
    "sourroot": ("attack", m_root), "harvest": ("attack", m_harvest), "mulch": ("skill", m_mulch),
    "crowcall": ("attack", m_crow), "hornets": ("attack", m_hornets), "blight": ("skill", m_blight),
    "hedgewall": ("skill", m_wall), "bargain": ("skill", m_bargain), "rootbind": ("skill", m_bind),
    "seedfall": ("skill", m_seeds), "overgrowth": ("power", m_grow), "fungal": ("power", m_fungal),
    "thornmail": ("power", m_mail), "wildgrowth": ("skill", m_wildgrowth), "elderoak": ("power", m_oak),
    "wildhunt": ("attack", m_hunt), "heartwood": ("skill", m_heartwood), "surge": ("skill", m_surge),
    "plague": ("skill", m_plague), "tangle": ("curse", m_tangle), "regret": ("curse", m_regret),
}


def card_art(card_id):
    kind, motif = CARD_ART[card_id]
    top, bottom = SKY[kind]
    im = Image.new("RGBA", (48, 28), CLEAR)
    d = ImageDraw.Draw(im)
    for y in range(28):
        k = y / 27
        d.line((0, y, 47, y), fill=tuple(int(top[i] * (1 - k) + bottom[i] * k) for i in range(3)) + (255,))
    motif(d, random.Random(card_id))
    return im


def write_icons():
    names = [n for n, _ in ICONS]
    cols = 12
    rows = (len(ICONS) + cols - 1) // cols
    art_cols = 8
    art_rows = (len(CARD_ART) + art_cols - 1) // art_cols
    w = max(cols * 16, art_cols * 48)
    h = rows * 16 + art_rows * 28
    sheet = Image.new("RGBA", (w, h), CLEAR)
    regions = {}
    for i, (name, draw) in enumerate(ICONS):
        im = Image.new("RGBA", (16, 16), CLEAR)
        draw(ImageDraw.Draw(im))
        x, y = (i % cols) * 16, (i // cols) * 16
        sheet.paste(im, (x, y))
        regions[name] = [x, y, 16, 16]
    for i, cid in enumerate(CARD_ART):
        x, y = (i % art_cols) * 48, rows * 16 + (i // art_cols) * 28
        sheet.paste(card_art(cid), (x, y))
        regions[f"art-{cid}"] = [x, y, 48, 28]
    sheet.save(OUT / "icons.png")
    (OUT / "icons.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")


# --- fighters, pivot at the feet

def witch(d):
    # A hedge witch: a wide hat with a sprig, a green cloak, a staff.
    d.line((40, 12, 36, 62), fill=BARK, width=3)
    d.ellipse((35, 6, 45, 16), fill=LEAF, outline=INK)
    d.polygon([(10, 62), (16, 30), (32, 30), (38, 62)], fill=LEAF_D, outline=INK)
    d.polygon([(16, 46), (24, 34), (32, 46), (24, 62)], fill=(70, 120, 70, 255))
    d.ellipse((17, 20, 31, 34), fill=(240, 210, 180, 255), outline=INK)
    d.point((21, 27), fill=INK)
    d.point((27, 27), fill=INK)
    d.ellipse((6, 16, 42, 24), fill=(60, 44, 60, 255), outline=INK)
    d.polygon([(14, 20), (24, 0), (34, 20)], fill=(60, 44, 60, 255), outline=INK)
    d.line((26, 6, 32, 2), fill=LEAF, width=2)
    d.ellipse((34, 34, 40, 40), fill=(240, 210, 180, 255), outline=INK)


def rat(d):
    d.ellipse((6, 26, 42, 46), fill=GREY_D, outline=INK)
    d.ellipse((30, 22, 48, 38), fill=GREY_D, outline=INK)
    d.ellipse((32, 18, 38, 26), fill=(200, 140, 140, 255), outline=INK)
    d.point((42, 28), fill=RED)
    d.point((43, 28), fill=RED)
    d.line((6, 40, 0, 30), fill=(200, 140, 140, 255), width=2)
    for x in (10, 18, 26):
        d.polygon([(x, 28), (x + 3, 20), (x + 6, 28)], fill=LEAF_D, outline=INK)
    d.line((14, 46, 14, 47), fill=INK, width=2)
    d.line((34, 46, 34, 47), fill=INK, width=2)


def toad(d):
    d.ellipse((4, 18, 52, 48), fill=TOAD, outline=INK)
    d.ellipse((8, 10, 22, 26), fill=TOAD, outline=INK)
    d.ellipse((34, 10, 48, 26), fill=TOAD, outline=INK)
    d.ellipse((12, 14, 18, 20), fill=GOLD)
    d.ellipse((38, 14, 44, 20), fill=GOLD)
    d.line((14, 16, 16, 18), fill=INK)
    d.line((40, 16, 42, 18), fill=INK)
    d.arc((14, 26, 42, 38), 10, 170, fill=TOAD_D, width=2)
    for (x, y) in ((16, 38), (30, 42), (40, 34)):
        d.ellipse((x, y, x + 4, y + 3), fill=TOAD_D)


def wasp(d):
    d.ellipse((4, 4, 20, 16), fill=(220, 230, 255, 160), outline=INK)
    d.ellipse((14, 2, 30, 14), fill=(220, 230, 255, 160), outline=INK)
    d.ellipse((8, 14, 32, 30), fill=GOLD, outline=INK)
    for x in (14, 20, 26):
        d.line((x, 15, x, 29), fill=INK, width=2)
    d.ellipse((28, 14, 38, 24), fill=INK)
    d.point((34, 18), fill=RED)
    d.polygon([(8, 22), (1, 24), (8, 26)], fill=INK)


def golem(d):
    d.rectangle((10, 20, 54, 62), fill=GREY, outline=INK)
    d.rectangle((18, 4, 46, 24), fill=GREY, outline=INK)
    d.rectangle((0, 24, 12, 50), fill=GREY_D, outline=INK)
    d.rectangle((52, 24, 64, 50), fill=GREY_D, outline=INK)
    d.rectangle((24, 12, 28, 16), fill=LEAF_L)
    d.rectangle((36, 12, 40, 16), fill=LEAF_L)
    rnd = random.Random(4)
    for _ in range(40):
        x, y = rnd.randrange(10, 54), rnd.choice([rnd.randrange(4, 10), rnd.randrange(20, 30)])
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=rnd.choice([LEAF, LEAF_D]))


def crow(d):
    d.polygon([(4, 30), (18, 16), (34, 14), (44, 6), (46, 16), (38, 24), (30, 40), (14, 40)], fill=(30, 28, 40, 255), outline=INK)
    d.polygon([(44, 8), (52, 10), (44, 12)], fill=GOLD_D)
    d.ellipse((38, 8, 42, 12), fill=BONE)
    d.line((22, 40, 22, 46), fill=GOLD_D, width=2)
    d.line((28, 40, 28, 46), fill=GOLD_D, width=2)
    d.polygon([(4, 30), (0, 38), (10, 36)], fill=(30, 28, 40, 255))


def boar(d):
    d.ellipse((4, 18, 64, 54), fill=(110, 70, 60, 255), outline=INK)
    d.ellipse((50, 22, 76, 46), fill=(110, 70, 60, 255), outline=INK)
    d.ellipse((66, 32, 78, 42), fill=(180, 120, 110, 255), outline=INK)
    d.polygon([(62, 40), (58, 30), (66, 36)], fill=BONE, outline=INK)
    d.point((60, 28), fill=RED)
    for x in range(8, 52, 7):
        d.polygon([(x, 22), (x + 3, 8 + (x % 3) * 2), (x + 6, 22)], fill=LEAF_D, outline=INK)
    for x in (14, 26, 44, 56):
        d.rectangle((x, 50, x + 5, 62), fill=(80, 50, 44, 255), outline=INK)


def hag(d):
    d.polygon([(10, 70), (18, 30), (42, 30), (50, 70)], fill=(70, 60, 90, 255), outline=INK)
    d.ellipse((20, 18, 40, 38), fill=(150, 180, 120, 255), outline=INK)
    d.polygon([(30, 28), (36, 36), (30, 34)], fill=(130, 160, 100, 255), outline=INK)
    d.point((25, 26), fill=GOLD)
    d.point((34, 26), fill=GOLD)
    d.polygon([(12, 22), (30, 0), (48, 22)], fill=(50, 40, 60, 255), outline=INK)
    d.ellipse((4, 18, 56, 26), fill=(50, 40, 60, 255), outline=INK)
    d.ellipse((44, 46, 62, 64), fill=(60, 60, 60, 255), outline=INK)
    d.ellipse((46, 44, 60, 50), fill=(150, 230, 90, 255))


def heart(d):
    # The Briar Heart: a great knot of thorns with a red heart in it.
    rnd = random.Random(9)
    for _ in range(26):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(30, 54)
        x0, y0 = 60, 66
        d.line((x0, y0, x0 + r * math.cos(a), y0 + r * math.sin(a) * 0.9), fill=rnd.choice([LEAF_D, BARK_D, BARK]), width=4)
    d.ellipse((24, 30, 96, 104), fill=(60, 40, 40, 255), outline=INK)
    d.polygon([(60, 92), (38, 68), (38, 56), (48, 48), (60, 56), (72, 48), (82, 56), (82, 68)], fill=RED, outline=INK)
    d.ellipse((46, 54, 54, 60), fill=(255, 160, 160, 255))
    for _ in range(18):
        a = rnd.uniform(0, math.tau)
        x, y = 60 + 38 * math.cos(a), 66 + 36 * math.sin(a)
        d.polygon([(x, y), (x + 4 * math.cos(a + 1), y + 4 * math.sin(a + 1)), (x + 9 * math.cos(a), y + 9 * math.sin(a))], fill=BONE)
    d.line((60, 104, 60, 120), fill=BARK_D, width=6)


FIGHTERS = [
    ("witch", 48, 64, witch),
    ("rat", 48, 48, rat),
    ("toad", 56, 48, toad),
    ("wasp", 40, 32, wasp),
    ("golem", 64, 64, golem),
    ("crow", 56, 48, crow),
    ("boar", 80, 64, boar),
    ("hag", 64, 72, hag),
    ("heart", 120, 122, heart),
]


def write_fighters():
    w = sum(fw for _, fw, _, _ in FIGHTERS)
    h = max(fh for _, _, fh, _ in FIGHTERS)
    sheet = Image.new("RGBA", (w, h), CLEAR)
    regions = {}
    x = 0
    for name, fw, fh, draw in FIGHTERS:
        im = Image.new("RGBA", (fw, fh), CLEAR)
        draw(ImageDraw.Draw(im))
        sheet.paste(im, (x, 0))
        regions[name] = {"rect": [x, 0, fw, fh], "pivot": [0.5, 1]}
        x += fw
    sheet.save(OUT / "foes.png")
    (OUT / "foes.atlas.json").write_text(json.dumps({"regions": regions}, indent=1) + "\n")


def write_backdrops():
    rnd = random.Random(11)
    im = Image.new("RGBA", (640, 360), CLEAR)
    d = ImageDraw.Draw(im)
    for y in range(360):
        k = y / 359
        d.line((0, y, 639, y), fill=(int(28 + 10 * k), int(40 + 12 * k), int(44 - 10 * k), 255))
    # Far trees, near trees, the ground.
    for layer, (col, n, hmin) in enumerate((((36, 54, 56, 255), 22, 160), ((26, 38, 40, 255), 12, 200))):
        for _ in range(n):
            x = rnd.randrange(-20, 660)
            w = rnd.randrange(10, 22) + layer * 8
            d.rectangle((x, 0, x + w, 250), fill=col)
            for _ in range(3):
                by = rnd.randrange(20, hmin)
                d.line((x + w // 2, by, x + w // 2 + rnd.choice([-1, 1]) * rnd.randrange(20, 50), by - 20), fill=col, width=4)
    d.rectangle((0, 236, 640, 360), fill=(34, 44, 32, 255))
    for _ in range(400):
        x, y = rnd.randrange(0, 640), rnd.randrange(236, 360)
        d.line((x, y, x + rnd.randrange(-2, 3), y - rnd.randrange(2, 6)), fill=rnd.choice([(46, 62, 40, 255), (28, 38, 28, 255)]))
    for _ in range(30):
        x, y = rnd.randrange(0, 640), rnd.randrange(0, 230)
        d.point((x, y), fill=(200, 230, 150, 120))
    im.save(OUT / "wood.png")

    p = Image.new("RGBA", (128, 128), (226, 210, 172, 255))
    d = ImageDraw.Draw(p)
    for _ in range(500):
        x, y = rnd.randrange(0, 128), rnd.randrange(0, 128)
        c = rnd.randrange(200, 226)
        d.point((x, y), fill=(c, c - 16, c - 50, 255))
    p.save(OUT / "parchment.png")

    icon = Image.new("RGBA", (32, 32), CLEAR)
    d = ImageDraw.Draw(icon)
    d.ellipse((2, 2, 29, 29), fill=LEAF_D, outline=INK)
    m_nettle_small = [(16, 28), (16, 8)]
    d.line(m_nettle_small, fill=BONE, width=2)
    d.polygon([(16, 6), (8, 14), (16, 12)], fill=LEAF_L)
    d.polygon([(16, 6), (24, 14), (16, 12)], fill=LEAF_L)
    icon.save(OUT / "icon.png")


RATE = 22050


def write_wav(name, samples):
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def tone(f0, f1, secs, vol=0.25, wave_="sine"):
    n = int(secs * RATE)
    out = []
    ph = 0.0
    for i in range(n):
        k = i / n
        ph += (f0 + (f1 - f0) * k) / RATE
        if wave_ == "square":
            v = 1 if ph % 1 < 0.5 else -1
        elif wave_ == "noise":
            v = random.uniform(-1, 1)
        else:
            v = math.sin(2 * math.pi * ph)
        out.append(vol * v * (1 - k))
    return out


def write_sounds():
    random.seed(7)
    write_wav("click", tone(900, 700, 0.03, 0.12))
    write_wav("swing", tone(300, 1200, 0.08, 0.12, "noise"))
    write_wav("cast", tone(600, 1100, 0.12, 0.15) )
    write_wav("hit", tone(180, 60, 0.12, 0.3, "noise"))
    write_wav("block", tone(700, 500, 0.08, 0.2, "square"))
    write_wav("die", tone(400, 80, 0.3, 0.25, "square"))
    write_wav("shuffle", tone(2000, 1500, 0.1, 0.06, "noise"))
    write_wav("nope", tone(160, 140, 0.12, 0.2, "square"))
    write_wav("coin", tone(1300, 1300, 0.05, 0.15) + tone(1760, 1760, 0.12, 0.15))
    write_wav("heal", tone(523, 784, 0.25, 0.18))
    write_wav("win", tone(523, 523, 0.1, 0.2) + tone(659, 659, 0.1, 0.2) + tone(784, 1046, 0.3, 0.2))
    write_wav("lose", tone(392, 98, 0.9, 0.25, "square"))
    # A slow loop for the wood: a low drone and a four-note figure, 8 s.
    n = 8 * RATE
    notes = [196, 233, 175, 220]
    music = []
    for i in range(n):
        t = i / RATE
        f = notes[int(t // 2) % 4]
        env = math.sin(math.pi * ((t % 2) / 2)) ** 2
        music.append(0.05 * math.sin(2 * math.pi * 49 * t) + 0.07 * env * math.sin(2 * math.pi * f * t)
                     + 0.03 * env * math.sin(2 * math.pi * f * 2 * t))
    write_wav("wood", music)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    write_icons()
    write_fighters()
    write_backdrops()
    write_sounds()
    print("wrote art and sounds under", GAME)
