"""Tactics puzzles in Lichess format (the first move belongs to the opponent)."""
import os
import random
import sqlite3

THEMES = [
    ('', 'Mixed'), ('middlegame', 'Middlegame'), ('opening', 'Opening tactics'), ('fork', 'Fork'), ('pin', 'Pin'), ('skewer', 'Skewer'),
    ('discoveredAttack', 'Discovered attack'), ('deflection', 'Deflection'), ('attraction', 'Attraction'), ('sacrifice', 'Sacrifice'),
    ('hangingPiece', 'Hanging piece'), ('trappedPiece', 'Trapped piece'), ('defensiveMove', 'Defensive move'),
    ('quietMove', 'Quiet move'), ('kingsideAttack', 'Kingside attack'), ('backRankMate', 'Back-rank mate'),
    ('mateIn1', 'Mate in 1'), ('mateIn2', 'Mate in 2'), ('mateIn3', 'Mate in 3'),
]
END_THEMES = [
    ('endgame', 'All endgames'), ('pawnEndgame', 'Pawn endings'), ('rookEndgame', 'Rook endings'), ('queenEndgame', 'Queen endings'),
    ('bishopEndgame', 'Bishop endings'), ('knightEndgame', 'Knight endings'), ('promotion', 'Promotion'), ('zugzwang', 'Zugzwang'),
]

#          heading, themes; the page Puzzles
GROUPS = [
    ('Tactics', [t for t in THEMES if t[0] and 'ate' not in t[0]]),
    ('Checkmates', [t for t in THEMES if 'ate' in t[0]]),
    ('Endgames', END_THEMES),
]


class Puzzles:
    def __init__(self, path=None):
        path = path or os.path.join(os.path.dirname(__file__), 'data', 'puzzles.sqlite')
        self.db = sqlite3.connect(f'file:{path}?mode=ro&immutable=1', uri=True) if os.path.exists(path) else None

    def counts(self):
        return dict(self.db.execute('select theme, count(*) from theme group by theme')) if self.db else {}

    def total(self):
        return self.db.execute('select count(*) from puzzle').fetchone()[0] if self.db else 0

    def pick(self, theme, rating, seen):
        if not self.db:
            return None
        for span in (120, 250, 500, 3000):
            sql = 'select p.id, p.fen, p.moves, p.rating from puzzle p'
            args = []
            if theme:
                sql += ' join theme t on t.pid = p.rowid and t.theme = ?'
                args.append(theme)
            rows = [r for r in self.db.execute(sql + ' where p.rating between ? and ?', args + [rating - span, rating + span]) if r[0] not in seen]
            if len(rows) >= (5 if span < 3000 else 1):
                return dict(zip(('id', 'fen', 'moves', 'rating'), random.choice(rows)))
        return None
