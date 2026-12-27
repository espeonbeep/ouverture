"""For which players an opening or variation is worth learning: Beginner, Intermediate, Advanced or Master.

Inside, a level is a number on the scale of ratings; on the screen only its name appears.
Every course has a level set by hand in content.py: how much theory and positional
understanding the opening asks for. A named variation starts from the level of its course and
rises with its depth. Where Lichess data exists, it is averaged with the lowest rating band in
which the variation really shows up on the board. See tools/build_levels.py.
"""
import math

TIERS = [(0, 'Beginner'), (1000, 'Intermediate'), (1400, 'Advanced'), (1800, 'Master')]
OWN = [800, 1200, 1600, 2200]       # what is stored when somebody chooses a level for themselves
ABOUT = ['You know the rules and want to learn how to start a game.', 'You see simple tactics and know a few openings.',
         'You play regularly and know your openings well.', 'You play tournaments and want the whole theory.']


def snap(x):
    return int(max(400, min(2400, round(x / 50) * 50)))


def tier(level):
    return max(i for i, t in enumerate(TIERS) if level >= t[0])


def tier_name(i):
    return TIERS[i][1]


def show(level):
    return tier_name(tier(level)) if level else ''


def fits(level, own):
    """Is material of this level right for a player of that level? Harder material comes later."""
    return tier(level) <= tier(own)


def variation(base, extra, seen=None):
    """base: level of the course, extra: plies beyond its starting position, seen: rating band where it becomes common."""
    raw = base + 22 * extra
    return snap(max(base, (raw + max(base, seen)) / 2) if seen is not None else raw + 100)


def line(base, extra, share):
    """A line inside a course: the deeper and the rarer, the later. share: weight relative to the main line."""
    return snap(base + 8 * max(0, extra - 10) + 90 * -math.log10(max(share, 1e-5)))
