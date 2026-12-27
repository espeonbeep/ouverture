"""Synthesise the sound sets. No recordings are used, so there are no rights to clear.
Usage: make_sounds.py <folder> [<folder> ...]     (needs numpy)

A piece on a wooden board is short and dry: a contact click of a few milliseconds, the piece's own modes,
the low body of the board under it, a tiny second contact as the piece settles, and a little room."""
import os
import sys
import wave

import numpy as np

R = 44100
rng = np.random.default_rng(7)


def at(x, start):
    return np.concatenate([np.zeros(int(R * start)), x])


def mix(*xs):
    out = np.zeros(max(map(len, xs)))
    for x in xs:
        out[:len(x)] += x
    return out


def band(x, lo, hi):
    """Smooth band-pass."""
    f = np.fft.rfftfreq(len(x), 1 / R)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def room(x, amount, tail=.05, tone=3200):
    """Early reflections of a small, soft room."""
    n = int(R * tail * 4)
    ir = band(rng.normal(size=n), 150, tone) * np.exp(-np.arange(n) / (R * tail))
    ir[:int(R * .004)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    size = len(x) + n
    return mix(x, amount * np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size))


def strike(modes, click=.5, lo=900, hi=5200, click_ms=2.2, length=.28):
    """modes: (frequency, level, decay in ms)"""
    t = np.arange(int(R * length)) / R
    out = sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t * 1000 / d) for (f, a, d), p in zip(modes, rng.uniform(0, .6, len(modes))))
    noise = band(rng.normal(size=len(t)), lo, hi) * np.exp(-t * 1000 / click_ms)
    out = out * np.minimum(1, t / .0006) + click * noise / np.abs(noise).max()
    return out


def wood(pitch=1.0, bright=1.0, body=1.0, click=.5):
    return strike([(186 * pitch, .5 * body, 15), (342 * pitch, .7 * body, 13), (588 * pitch, .85, 10), (985 * pitch, .75 * bright, 7.5), (1540 * pitch, .55 * bright, 5),
                   (2420 * pitch, .36 * bright, 3.4), (3700 * pitch, .2 * bright, 2.2)], click * bright)


def place(pitch=1.0, bright=1.0, body=1.0, click=.5, settle=.16):
    """Put a piece down: contact, then it settles."""
    return mix(wood(pitch, bright, body, click), at(settle * wood(pitch * 1.12, bright, .5, click), .024))


def bar(f, level=1.0, ms=190):
    """A soft mallet on a wooden bar, for everything that is a signal and not a move."""
    return level * strike([(f, 1, ms), (f * 2.0, .16, ms * .55), (f * 3.93, .2, ms * .22), (f * 9.2, .05, ms * .08)], .1, 500, 3000, 3, ms / 1000 * 6)


def glass(f, level=1.0, ms=60):
    return level * strike([(f, 1, ms), (f * 1.006, .4, ms * .9), (f * 2.32, .32, ms * .5), (f * 4.25, .13, ms * .25)], .22, 2500, 9000, 1.5, ms / 1000 * 6)


def chip(notes, step=.06):
    """Notes in sequence, square wave with the harsh top taken off."""
    out = []
    for i, f in enumerate(notes):
        n = int(R * step * (2.2 if i == len(notes) - 1 else 1.1))
        t = np.arange(n) / R
        out.append(at(np.sign(np.sin(2 * np.pi * f * t)) * (1 - t * R / n) ** 1.6 * np.minimum(1, t / .001), i * step))
    return band(np.concatenate([mix(*out), np.zeros(500)]), 90, 3800)


def seq(fn, notes, step, **k):
    return mix(*[at(fn(f, **k), i * step) for i, f in enumerate(notes)])


def stone(pitch=1.0, bright=1.0, body=1.0, click=.7):
    """Marble on marble: harder than wood, high and with a short ring."""
    return strike([(410 * pitch, .45 * body, 9), (1130 * pitch, .6, 16), (2210 * pitch, .6 * bright, 20), (3480 * pitch, .38 * bright, 15), (5150 * pitch, .22 * bright, 9)], click * bright, 1500, 8500, 1.4)


def felt(pitch=1.0, bright=1.0, body=1.0, click=.2):
    """A piece with a thick felt foot: nearly only the board."""
    return strike([(142 * pitch, .8 * body, 26), (265 * pitch, .8 * body, 18), (470 * pitch, .4, 10), (820 * pitch, .16 * bright, 6)], click * bright, 300, 1700, 5)


