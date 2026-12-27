"""Draw the coach: a chess knight in seven moods, from friendly (0) to furious (5), and proud (6), in parts that can move.
Also the logo. Writes SVG files for the app and modules for the website."""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE = '#2b1a12'


def mix(a, b, t):
    f = lambda s: [int(s[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(f(a), f(b)))


def path(d, fill='none', stroke=LINE, w=2.6, more=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {more}/>'


def oval(x, y, rx, ry, fill, stroke='none', w=0):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def star(x, y, r):
    pts = ' '.join(f'{x + math.sin(i * math.pi / 5) * r * (1 if i % 2 == 0 else .45):.1f},{y - math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else .45):.1f}' for i in range(10))
    return f'<polygon points="{pts}" fill="#f2c14e" stroke="#a87512" stroke-width="1.6" stroke-linejoin="round"/>'


# Everything is drawn looking right; the app and the website mirror it, so that the coach looks at the board. The parts lie on top of each other in this order;
# the app and the website turn them around the points in PIVOT.
PARTS = ('fire', 'mane', 'body', 'ear', 'jaw', 'head', 'pupil', 'lid', 'brow', 'air')
HEAD = 'M50 25 C56 17 68 16 77 22 C86 28 93 37 103 45 C111 51 113 60 108 66 C104 71 97 70 91 67 C84 64 78 66 71 70 C60 76 47 70 45 56 C43 44 43 33 50 25 Z'

SMILE = HEAD.replace('C104 71 97 70 91 67 C84 64 78 66 71 70', 'C104 72 97 74 90 72.500 C84 71 79 67 76.500 61 C76 66 74 69 71 70')


def curl(x, y, r):
    """A small cloud of steam."""
    return ''.join(oval(x + dx * r, y + dy * r, r * k, r * k, '#ffffff', '#8b979b', 1.4) for dx, dy, k in ((0, 0, .8), (.95, -.25, .62), (.45, -.75, .6))) + \
        oval(x + .4 * r, y - .25 * r, r * .75, r * .6, '#ffffff')


def horse(m):
    """The parts of a face. m: 0 friendly to 5 furious, 6 proud"""
    proud, m = m == 6, m % 6
    glad = m == 0       # the proud one smiles too
    outline = SMILE if glad else HEAD
    t = (0, .07, .2, .42, .68, .92)[m]
    red = lambda c: mix(c, '#e0402a', t)
    coat, shade, light = red('#fbf1dd'), mix(red('#e3cfa9'), '#8d1a12', t * .35), mix(red('#ffffff'), '#ffffff', .3)
    muzzle, hair, sheen = red('#ecd3b4'), mix('#5b3a26', '#2a0d08', t), mix('#83583b', '#5a1a10', t)
    o = dict.fromkeys(PARTS, '')
    if m == 5:      # the mane is on fire
        o['fire'] = (path('M62 20 C60 10 52 8 53 -4 C44 0 42 8 41 13 C37 9 36 4 37 -1 C27 5 27 15 28 21 C23 20 21 16 20 12 C13 21 17 31 19 36 C14 36 12 33 10 30 C7 42 13 50 17 55 C13 56 10 54 8 52 C8 66 17 76 26 82 L46 60 Z', '#f0761a', '#a8330a', 2.2)
                     + path('M56 22 C54 15 49 12 49 6 C44 11 45 17 43 21 C39 19 37 15 36 12 C31 18 34 26 33 30 C29 29 27 27 25 24 C22 32 26 40 27 44 C23 45 20 43 18 41 C18 52 25 60 31 66 L46 50 Z', '#ffd23f', 'none', 0))
    # neck and foot, like a turned piece
    o['mane'] = path('M58 14 C48 9 37 14 32 22 C25 24 21 32 22 40 C16 45 15 54 18 60 C14 67 16 76 21 81 C21 88 27 93 33 93 L52 70 L60 30 Z', hair) + \
        path('M50 17 C40 19 33 27 33 37 M31 41 C25 47 25 56 28 61 M27 65 C24 72 27 79 31 82', w=2, stroke=sheen) if m < 5 else ''
    o['body'] = (path('M36 99 C28 80 28 48 46 30 L72 60 C72 74 84 84 87 99 Z', coat)
                 + path('M36 97 C30 80 30 60 39 42 C38 62 42 82 52 97 Z', shade, 'none', 0)
                 + path('M71 70 C72 80 82 87 85 97 L74 97 C74 88 66 80 62 74 Z', light, 'none', 0)
                 + path('M36 99 C28 80 28 48 46 30 M72 66 C74 78 84 86 87 99')
                 + path('M31 98 H91 Q95 98 95 102 T91 106 H31 Q27 106 27 102 T31 98 Z', coat) + path('M35 101 H56', stroke=light, w=2)
                 + path('M27 106 H95 L101 115 Q102 119 98 119 H24 Q20 119 21 115 Z', coat)
                 + path('M24 113 H99 L100.500 117.500 H21.500 Z', shade, 'none', 0) + path('M27 106 H95 L101 115 Q102 119 98 119 H24 Q20 119 21 115 Z'))
    o['ear'] = path('M46 27 C40 17 41 6 47 0 C55 5 60 14 59 25 Z', coat) + path('M48.500 23 C45.500 16 46 10 48.500 6 C52.500 11 54.500 17 54 23 Z', red('#e2a58e'), 'none', 0)
    if glad:
        o['jaw'] = path('M70 66 C80 73 92 75 103 68 C103 78 94 84 86 81.500 C78 79 73 76 68 71 Z', muzzle) + path('M75 65 C80 71 90 74 100 71 L98 74 L80 73 Z', '#8c2f2a', 'none', 0) + path('M80 71 C86 74 94 74.500 100 72 C98 77.500 91 79.500 86 77 C83 75.500 81 73.500 80 71 Z', '#8c2f2a', 'none', 0) + path('M86 76 C90 74 95 74.500 97 76 C94 78.500 89 78.500 86 76 Z', '#e87a70', 'none', 0)
    else:
        o['jaw'] = path('M66 62 C78 60 90 64 101 66 C102 74 95 79 87 77 C78 75 72 76 64 71 Z', muzzle) + (
            path('M80 66.500 C86 66 93 67 99 69 C97 73 91 74 86 72 Z', '#8c2f2a', 'none', 0) if m < 4 else
            path('M78 65 L100 68 L98 72.500 L79 70.500 Z', '#ffffff', w=1.4) + path('M85 67 L85 71 M91.500 67.500 L91 71.500', w=1.1))
    o['head'] = (path(outline, coat)
                 + path('M45.500 52 C47 70 60 75 71 69.500 C78 65.500 84 63.500 91 66.500 C97 69.500 104 70.500 107.500 65.500 C100 66 96 62 88 60 C76 57 68 65 58 61 C51 58 47 52 46 46 Z', shade, 'none', 0)
                 + path('M91 38 C96 42 101 46 104 49 C110 54 110 61 106 65 C101 69 95 67 91 65 C88 56 88 46 91 38 Z', muzzle, 'none', 0)
                 + path('M56 22 C64 18 72 21 78 26', stroke=light, w=2.6) + path(outline)
                 + (path('M100.500 52.500 C103 51.500 105 53.500 104.500 56', w=2.6) if m < 3 else oval(102, 54.500, 2.6 + m * .25, 2.2 + m * .2, LINE)))
    if m < 5:       # the lock on the forehead
        o['head'] += path('M50 27 C50 16 60 10 70 14 C66 16 65 18 66 20 C70 19 73 20 75 23 C68 23 63 26 60 32 C57 31 55 30 55 27 C53 28 51 28 50 27 Z', hair) + path('M56 22 C58 18 61 17 64 17', stroke=sheen, w=1.8)
    if proud or m == 0:
        o['head'] += oval(72, 53, 5.5, 3.4, '#f0a08a')
    if m >= 3:      # throbbing vein
        o['head'] += path('M52 42 C55 43 56 41 56 38 M59 38.500 C59 41.500 61 43 64 42.500 M64 47 C61 46.500 59 48 59.500 51 M56 51 C56.500 48 54.500 46 52 46.500', stroke='#7d0f0f', w=2)
    if proud:       # eyes closed with a smile
        o['brow'] = path('M66 41 C69 33 78 33 81 41', w=3) + path('M66 30 C69 27 73 27 76 28', w=2.2)
        o['air'] = star(17, 18, 9) + star(93, 12, 11) + star(112, 30, 6.5)
        return o
    white = ('#ffffff', '#ffffff', '#ffffff', '#fff3d6', '#ffe9a8', '#ffe14d')[m]
    o['head'] += oval(74, 38, 8, 9, white, LINE, 2.2)
    r = (5, 4.8, 4.4, 3.7, 3, 2.5)[m]
    o['pupil'] = oval(75.5, 38.500 + m * .3, r, r * 1.12, '#b30f0f' if m == 5 else '#241710') + oval(77.2, 36.500 + m * .3, r * .36, r * .36, '#ffffff')
    o['lid'] = oval(74, 38, 9.4, 10.4, coat) + path('M65.500 38 C69 45 79 45 82.500 38', w=2.6)      # shown for the moment of a blink
    d = (0, 1, 3, 5.5, 7.5, 9)[m]       # lid and brow sink towards the nose
    if m:
        o['brow'] = path(f'M64 27 L64 {33 - d * .3:.1f} L82.500 {30 + d:.1f} L80.500 27 Z', coat, 'none', 0) + path(f'M65 {33 - d * .45:.1f} L83.500 {30.500 + d:.1f}', w=2 + m * .5)
    else:
        o['brow'] = path('M67 26 C70 22.500 76 22.500 80 26', w=2.4)
    if m >= 4:      # steam from the nostrils
        o['air'] = curl(113, 50, 5.5) + (curl(119, 41, 4) + curl(114, 60, 3.6) if m == 5 else '')
    return o


PIVOT = {'head': (50, 62), 'jaw': (66, 65), 'ear': (52, 25), 'eye': (74, 38), 'foot': (60, 118), 'mane': (42, 60)}


def logo():
    """The mark of Ouverture: a knight on four squares. The app and the website put their accent in place of the blue."""
    knight = ('M22 10c10.5 1 16.5 8 16 29H15c0-9 10-6.5 8-21', 'M24 18c.38 2.91-5.55 7.37-8 9-3 2-2.82 4.34-5 4-1.042-.94 1.41-3.04 0-3-1 0 .19 1.23-1 2-1 0-4.003 1-4-4 0-2 6-12 6-12s1.89-1.9 2-3.500'
              'c-.73-.994-.5-2-.5-3 1-1 3 2.500 3 2.500h2s.78-1.992 2.500-3c1 0 1 3 1 3')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="#26507f"/>'
            '<path d="M15 0H32V32H0V15A15 15 0 0 1 15 0zM32 32H64V49A15 15 0 0 1 49 64H32z" fill="#ffffff" fill-opacity=".13"/><g transform="translate(3.6 2.200) scale(1.240)" stroke="#ffffff" stroke-width="1.5" stroke-linejoin="round" fill="#ffffff">'
            + ''.join(f'<path d="{d}"/>' for d in knight) + '</g><g transform="translate(3.6 2.200) scale(1.240)" fill="none" stroke="#26507f" stroke-width="1.6" stroke-linecap="round">'
            '<path d="M27.500 14.500C31 18 33 25 33.300 35"/><path d="M14.600 16.200l1.700-1"/><path d="M9.200 24.800v.2"/></g></svg>\n')


def svg(o):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -8 126 130">' + ''.join(f'<g id="{k}">{v}</g>\n' for k, v in o.items() if v) + '</svg>\n'


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'ouverture/coach_faces'), exist_ok=True)
    for m in range(7):
        with open(os.path.join(ROOT, 'ouverture/coach_faces', f'{m}.svg'), 'w') as f:
            f.write(svg(horse(m)))
    with open(os.path.join(ROOT, 'web/js/faces.js'), 'w') as f:
        f.write('// Written by tools/make_horse.py: the parts of the coach in each mood.\nexport const FACES = ' + json.dumps([{k: v for k, v in horse(m).items() if v} for m in range(7)], separators=(',', ':')) + ';\n')
    for file in ('ouverture/icons/logo.svg', 'share/ouverture.svg', 'web/logo.svg'):
        with open(os.path.join(ROOT, file), 'w') as f:
            f.write(logo())
    with open(os.path.join(ROOT, 'web/js/logo.js'), 'w') as f:
        art = logo().strip().replace('#ffffff', 'var(--on)').replace('#26507f', 'var(--accent)')
        f.write(f'// Written by tools/make_horse.py.\nexport const LOGO = `{art}`;\n')
