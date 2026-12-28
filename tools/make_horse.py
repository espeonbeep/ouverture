"""Draw the coach: a chess knight in seven moods, from friendly (0) to furious (5), and proud (6), in parts that can move.
Also the logo. Writes SVG files for the app and modules for the website."""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE = '#000000'
W = 1.5                  # of the outline
ACCENT = '#26507f'       # the app and the website put the accent of the theme in its place


def mix(a, b, t):
    f = lambda s: [int(s[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(f(a), f(b)))


def path(d, fill='none', stroke=LINE, w=W, more=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {more}/>'


def oval(x, y, rx, ry, fill, stroke='none', w=0):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def star(x, y, r):
    pts = ' '.join(f'{x + math.sin(i * math.pi / 5) * r * (1 if i % 2 == 0 else .45):.1f},{y - math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else .45):.1f}' for i in range(10))
    return f'<polygon points="{pts}" fill="#f2c14e" stroke="#a87512" stroke-width="1.6" stroke-linejoin="round"/>'


# The coach is the knight of the default set as it stands on the board (Colin M. L. Burnett, GPL-2.0-or-later), cut into neck, chin and head so that it can move.
# It is in its own small coordinates and looks left. place() makes it large and turns it to the right; the app and the website mirror it again, so that the coach
# looks at the board. The parts lie on top of each other in this order; the app and the website turn them around the points in PIVOT.
PARTS = ('fire', 'body', 'jaw', 'head', 'pupil', 'lid', 'brow', 'air')
CHEEK = 'M24 18c.38 2.91-5.55 7.37-8 9'
FACE = 'c-1 0 .19 1.23-1 2-1 0-4.003 1-4-4 0-2 6-12 6-12s1.89-1.900 2-3.500c-.73-.994-.5-2-.5-3 1-1 3 2.500 3 2.500h2s.78-1.992 2.500-3c1 0 1 3 1 3'
CHIN = 'M16 27c-3 2-2.820 4.340-5 4-1.042-.940 1.410-3.040 0-3'


def place(x):
    return f'<g transform="matrix(-3.2 0 0 3.2 129.6 -5.8)">{x}</g>' if x else ''


def horse(m):
    """The parts of a face: colour, eye and brow tell the mood. m: 0 friendly to 5 furious, 6 proud"""
    proud, m = m == 6, m % 6
    coat = mix('#ffffff', '#e23a24', (0, .1, .3, .55, .8, 1)[m])
    o = dict.fromkeys(PARTS, '')
    if m == 5:      # the mane is on fire
        o['fire'] = path('M17 11 C15 6 18 4 17 -1 C21 1 22 4 23 6 C24 3 26 2 26 -1 C30 2 29 6 31 9 C33 8 34 6 34 4 C38 9 35 13 37 17 C38.500 16 39 15 39.500 13 C42 19 39 23 40 28 L36 30 L22 12 Z', '#f08a1c', '#c2410c', .9) + \
            path('M20 10 C19 7 21 6 20.500 3.500 C24 5 24 8 26 9.500 C27 8 27.500 7 27.500 5.500 C30 8 29 11 31.500 13 C32.500 12.500 33 11.500 33.500 10.500 C35.500 15 33.500 17 36 21 L34 24 Z', '#ffd23f', 'none', 0)
    o['body'] = path('M23 10 L17 11 L18 21 L24 20 Z', coat, 'none', 0) + path('M19.500 9.900 L22 10')      # under the head, so that no gap opens when it nods
    o['body'] += path('M22 10c10.500 1 16.500 8 16 29H15c0-9 10-6.500 8-21', coat)
    o['jaw'] = path(CHIN + ' L10.800 26.500 L13 22 L18.500 25.200 Z', coat, 'none', 0) + path(CHIN)       # goes down when the coach speaks
    o['head'] = path(CHEEK + 'L14.300 25.500 L11 28' + FACE + ' Z', coat, 'none', 0) + path(CHEEK) + path('M11 28' + FACE) + oval(9, 25.500, .85, .85, LINE)
    if proud:       # eye closed with a smile
        o['brow'] = path('M12.700 17 C13.300 14.700 16.200 14.700 16.800 17', w=1.2)
        o = {k: place(v) for k, v in o.items()}
        o['air'] = star(44, 6, 8.5) + star(106, 14, 10) + star(118, 36, 6)
        return {'defs': '', **o}
    o['pupil'] = f'<ellipse cx="14.7" cy="16" rx="1.05" ry="1.9" fill="{LINE}" transform="rotate(30 14.700 16)"/>'
    o['lid'] = oval(14.700, 16, 2, 2.1, coat) + path('M13 16.200 C13.900 17.300 15.500 17.300 16.400 16.200', w=1)      # shown for the moment of a blink
    if m > 1:       # the brow comes down to the eye
        d = (0, 0, 0, .7, 1.2, 1.6)[m]
        o['brow'] = path(f'M13.500 {13.300 + d:.1f} L18.200 {13.100 - d * .5:.1f}', w=(0, 0, 1, 1.2, 1.45, 1.6)[m])
    if m >= 4:      # steam from the nostril
        o['air'] = oval(2.2, 22.6, 2.5, 1.9, '#ffffff', '#8b979b', .7) + oval(-.6, 20.2, 1.8, 1.5, '#ffffff', '#8b979b', .7) + (oval(1.6, 26.8, 1.9, 1.4, '#ffffff', '#8b979b', .7) if m == 5 else '')
    return {'defs': '', **{k: place(v) for k, v in o.items()}}


PIVOT = {'head': (53, 54), 'jaw': (78, 80), 'ear': (62, 20), 'eye': (80, 50), 'foot': (46, 118), 'mane': (40, 90)}


def logo():
    """The mark of Ouverture: a knight on four squares. The app and the website put their accent in place of the blue."""
    knight = ('M22 10c10.5 1 16.5 8 16 29H15c0-9 10-6.5 8-21', 'M24 18c.38 2.91-5.55 7.37-8 9-3 2-2.82 4.34-5 4-1.042-.94 1.41-3.04 0-3-1 0 .19 1.23-1 2-1 0-4.003 1-4-4 0-2 6-12 6-12s1.89-1.9 2-3.500'
              'c-.73-.994-.5-2-.5-3 1-1 3 2.500 3 2.500h2s.78-1.992 2.500-3c1 0 1 3 1 3')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="#26507f"/>'
            '<path d="M15 0H32V32H0V15A15 15 0 0 1 15 0zM32 32H64V49A15 15 0 0 1 49 64H32z" fill="#ffffff" fill-opacity=".13"/><g transform="translate(3.6 2.200) scale(1.240)" stroke="#ffffff" stroke-width="1.5" stroke-linejoin="round" fill="#ffffff">'
            + ''.join(f'<path d="{d}"/>' for d in knight) + '</g><g transform="translate(3.6 2.200) scale(1.240)" fill="none" stroke="#26507f" stroke-width="1.6" stroke-linecap="round">'
            '<path d="M27.500 14.500C31 18 33 25 33.300 35"/><path d="M14.600 16.200l1.700-1"/><path d="M9.200 24.800v.2"/></g></svg>\n')


def svg(o):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -15 126 137"><defs>' + o['defs'] + '</defs>' + ''.join(f'<g id="{k}">{v}</g>\n' for k, v in o.items() if v and k != 'defs') + '</svg>\n'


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
