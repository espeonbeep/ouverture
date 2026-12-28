"""Draw the coach: a chess knight in seven moods, from friendly (0) to furious (5), and proud (6), in parts that can move.
Also the logo. Writes SVG files for the app and modules for the website."""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE = '#33201a'
ACCENT = '#26507f'       # the app and the website put the accent of the theme in its place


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


def shades(name, kind, stops):
    """A gradient over the whole drawing, so that it runs on from part to part."""
    return f'<{kind[0]}Gradient id="{name}" gradientUnits="userSpaceOnUse" {kind[1]}>' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + f'</{kind[0]}Gradient>'


def horse(m):
    """The parts of a face. m: 0 friendly to 5 furious, 6 proud"""
    proud, m = m == 6, m % 6
    glad = m == 0       # the proud one smiles too
    outline = SMILE if glad else HEAD
    t = (0, .07, .2, .42, .68, .92)[m]
    red = lambda c: mix(c, '#e0402a', t)
    coat, shade, deep = red('#f8ead0'), mix(red('#dfc39a'), '#8d1a12', t * .35), mix(red('#c9a679'), '#7a120c', t * .4)
    light = mix(red('#fffdf6'), '#ffffff', .25)
    muzzle, rosy, hair, sheen, dark = red('#f3cdb4'), red('#dda68c'), mix('#6b4026', '#2a0d08', t), mix('#b0744a', '#6a2012', t), mix('#46281a', '#1c0805', t)
    o = dict.fromkeys(('defs',) + PARTS, '')
    line = lambda x1, y1, x2, y2: ('linear', f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"')
    o['defs'] = '<defs>' + shades('grc', line(58, 14, 84, 74), ((0, light), (.45, coat), (1, shade))) + \
        shades('grn', line(30, 70, 84, 82), ((0, deep), (.3, shade), (.62, coat), (.85, light), (1, coat))) + \
        shades('grb', line(20, 0, 102, 0), ((0, deep), (.16, coat), (.34, light), (.62, coat), (1, deep))) + \
        shades('grh', line(44, 10, 18, 88), ((0, sheen), (.5, hair), (1, dark))) + \
        shades('grm', line(100, 42, 98, 80), ((0, mix(muzzle, '#ffffff', .35)), (.55, muzzle), (1, rosy))) + \
        shades('gre', ('radial', 'cx="76" cy="42" r="7"'), ((0, '#b06a2c' if m < 5 else '#ff5a2a'), (.6, '#6a3716' if m < 5 else '#c01810'), (1, '#2a130a' if m < 5 else '#5a0808'))) + \
        shades('grr', line(26, 0, 96, 0), ((0, ACCENT + '" stop-opacity=".78'), (.3, ACCENT + '" stop-opacity=".62'), (.6, ACCENT), (1, ACCENT))) + '</defs>'
    if m == 5:      # the mane is on fire
        o['fire'] = (path('M62 20 C60 10 52 8 53 -4 C44 0 42 8 41 13 C37 9 36 4 37 -1 C27 5 27 15 28 21 C23 20 21 16 20 12 C13 21 17 31 19 36 C14 36 12 33 10 30 C7 42 13 50 17 55 C13 56 10 54 8 52 C8 66 17 76 26 82 L46 60 Z', '#f0761a', '#a8330a', 2.2)
                     + path('M56 22 C54 15 49 12 49 6 C44 11 45 17 43 21 C39 19 37 15 36 12 C31 18 34 26 33 30 C29 29 27 27 25 24 C22 32 26 40 27 44 C23 45 20 43 18 41 C18 52 25 60 31 66 L46 50 Z', '#ffd23f', 'none', 0))
    else:           # locks that fall over each other
        o['mane'] = path('M59 13 C50 6 38 9 33 17 C24 18 18 26 20 35 C13 40 12 49 16 56 C11 63 13 73 19 78 C18 87 25 94 34 94 C40 95 45 90 47 84 L56 60 L60 30 Z', 'url(#grh)', LINE, 2.4) + \
            path('M51 13 C42 15 35 22 34 32 M33 18 C36 20 38 22 39 25 M20 36 C25 34 30 35 33 38 M31 37 C24 43 23 51 26 57 M16 57 C21 54 26 55 30 58 M27 59 C22 67 23 75 27 81 M19 78 C24 75 29 76 33 80', w=1.9, stroke=dark) + \
            path('M46 13.500 C41 15 37 18 35.500 22 M26 24 C23.500 27 22.500 30 23 33 M20 43 C17.500 47 17.500 50 19 53 M18 64 C16.500 68 17.500 72 20 75 M24 84 C26 88 29 90 33 90.500', w=2, stroke=sheen)
    o['body'] = (path('M36 99 C28 80 28 48 46 30 L72 60 C72 74 84 84 87 99 Z', 'url(#grn)', 'none', 0)
                 + path('M47 66 C56 76 66 74 71 68 C72 78 79 86 83 92 C70 90 55 82 47 66 Z', deep, 'none', 0, 'fill-opacity=".45"')          # shadow of the head
                 + path('M36 99 C28 80 28 48 46 30 M72 66 C74 78 84 86 87 99')
                 + path('M33 92.500 H87.500 Q91 92.500 91 96 T87.500 99.500 H33 Q29.500 99.500 29.500 96 T33 92.500 Z', 'url(#grr)', LINE, 2.4)     # ring in the colour of the theme
                 + path('M35 95 H58', stroke='#ffffff', w=1.8, more='stroke-opacity=".55"')
                 + path('M29 99.500 H93 Q97 99.500 97 103.500 T93 107.500 H29 Q25 107.500 25 103.500 T29 99.500 Z', 'url(#grb)')
                 + path('M27 107.500 H95 L101 115 Q102 119 98 119 H24 Q20 119 21 115 Z', 'url(#grb)') + path('M24 114.500 H98', stroke=deep, w=1.6, more='stroke-opacity=".7"'))
    o['ear'] = path('M45 28 C38 17 39 5 46 -2 C55 3 61 13 60 26 Z', 'url(#grc)') + path('M49 24 C45 16 45 9 47.500 4.500 C52.500 9.500 55 16.500 54.500 23.500 Z', rosy, 'none', 0)
    tongue = path('M86 76 C90 73.500 95 74 97 76 C94 78.800 89 78.800 86 76 Z', '#ee8a80', 'none', 0)
    if glad:
        o['jaw'] = path('M70 66 C80 73 92 75 103 68 C103 78 94 84 86 81.500 C78 79 73 76 68 71 Z', 'url(#grm)') + path('M75 65 C80 71 90 74 100 71 L98 74 L80 73 Z', '#7a2622', 'none', 0) + path('M80 71 C86 74 94 74.500 100 72 C98 77.500 91 79.500 86 77 C83 75.500 81 73.500 80 71 Z', '#7a2622', 'none', 0) + tongue
    else:
        o['jaw'] = path('M66 62 C78 60 90 64 101 66 C102 74 95 79 87 77 C78 75 72 76 64 71 Z', 'url(#grm)') + (
            path('M80 66.500 C86 66 93 67 99 69 C97 73 91 74 86 72 Z', '#7a2622', 'none', 0) if m < 4 else
            path('M78 65 L100 68 L98 72.500 L79 70.500 Z', '#ffffff', w=1.4) + path('M85 67 L85 71 M91.500 67.500 L91 71.500', w=1.1))
    o['head'] = (path(outline, 'url(#grc)', 'none', 0)
                 + path('M45.500 52 C47 70 60 75 71 69.500 C78 65.500 84 63.500 91 66.500 C97 69.500 104 70.500 107.500 65.500 C100 66 96 62 88 60 C76 57 68 65 58 61 C51 58 47 52 46 46 Z', deep, 'none', 0, 'fill-opacity=".5"')
                 + path('M90 36.500 C95 40.500 100 43.500 103.500 46 C111 51 112 60 107.500 65 C103 69.500 96 68 90.500 65.500 C86.500 56 86.500 45 90 36.500 Z', 'url(#grm)', 'none', 0)
                 + path('M57 21.500 C64 18 71 19.500 77 24 C83 28 88 34 93 38', stroke='#ffffff', w=2.4, more='stroke-opacity=".75"') + path(outline)
                 + (path('M100 53.500 C101.500 50.500 105.500 51.500 105 55', LINE, LINE, 1.8) if m < 3 else oval(102, 54.500, 2.6 + m * .25, 2.2 + m * .2, LINE)))
    if m < 5:       # the lock on the forehead
        o['head'] += path('M48 28 C46 15 58 6 71 11 C67 13 66 15.500 67 17.500 C72 16.500 76 19 78 23 C71 22.500 65 25.500 62 33 C58 31 56 29.500 56 26.500 C53 28.500 50.500 29 48 28 Z', 'url(#grh)', LINE, 2.2) + path('M54 22 C56 16.500 60 14 65 13.500 M61 26 C63.500 22.500 67 20.500 71 20.500', stroke=sheen, w=1.8)
    if proud or m <= 1:
        o['head'] += oval(69, 54.500, 6.4, 3.8, '#f2937f" fill-opacity=".55')
    if m >= 3:      # throbbing vein
        o['head'] += path('M52 42 C55 43 56 41 56 38 M59 38.500 C59 41.500 61 43 64 42.500 M64 47 C61 46.500 59 48 59.500 51 M56 51 C56.500 48 54.500 46 52 46.500', stroke='#7d0f0f', w=2)
    if proud:       # eyes closed with a smile
        o['brow'] = path('M65 41.500 C68 32 79 32 82 41.500', w=3) + path('M65 40 L62 38 M67 36.500 L64.500 34', w=1.8) + path('M66 28 C69 25 74 25 77 27', stroke=dark, w=2.8)
        o['air'] = star(15, 12, 8) + star(95, 10, 10.5) + star(113, 28, 6.5)
        return o
    white = ('#ffffff', '#ffffff', '#ffffff', '#fff3d6', '#ffe9a8', '#ffe14d')[m]
    o['head'] += oval(74, 38.500, 9, 10.2, white, LINE, 2.2) + path('M66 34 C68.500 30 79.500 30 82 34 C79 32.600 69 32.600 66 34 Z', '#8a7866', 'none', 0, 'fill-opacity=".35"')
    r = (6.4, 6.1, 5.6, 4.6, 3.7, 3.1)[m]
    y = 39.500 + m * .3
    o['pupil'] = oval(75.6, y, r, r * 1.14, 'url(#gre)') + oval(75.8, y, r * .56, r * .66, '#120805') + oval(78, y - r * .42, r * .34, r * .36, '#ffffff') + oval(73.4, y + r * .5, r * .17, r * .17, '#ffffff" fill-opacity=".85')
    o['lid'] = oval(74, 38.500, 10.4, 11.6, 'url(#grc)') + path('M64.500 39 C68.500 46.500 79.500 46.500 83.500 39', w=2.6)      # shown for the moment of a blink
    d = (0, 1, 3, 5.5, 7.5, 9)[m]       # lid and brow sink towards the nose
    if m:
        o['brow'] = path(f'M63 26 L63 {33 - d * .3:.1f} L84 {29.500 + d:.1f} L81.500 26 Z', 'url(#grc)', 'none', 0) + path(f'M64 {33 - d * .45:.1f} L84.500 {30 + d:.1f}', stroke=dark, w=2.6 + m * .5)
    else:
        o['brow'] = path('M66 24.500 C69.500 21 77 21 81.500 25', stroke=dark, w=2.8) + path('M66 33.500 L63 31.500 M68 30.500 L65.500 28', w=1.7)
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
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -8 126 130">' + o['defs'] + ''.join(f'<g id="{k}">{v}</g>\n' for k, v in o.items() if v and k != 'defs') + '</svg>\n'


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
