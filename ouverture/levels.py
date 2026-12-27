"""From which rating an opening or variation is worth learning.

Every course has a level set by hand in content.py: how much theory and positional
understanding the opening asks for. A named variation starts from the level of its course and
rises with its depth. Where Lichess data exists, it is averaged with the lowest rating band in
which the variation really shows up on the board. See tools/build_levels.py.
"""
import math

TIERS = [(0, 'Beginner', 'up to 800'), (800, 'Novice', '800–1200'), (1200, 'Intermediate', '1200–1600'), (1600, 'Advanced', '1600–2000'), (2000, 'Expert', '2000 and up')]
STRETCH = 150           # material this far above the learner's own rating is still offered


def snap(x):
    return int(max(400, min(2400, round(x / 50) * 50)))


def tier(level):
    return max(i for i, t in enumerate(TIERS) if level >= t[0])


def tier_name(i):
    return f'{TIERS[i][1]}, {TIERS[i][2]}'


def show(level):
    return f'{level}+' if level else ''


def variation(base, extra, seen=None):
    """base: level of the course, extra: plies beyond its starting position, seen: rating band where it becomes common."""
    raw = base + 22 * extra
    return snap(max(base, (raw + max(base, seen)) / 2) if seen is not None else raw + 100)


def line(base, extra, share):
    """A line inside a course: the deeper and the rarer, the later. share: weight relative to the main line."""
    return snap(base + 8 * max(0, extra - 10) + 90 * -math.log10(max(share, 1e-5)))
