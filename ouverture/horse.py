"""The coach's body: a chess knight in parts (coach_faces/, drawn by tools/make_horse.py) and how the parts move. The website has the same movements in web/css/app.css."""
import math
import os
import re
from types import SimpleNamespace

from PyQt6.QtCore import QRectF
from PyQt6.QtSvg import QSvgRenderer

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coach_faces')
BOX = 0, -8, 126, 130                   # the view box of the drawings
PIVOT = {'head': (50, 62), 'jaw': (66, 65), 'ear': (52, 25), 'eye': (74, 38), 'foot': (60, 118), 'mane': (42, 60)}
LAST = {'nod': 750, 'angry': 900, 'proud': 1300, 'think': 1800, 'win': 1700, 'sad': 2000, 'hello': 900, 'poke': 600}       # milliseconds
_faces = {}


def face(mood, ring='#26507f'):
    """The parts of a face. ring: colour of the ring around the neck"""
    if (mood, ring) not in _faces:
        with open(os.path.join(HOME, f'{mood}.svg'), encoding='utf-8') as f:
            t = f.read().replace('#26507f', ring)
        top = t[:t.index('</defs>') + 7]
        _faces[mood, ring] = {k: QSvgRenderer((top + g + '</svg>').encode()) for k, g in re.findall(r'<g id="(\w+)">(.*?)</g>', t, re.S)}
    return _faces[mood, ring]


def _swing(t, times):
    """There and back, `times` times, fading out. t: 0 to 1"""
    return math.sin(t * math.pi * 2 * times) * (1 - t)


def _hold(t, edge=.2):
    """Up, stay, down."""
    x = min(1, t / edge, (1 - t) / edge)
    return x * x * (3 - 2 * x)


def pose(now, act='', t=0.0, talk=0.0, blink=False, twitch=0.0, look=0.0, rage=0):
    """Angles in degrees and shifts in units of the drawing. now: seconds, t: how far the action is, talk: how far the mouth opens"""
    s = SimpleNamespace(x=0, y=0, squash=1 + .008 * math.sin(now * 1.75), head=.9 * math.sin(now * 1.75 - .6), ear=-14 * twitch, jaw=13 * talk, eye=(-3.6 * look, .4 * look), blink=blink, air=(now / 1.5) % 1, flame=now)
    s.head -= 1.6 * talk
    if act == 'nod':
        s.head += 11 * abs(math.sin(t * math.pi * 2)) * (1 - t * .5); s.ear += 6 * _swing(t, 2)
    elif act == 'angry':
        s.x = _swing(t, 3 + rage) * (2 + rage); s.head += -9 * _hold(t, .15) + 3 * _swing(t, 5); s.jaw += (6 + 2 * rage) * _hold(t, .12); s.ear -= 26 * _hold(t, .1)
    elif act in ('proud', 'win'):
        hops = 1 if act == 'proud' else 2
        u = min(1, t * 1.25) * hops
        h = abs(math.sin(u * math.pi)) if u < hops else 0
        s.y = -11 * h; s.squash += .05 * h - (.07 * _hold((u % 1) / .25, .5) if u < hops and u % 1 < .25 else 0)
        s.head -= 9 * _hold(t, .15); s.jaw += 5 * _hold(t, .15); s.ear += 8 * _swing(t, 3)
    elif act == 'think':
        s.head -= 7 * _hold(t); s.eye = (-1.5 * _hold(t), -4 * _hold(t)); s.ear += 12 * _swing(t, 3)
    elif act == 'sad':
        s.head += 10 * _hold(t); s.eye = (0, 3 * _hold(t)); s.ear -= 20 * _hold(t)
    elif act == 'hello':
        s.y = 26 * (1 - min(1, t * 2.2)) ** 2; s.head += 8 * _swing(t, 2)
    elif act == 'poke':
        s.y = -5 * math.sin(min(1, t * 2) * math.pi); s.ear += 22 * _swing(t, 3)
    return s


def paint(p, mood, s, x, y, w, ring='#26507f'):
    """Draw the horse w pixels wide with its corner at x, y. The parts are drawn looking right; the horse looks left, at its words and the board."""
    parts = face(mood, ring)
    k = w / BOX[2]
    p.save()
    p.translate(x + w, y); p.scale(-k, k); p.translate(-BOX[0], -BOX[1])
    box = QRectF(*BOX)

    def turn(name, angle, sx=1.0, sy=1.0):
        a, b = PIVOT[name]
        p.translate(a, b); p.rotate(angle); p.scale(sx, sy); p.translate(-a, -b)

    def draw(name):
        if name in parts:
            parts[name].render(p, box)

    p.translate(s.x, s.y)
    turn('foot', 0, 2 - s.squash, s.squash)
    p.save(); turn('mane', s.head * .55, 1 + .035 * math.sin(s.flame * 13), 1 + .06 * math.sin(s.flame * 9)); draw('fire'); p.restore()
    p.save(); turn('mane', s.head * .55); draw('mane'); p.restore()
    draw('body')
    p.save()
    turn('head', s.head)
    p.save(); turn('ear', s.ear); draw('ear'); p.restore()
    p.save(); turn('jaw', max(0, s.jaw)); draw('jaw'); p.restore()
    draw('head')
    p.save(); p.translate(*s.eye); draw('pupil'); p.restore()
    if s.blink and mood != 6:
        draw('lid')
    p.save(); p.translate(0, min(0, s.eye[1]) * .5); draw('brow'); p.restore()
    p.restore()
    if mood == 6:           # the stars twinkle
        p.setOpacity(.72 + .28 * math.sin(s.flame * 4)); draw('air')
    elif 'air' in parts:    # steam drifts off
        p.setOpacity(max(0, math.sin(s.air * math.pi))); p.translate(s.air * 7, -s.air * 6); draw('air')
    p.restore()