def drum(pitch=1.0, bright=1.0, body=1.0, click=.5):
    """Fingers on a hand drum: the skin starts a little higher than it ends."""
    t = np.arange(int(R * .4)) / R
    f = 168 * pitch * (1 + .5 * np.exp(-t / .018))
    skin = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t / .075) * body
    ring = .35 * np.sin(2 * np.pi * np.cumsum(f * 1.59) / R) * np.exp(-t / .04)
    slap = band(rng.normal(size=len(t)), 700, 4200) * np.exp(-t / .009)
    return (skin + ring + click * bright * slap / np.abs(slap).max()) * np.minimum(1, t / .0008)


def piano(f, level=1.0, ms=260):
    """A soft piano note: many partials, slightly stretched, the high ones die first."""
    parts = [(f * n * np.sqrt(1 + .0004 * n * n), .9 ** n / n ** 1.15, ms / (1 + .32 * (n - 1))) for n in range(1, 11) if f * n < 9000]
    return level * strike(parts, .05, 400, 2500, 4, ms / 1000 * 5)


def snort(rough=1.0, chipped=False):
    """Air through a horse's nostrils: noise that flutters with the lips, falling at the end."""
    t = np.arange(int(R * .62)) / R
    env = np.minimum(1, t / .035) * np.exp(-np.maximum(0, t - .16) / .13)
    flutter = .5 + .5 * np.sin(2 * np.pi * (27 * t - 9 * t * t)) ** 2 if not chipped else (np.sin(2 * np.pi * 24 * t) > 0) * 1.0
    n = rng.normal(size=len(t))
    air = band(n, 500, 2600) * np.exp(-t / .3) + .9 * band(n, 160, 700)
    return air / np.abs(air).max() * env * flutter * rough


def whole(put, tone, low=1.0, ms=160, up=1.0):
    """A complete set from the sound of a piece and that of a note."""
    n = lambda *fs, step=.085, k=1.0, long=1.0: seq(tone, [f * low for f in fs], step, level=k, ms=ms * long)
    return dict(
        move=put(), opponent=put(.86, .75, 1.1, .4 * up), capture=mix(put(1.2, 1.4, .9, .9 * up), at(.85 * put(.92, 1.1, 1.1, .7 * up), .021)),
        castle=mix(put(), at(.95 * put(.88, .9, 1.1), .11)), check=mix(put(1.25, 1.25, .8, .8 * up), at(n(A5, k=.35, long=.6), .06)),
        promote=mix(put(), at(n(G5, C6, E6, step=.065, k=.45), .05)), illegal=mix(put(.62, .3, 1.2, .1), at(.85 * put(.56, .3, 1.2, .1), .09)),
        start=mix(put(.95), at(.8 * put(1.1), .09), at(n(C5, G5, k=.35), .1)), correct=n(E5, A5, step=.075), wrong=n(233, 196, step=.1, long=.7),
        finish=n(C5, E5, G5, C6, long=1.4), end=n(G5, E5, C5, step=.13, long=1.4))


C5, D5, E5, G5, A5, C6, E6 = 523.3, 587.3, 659.3, 784, 880, 1046.5, 1318.5


def more(tone, put, ms, **k):
    """The signals beyond the moves, the same tunes in the voice of each set."""
    n = lambda fs, step, long=1.0, level=1.0: seq(tone, fs, step, level=level, ms=ms * long, **k)
    return dict(mate=mix(put(1.25, 1.3, .9), at(put(.7, 1, 1.3), .07), at(n((C5 / 2, G5 / 2, C5), .012, 2, .55), .1)), draw=n((G5, G5), .16, 1.1), hint=n((E6, C6 * 1.5), .07, .6, .8),
                undo=mix(at(put(.95, .7)[::-1][-int(R * .09):], 0) * .5, at(.7 * put(1.1, .7), .09)), streak=n((C5, E5, G5, C6, E6), .05, .9), goal=mix(n((C5, C5, G5, E5, G5, C6), .1, 1.2), at(n((E5, G5), .01, 2, .5), .5)), snort=snort())


