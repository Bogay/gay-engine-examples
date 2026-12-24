#!/usr/bin/env python3
"""Writes stallrow/src/05-booths.ys: a booth for every game of the repository with a gallery card.

    python3 stallrow/tools/booths.py      # from the repository's root

A game that doesn't draw whole when another game hosts it gets a closed booth, with why.
The list of those is kept here by hand, from hosting each game for a few seconds.
"""
import glob, os, re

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
ROUND = re.compile(r'3D|first-person|voxel|diorama|toon|island|walk|mesh|building|portal', re.I)
APP = re.compile(r'not a game|\bapp\b|^Post /', re.I)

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
    games.append((float(field(text, 'order') or 999), name, field(text, 'title') or name, genre, kind))
games.sort()

out = ['!ys-0', '', '# The booths, one a game: written by tools/booths.py, not by hand.', '', 'GAMES =::']
for _, name, title, genre, kind in games:
    why = CLOSED.get(name)
    row = "- {id: %s, name: '%s', genre: '%s', kind: %s" % (name, title.replace("'", "''"), genre.replace("'", "''"), kind)
    row += ", why: '%s'}" % why if why else ', dir: ../%s}' % name
    out.append(row)
open('stallrow/src/05-booths.ys', 'w').write('\n'.join(out) + '\n')
print(len(games), 'booths,', sum(1 for g in games if g[1] in CLOSED), 'closed')
