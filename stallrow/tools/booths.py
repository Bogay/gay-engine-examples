#!/usr/bin/env python3
"""Writes stallrow/src/05-booths.ys: a booth for every game of the repository with a gallery card.

    python3 stallrow/tools/booths.py      # from the repository's root

A booth's sign wears the game's icon (copied to stallrow/assets/icon-<game>.png) and its main
colour: the strongest hue of the icon (needs Pillow), or for a game without an icon the one in
COLOURS, taken the same way from a screenshot of the game.

A game that doesn't draw whole when another game hosts it gets a closed booth, with why.
The list of those is kept here by hand, from hosting each game for a few seconds.
"""
import colorsys, glob, os, re, shutil
from collections import Counter

CLOSED = {
    'celmere': 'draws into an image', 'wordhenge-3d': 'draws into an image',
    'shader-moebius': 'draws into an image', 'hollowpane': 'draws into an image',
    'dustline': 'makes meshes as it runs', 'eaveline': 'makes meshes as it runs',
    'glimmerward': 'makes meshes as it runs', 'halcyard': 'makes meshes as it runs',
    'lanternfold': 'makes meshes as it runs', 'skerrywind': 'makes meshes as it runs',
    'tidecairn': 'makes meshes as it runs', 'gaugeloft': 'asks for what a booth has not',
    'siftglass': 'does not start in a booth', 'wayglass': 'does not start in a booth',
    'weftwork': 'does not start in a booth',
}
COLOURS = {
    'celmere': '#c17e66',
    'fernreach': '#998544',
    'gatehouse': '#997d3c',
    'gaugeloft': '#995b68',
    'gearyard': '#81b36a',
    'lanternfold': '#be9f72',
    'lectern': '#997953',
    'quirewell': '#8a7f96',
    'rulewright': '#597399',
    'shader-force-field': '#b8966e',
    'shader-gooch': '#ca9f79',
    'shader-hatch': '#bca471',
    'shader-hatch-mesh': '#bca671',
    'shader-kuwahara': '#c89d78',
    'shader-moebius': '#d5bf7f',
    'shader-pixel-dither': '#c2aa74',
    'shader-watercolor': '#ba9e70',
    'shoalglass': '#357599',
    'siftglass': '#5b6d99',
    'tallowdeep': '#a59055',
    'thistlebout': '#99835b',
    'thrumwood': '#5e995b',
    'wayglass': '#c05449',
    'wordhenge': '#bc8d6d',
    'wordhenge-3d': '#995b75',
}
ROUND = re.compile(r'3D|first-person|voxel|diorama|toon|island|walk|mesh|building|portal', re.I)
APP = re.compile(r'not a game|\bapp\b|^Post /', re.I)
PROPS = [  # what stands on a booth's counter, by the game's genre
    ('paints', re.compile(r'^Post /|^Mesh /|whiteboard|toon|showcase|diorama', re.I)),
    ('cogs', re.compile(r'factory|strategy|tower defense|tactics', re.I)),
    ('books', re.compile(r'puzzle|notes|deck|presenter|data|terminal|\\bapp\\b|library|adventure', re.I)),
    ('plants', re.compile(r'farming|island|building|walk|voxel|sandbox', re.I)),
]

def main_colour(path):
    """The strongest hue of a picture, softened to sit on a cream sign."""
    from PIL import Image
    im = Image.open(path).convert('RGBA')
    im.thumbnail((96, 96))
    weight, total = Counter(), {}
    for r, g, b, a in im.getdata():
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if a < 128 or v < 0.25 or s < 0.25:
            continue
        k = int(h * 36) % 36
        weight[k] += s * v
        t = total.setdefault(k, [0, 0, 0, 0])
        t[0] += r; t[1] += g; t[2] += b; t[3] += 1
    if not weight:
        return '#8a7f96'
    t = total[weight.most_common(1)[0][0]]
    h, s, v = colorsys.rgb_to_hsv(t[0] / t[3] / 255, t[1] / t[3] / 255, t[2] / t[3] / 255)
    r, g, b = colorsys.hsv_to_rgb(h, min(max(s, 0.4), 0.65), min(max(v, 0.6), 0.85))
    return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))

def field(text, key):
    m = re.search(r'^%s:\s*(.+)$' % key, text, re.M)
    return m.group(1).strip().strip('"\'') if m else ''

games = []
for card in glob.glob('*/gallery.yaml'):
    name = os.path.dirname(card)
    if name == 'stallrow':
        continue
    text = open(card).read()
    genre = re.sub(r'\s*\(.*\)$', '', field(text, 'genre'))
    kind = 'awning' if APP.search(field(text, 'genre')) else 'round' if ROUND.search(genre) else 'gable'
    icon = name + '/assets/icon.png'
    if os.path.exists(icon):
        shutil.copyfile(icon, 'stallrow/assets/icon-%s.png' % name)
    ink = main_colour(icon) if os.path.exists(icon) else COLOURS.get(name, '#8a7f96')
    games.append((float(field(text, 'order') or 999), name, field(text, 'title') or name, genre, kind, ink, os.path.exists(icon)))
games.sort()

out = ['!ys-0', '', '# The booths, one a game: written by tools/booths.py, not by hand.', '', 'GAMES =::']
for _, name, title, genre, kind, ink, icon in games:
    why = CLOSED.get(name)
    row = "- {id: %s, name: '%s', genre: '%s', kind: %s" % (name, title.replace("'", "''"), genre.replace("'", "''"), kind)
    prop = next((p for p, r in PROPS if r.search(genre)), 'cup')
    row += ', prop: %s' % prop
    row += ", ink: '%s'%s" % (ink, ', icon: true' if icon else '')
    row += ", why: '%s'}" % why if why else ', dir: ../%s}' % name
    out.append(row)
open('stallrow/src/05-booths.ys', 'w').write('\n'.join(out) + '\n')
print(len(games), 'booths,', sum(1 for g in games if g[1] in CLOSED), 'closed')