SETS = {
    # short, dry, warm
    'wood': (.08, dict(
        move=place(), opponent=place(.86, .72, 1.1, .42),
        capture=mix(place(1.22, 1.55, .8, .95, 0), at(.85 * place(.94, 1.15, 1.1, .7), .019)),
        castle=mix(place(1.0, .95), at(.95 * place(.88, .9, 1.1), .105)),
        check=mix(place(1.3, 1.35, .75, .75), at(.8 * wood(1.62, 1.2, .5, .6), .062), at(bar(A5, .2, 60), .062)),
        promote=mix(place(), at(seq(bar, (G5, C6, E6), .062, level=.42, ms=110), .05)),
        illegal=mix(wood(.62, .3, 1.2, .16), at(.85 * wood(.56, .3, 1.2, .16), .085)),
        start=mix(place(.95), at(.8 * place(1.1), .09), at(bar(C5, .3, 130), .09)),
        correct=seq(bar, (E5, A5), .075, ms=120), wrong=seq(bar, (233, 196), .1, ms=85),
        finish=mix(seq(bar, (C5, E5, G5, C6), .085, ms=190), at(bar(C5, .5, 260), .255)), end=seq(bar, (G5, E5, C5), .12, ms=190))),
    'glass': (.16, dict(
        move=glass(1180), opponent=glass(990, .85), capture=mix(glass(1480), at(glass(930, .9), .022)), castle=mix(glass(1180), at(glass(1050), .1)),
        check=mix(glass(1180), at(glass(1770, .9, 90), .06)), promote=seq(glass, (1175, 1480, 1760), .06, ms=80), illegal=seq(glass, (392, 370), .08, ms=45),
        start=seq(glass, (880, 1318), .09, ms=90), correct=seq(glass, (988, 1319), .08, ms=110), wrong=seq(glass, (440, 370), .1, ms=80),
        finish=seq(glass, (784, 988, 1175, 1568), .09, ms=150), end=seq(glass, (1175, 988, 784), .12, ms=150))),
    'arcade': (0, dict(
        move=chip((440,)), opponent=chip((370,)), capture=chip((330, 196), .045), castle=chip((440, 554), .07), check=chip((659, 880)), promote=chip((523, 659, 784, 1046), .05),
        illegal=chip((165, 165), .08), start=chip((392, 523), .08), correct=chip((659, 988), .07), wrong=chip((196, 147), .1), finish=chip((523, 659, 784, 1046), .09), end=chip((523, 392, 330), .11))),
}
square = lambda f, level=1.0, ms=90: level * chip((f,), ms / 1000 * .9)
SETS['wood'][1].update(more(bar, place, 150))
SETS['glass'][1].update(more(glass, lambda p=1.0, *a: glass(1180 * p), 100))
SETS['arcade'][1].update(more(square, lambda p=1.0, *a: chip((440 * p,)), 80), snort=band(snort(1, True), 100, 2500))
for name, wet, put, tone, low, ms in (('felt', .1, felt, lambda f, level=1.0, ms=160: band(bar(f, level, ms), 60, 1500), .5, 200), ('stone', .13, stone, glass, 1, 90), ('marimba', .1, wood, lambda f, level=1.0, ms=200: bar(f, level, ms * 1.3), .5, 230),
                                      ('piano', .14, None, piano, .5, 280), ('drum', .1, drum, bar, .5, 150)):
    if name == 'piano':     # every move is a short note, the reply one a third below
        put = lambda p=1.0, b=1.0, body=1.0, click=.5: mix(piano(392 * p, 1, 75), .35 * felt(p))
    if name == 'marimba':
        put = lambda p=1.0, b=1.0, body=1.0, click=.5: mix(bar(330 * p, 1, 70), .3 * wood(p, b))
    SETS[name] = wet, {**whole(put, tone, low, ms), **more(lambda f, tone=tone, low=low, **k: tone(f * low, **k), put, ms)}
LEVEL = dict(mate=1.05, draw=.75, hint=.5, undo=.55, streak=.75, goal=.85, snort=.5, opponent=.8, capture=1.1, illegal=.5, start=.85, correct=.75, wrong=.6, finish=.85, end=.8)


def loudness(x):
    """Loudest 40 ms, with the ear's lower sensitivity for bass."""
    y = band(x, 250, 9000) ** 2
    return np.sqrt(np.convolve(y, np.ones(1764) / 1764).max())


for s, (wet, snd) in SETS.items():
    for name, x in snd.items():
        x = room(x, wet) if wet else x
        x = np.tanh(1.3 * x * .16 * LEVEL.get(name, 1) / loudness(x)) / 1.3      # rounds the hardest peaks
        x *= min(1, .89 / np.abs(x).max())
        n = np.flatnonzero(np.abs(x) > .003)[-1] + 900
        x = np.concatenate([x, np.zeros(900)])[:n]
        x[-900:] *= np.linspace(1, 0, 900)
        for folder in sys.argv[1:]:
            os.makedirs(os.path.join(folder, s), exist_ok=True)
            with wave.open(os.path.join(folder, s, name + '.wav'), 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
                w.writeframes((x * 32767).astype('<i2').tobytes())

# the signal for a right move, climbing a pentatonic scale in a streak
for path in (os.path.join(folder, s, 'correct.wav') for folder in sys.argv[1:] for s in SETS):
    with wave.open(path) as f:
        par, x = f.getparams(), np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(float)
    for i, semi in enumerate((2, 4, 7, 9, 12), 2):
        k = 2 ** (semi / 12)
        with wave.open(path.replace('correct', f'correct{i}'), 'wb') as f:
            f.setparams(par)
            f.writeframes(np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x).astype('<i2').tobytes())
