"""Access to the opening database and construction of the courses."""
import json
import os
import sqlite3
import unicodedata
import zlib
from collections import namedtuple

import chess
import chess.polyglot

from . import levels, names

Edge = namedtuple('Edge', 'uci san child w d l src li cp comment')
SRC_LICHESS, SRC_ECOJSON, SRC_GAMES, SRC_USER = 1, 2, 4, 8
MIN_SHARE = 0.02        # opponent's replies from this share on become part of a course
MIN_CLUB = 0.04         # likewise if club players on Lichess play it this often
MAX_DEPTH = 26          # plies
FULL, MOST = 12, 15        # lines in a chapter before it is divided, chapters of a course
MIN_OWN = 3             # a line has at least this many moves of the learner, counted from the start of the game


_KEYS = [chess.polyglot.POLYGLOT_RANDOM_ARRAY[64 * i:64 * i + 64] for i in range(12)]
_rest = chess.polyglot.ZobristHasher(chess.polyglot.POLYGLOT_RANDOM_ARRAY)


def key(board):
    """The Polyglot key of a position. The same as chess.polyglot.zobrist_hash, only faster: a course needs thousands of them."""
    k = _rest.hash_castling(board) ^ _rest.hash_ep_square(board) ^ _rest.hash_turn(board)
    white, black = board.occupied_co[chess.WHITE], board.occupied_co[chess.BLACK]
    i = 0
    for bb in (board.pawns, board.knights, board.bishops, board.rooks, board.queens, board.kings):
        for side in (black, white):
            left, table = bb & side, _KEYS[i]
            while left:
                low = left & -left
                k ^= table[low.bit_length() - 1]
                left ^= low
            i += 1
    return k - (1 << 64) if k >= 1 << 63 else k


def plain(s):
    s = s.lower()
    if not s.isascii():
        s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    return s.replace('-', ' ').replace("'", '').replace('’', '')


def games(e):
    return e.w + e.d + e.l


def _push(root):
    b = chess.Board()
    for t in root:
        b.push_uci(t) if t[:2] in chess.SQUARE_NAMES and t[2:4] in chess.SQUARE_NAMES else b.push_san(t)
    return b


class Line:
    """One line of a course: moves from the start of the game."""
    __slots__ = ('uci', 'san', 'weight', 'name', 'start', 'id', 'level', 'title', 'at')

    def __init__(self, uci, san, weight, name, start):
        self.uci, self.san, self.weight, self.name, self.start, self.level = uci, san, weight, name, start, 0
        self.id = ' '.join(uci)


class Chapter:
    """One variation of a course. uci, san: the moves to where it begins, the last one is the choice of the opponent.
    rest: rare moves together, here the position before the choice. Its lines know their title and, in at, where they leave the lines before them."""
    def __init__(self, uci, san, lines, rest):
        self.uci, self.san, self.lines, self.rest, self.title = uci, san, lines, rest, ''
        self.level = min(l.level for l in lines)


def common(lines):
    """Number of moves that all lines share."""
    a, z = min(l.uci for l in lines), max(l.uci for l in lines)
    n = 0
    while n < min(len(a), len(z)) and a[n] == z[n]:
        n += 1
    return n


def in_order(lines, ply):
    """Lines so that each one leaves those before it as late as possible, the most important branch first."""
    if len(lines) < 2 or ply > 200:
        return list(lines)
    kids = {}
    for l in lines:
        kids.setdefault(l.uci[ply] if ply < len(l.uci) else '', []).append(l)
    return [l for k in sorted(kids.values(), key=lambda k: -sum(l.weight for l in k)) for l in in_order(k, ply + 1)]


def pack(lines):
    """A finished course as bytes, so that it need not be worked out again."""
    return zlib.compress(json.dumps([(l.id, ' '.join(l.san), l.weight, l.name, l.start, l.level) for l in lines]).encode(), 3)


def unpack(raw):
    out = []
    for uci, san, weight, name, start, level in json.loads(zlib.decompress(raw)):
        out.append(Line(uci.split(), san.split(), weight, name, start))
        out[-1].level = level
    return out


class Book:
    def __init__(self, store, path=None):
        self.store = store
        path = path or os.path.join(os.path.dirname(__file__), 'data', 'book.sqlite')
        self.db = sqlite3.connect(f'file:{path}?mode=ro&immutable=1', uri=True)
        self._eco = {}
        self._names = {k: (e, n) for k, e, n in self.db.execute('select key, eco, name from name')}
        self._levels = {k: r for k, *r in self.db.execute('select key, lvl, n, elo from level')}
        self._index = None
        self.cache = {}

    # --- positions
    def pos(self, k):
        return self.db.execute('select cp, best from pos where key=?', (k,)).fetchone() or (None, None)

    def moves(self, board):
        """All known continuations, most frequent first (transpositions included)."""
        k = key(board)
        if k in self.cache:
            return self.cache[k]
        out = {}
        for r in self.db.execute('select e.uci, e.san, e.child, e.w, e.d, e.l, e.src, e.li, p.cp from edge e join pos p on p.key=e.child where e.parent=?', (k,)):
            out[r[0]] = Edge(*r, '')
        for uci, san, child, com in self.store.user_edges(k):
            o = out.get(uci)
            out[uci] = o._replace(src=o.src | SRC_USER, comment=com) if o else Edge(uci, san, child, 0, 0, 0, SRC_USER, 0, self.pos(child)[0], com)
        res = sorted(out.values(), key=lambda e: (-games(e), -e.li, -(e.src & 1), -(e.src & 8), e.san))
        if len(self.cache) > 80000:
            self.cache.clear()
        self.cache[k] = res
        return res

    def moves_old(self, board):
        """The same with the moves of the historical games: [(Edge, (won, drawn, lost) in these games)]. The courses do not use them."""
        k, ms = key(board), self.moves(board)
        old = {r[0]: r for r in self.db.execute('select o.uci, o.san, o.child, o.w, o.d, o.l, p.cp from old o join pos p on p.key=o.child where o.parent=?', (k,))}
        out = [(e, old.pop(e.uci)[3:6] if e.uci in old else (0, 0, 0)) for e in ms]
        return out + sorted(((Edge(u, san, c, 0, 0, 0, 0, 0, cp, ''), (w, d, l)) for u, san, c, w, d, l, cp in old.values()), key=lambda x: (-sum(x[1]), x[0].san))

    def name(self, k):
        return self._names.get(k)

    def name_for(self, board):
        """Last named position in the move sequence."""
        b, stack = chess.Board(), list(board.move_stack)
        if board.root() != chess.Board():
            return None
        best = None
        for m in stack:
            b.push(m)
            best = self._names.get(key(b)) or best
        return best

    def eco(self, line):
        """ECO code of the last named position on the way through these moves."""
        if line not in self._eco:
            b, out = chess.Board(), ''
            for m in line.split():
                b.push_san(m)
                out = self._names.get(key(b), (out,))[0] or out
            self._eco[line] = out
        return self._eco[line]

    def names_total(self):
        return len(self._names)

    def level(self, k):
        """(level, games seen on Lichess, average rating of the players or None) of a named position."""
        return self._levels.get(k)

    def level_for(self, board):
        b, best = chess.Board(), None
        if board.root() != b:
            return None
        for m in board.move_stack:
            b.push(m)
            best = self._levels.get(key(b)) or best
        return best

    def in_book(self, board, move):
        return any(e.uci == move.uci() for e in self.moves(board))

    def note(self, board):
        """Wikibooks text on the position: (page, text) or None."""
        return self.db.execute('select title, text from note where key=?', (key(board),)).fetchone()

    def meta(self, k):
        r = self.db.execute('select v from meta where k=?', (k,)).fetchone()
        return r[0] if r else 0

    # --- search
    def index(self):
        if self._index is None:
            self._index = [(eco, n, line, plain(eco + ' ' + n + ' ' + names.pretty(n)), self._levels.get(k, (900,))[0])
                           for k, eco, n, line in self.db.execute('select key, eco, name, line from name order by eco, length(line)')]
        return self._index

    def search(self, text, limit=400, prefix='', tier=None):
        """Rows (eco, name, line, level) that match all words, shortest line first."""
        words = plain(text).split()
        hits = []
        for eco, n, line, hay, lvl in self.index():
            if all(w in hay for w in words) and line.startswith(prefix) and (tier is None or levels.tier(lvl) == tier):
                hits.append((eco, n, line, lvl))
        hits.sort(key=lambda r: len(r[2]))
        return hits[:limit]

    def below(self, ucis):
        """Number of named variations that start with these moves."""
        p = ' '.join(ucis)
        return sum(1 for r in self.index() if r[2].startswith(p + ' '))

    # --- games
    def find_games(self, text='', prefix='', limit=300, old=None):
        """old: True for the historical games in the order of time, or those of some years (from, to); False for the others, None for all"""
        sql, args = 'select id, white, black, we, be, result, year, event from game', []
        cond = []
        if old is not None:
            cond.append(f'old={int(bool(old))}')
            if isinstance(old, tuple):      # “19th c.” counts as 19
                cond.append('cast(year as int) between %d and %d' % old)
                limit = max(limit, 1000)
            elif old:
                limit = max(limit, 1000)
        for w in text.split():
            cond.append('(white like ? or black like ? or event like ? or year = ?)')
            args += [f'%{w}%', f'%{w}%', f'%{w}%', w]
        if cond:
            sql += ' where ' + ' and '.join(cond)
        rows = self.db.execute(sql + ' order by ' + ("year='19th c.', year, id" if old else 'old desc, (we + be) desc, year' if cond or prefix else '(we + be) desc, year'), args)
        if not prefix:
            return rows.fetchmany(limit)
        out = []
        for r in rows:
            if self.game_moves(r[0]).startswith(prefix):
                out.append(r)
                if len(out) >= limit:
                    break
        return out

    def game_moves(self, gid):
        return zlib.decompress(self.db.execute('select moves from game where id=?', (gid,)).fetchone()[0]).decode()

    def random_game(self):
        return self.db.execute('select id, white, black, we, be, result, year, event from game where id=(abs(random()) % (select max(id) from game))+1').fetchone()

    # --- courses
    def keymoves(self, root, via, side):
        """{position: move} for the moves that make up an opening, so that a gambit is taught as a gambit.
        The opponent's moves on the way are in it as (position, move): they are always part of the course."""
        out = {}
        for line in via:
            b = _push(root)
            for t in line.split():
                m = b.parse_san(t)
                if b.turn == (side == 'w'):
                    out[key(b)] = m.uci()
                else:
                    out[key(b), m.uci()] = True
                b.push(m)
        return out

    def pick(self, board, side, fixed=None):
        """The learner's move: their own choice, then a key move of the course, otherwise the most played one that is objectively sound."""
        ms = self.moves(board)
        if not ms:
            return None
        k = key(board)
        own = self.store.override(k, side)
        for e in ms:
            if e.uci == own:
                return e
        for e in ms:
            if fixed and e.uci == fixed.get(k):
                return e
        s = 1 if side == 'w' else -1
        vals = [s * e.cp for e in ms if e.cp is not None]
        if vals:
            top = max(vals + ([s * self.pos(k)[0]] if self.pos(k)[0] is not None else []))
            sound = [e for e in ms if e.cp is not None and s * e.cp >= top - 40]
            ms = sound or [max((e for e in ms if e.cp is not None), key=lambda e: s * e.cp)]
        user = [e for e in ms if e.src & SRC_USER]
        ms = user or ms
        tm, tl = sum(map(games, ms)) or 1, sum(e.li for e in ms) or 1
        return max(ms, key=lambda e: (games(e) / tm + .3 * e.li / tl, s * (e.cp or 0)))

    def course(self, root, side, max_lines=400, level=None, via=(), stuck=None):
        """Lines of a course: one move for the learner, all important replies of the opponent.
        Every line has at least MIN_OWN moves of the learner, counted from the first move. stuck: collects the positions where the book ends too early."""
        b = _push(root)
        start = b.ply()
        me = side == 'w'
        lines, short, seen, fixed = [], set(), set(), self.keymoves(root, via, side)

        def leaf(weight):
            stack = list(b.move_stack)
            own = sum((i % 2 == 0) == me for i in range(len(stack)))
            if own < MIN_OWN:           # too short: go on with the main moves
                c = b.copy()
                while own < MIN_OWN and not c.is_game_over():
                    ms = self.moves(c)
                    e = self.pick(c, side, fixed) if c.turn == me else max(ms, key=lambda e: games(e) + e.li, default=None)
                    if not e:
                        if stuck is not None:
                            stuck.append(c)
                        break
                    own += c.turn == me
                    c.push_uci(e.uci)
                stack = list(c.move_stack)
                own = MIN_OWN if c.is_game_over() else own
            while len(stack) > start and (len(stack) % 2 == 1) != me:
                stack.pop()             # a line ends with a move of the learner
            if len(stack) <= start:
                return
            c, sans, nm = chess.Board(), [], None
            for m in stack:
                sans.append(c.san(m))
                c.push(m)
                nm = self._names.get(key(c)) or nm
            lines.append(Line([m.uci() for m in stack], sans, weight, nm[1] if nm else '', start))
            if own < MIN_OWN:
                short.add(lines[-1].id)

        def walk(weight):
            k = key(b)
            if b.ply() - start >= MAX_DEPTH:
                return leaf(weight)
            if b.turn == me and k in seen:      # transposition: the rest is already part of another line
                return leaf(weight * 0.05)
            if b.turn == me:
                seen.add(k)
                e = self.pick(b, side, fixed)
                nxt = [(e, 1.0)] if e else []
            else:
                ms = self.moves(b)
                tot, tli = sum(games(e) for e in ms), sum(e.li for e in ms)
                nxt = []
                for e in ms:
                    club = e.li / tli if tli else 0
                    share = games(e) / tot if tot else 0
                    if (k, e.uci) in fixed or share >= MIN_SHARE or club >= MIN_CLUB or e.src & (SRC_LICHESS | SRC_USER) or (tot == 0 and tli == 0 and e.src):
                        nxt.append((e, max((share + club) / 2 if tot and tli else share + club, 0.002)))
            if not nxt:
                return leaf(weight)
            nxt.sort(key=lambda x: (k, x[0].uci) not in fixed)      # the moves the opening is named after come first
            for e, share in nxt:
                b.push_uci(e.uci)
                walk(weight * share)
                b.pop()

        walk(1.0)
        uniq = {}
        for l in lines:
            uniq.setdefault(l.id, l)
        out = sorted(uniq.values(), key=lambda l: -l.weight)
        # lines that are only the start of another one teach nothing new
        ids = sorted(uniq)
        redundant = {a for a, z in zip(ids, ids[1:]) if z.startswith(a + ' ')}
        out = [l for l in out if l.id not in redundant]
        out = ([l for l in out if l.id not in short] or out)[:max_lines]
        base = level if level is not None else (self.level_for(_push(root)) or (900,))[0]
        top = out[0].weight if out else 1
        for l in out:
            l.level = levels.line(base, len(l.uci) - l.start, l.weight / top)
        return out

    def course_size(self, cid):
        r = self.db.execute('select v from meta where k=?', ('course:' + cid,)).fetchone()
        return int(r[0]) if r else None

    def chapters(self, lines, side, title=''):
        """The variations of a course as a way through it: a chapter begins where the opponent chooses.
        The most important ones come first, and what belongs together stays together. title: of the course, no chapter repeats it"""
        if not lines:
            return []

        def fork(ls, first=False):          # chapters that begin at the next choice of the opponent
            n, kids, few, out = common(ls), {}, [], []
            for l in ls:
                kids.setdefault(l.uci[n] if n < len(l.uci) else '', []).append(l)
            ms = {e.uci: e for e in self.moves(_push(ls[0].uci[:n]))}
            tot, tli = sum(games(e) for e in ms.values()), sum(e.li for e in ms.values())
            # how often the opponent goes there; without numbers the size of the branch counts
            share = {u: (games(ms[u]) / tot if tot else 0) + (ms[u].li / tli if tli else 0) if u in ms and tot + tli else len(k) / len(ls) for u, k in kids.items()}
            for u, k in sorted(kids.items(), key=lambda x: -share[x[0]]):
                small = len(k) < 3 and share[u] < .2 if first else len(k) < 4
                (few if small else out).append(k)
            if len(few) < 2 or not out:
                return [(k, n + 1, False) for k in out + few]
            return [(k, n + 1, False) for k in out] + [([l for k in few for l in k], n, True)]

        found = fork(lines, True) if len(lines) > 1 else [(lines, common(lines), False)]
        while True:
            big = max((c for c in found if not c[2]), key=lambda c: len(c[0]), default=None)
            if not big or len(big[0]) <= (FULL if len(found) < MOST else 2.5 * FULL if len(found) < 1.6 * MOST else 1e9):
                break
            i = found.index(big)
            found[i:i + 1] = fork(big[0])
        out, used = [], names.parts(title)[-1:]
        for ls, ply, rest in found:
            c = Chapter(ls[0].uci[:ply], ls[0].san[:ply], in_order(ls, ply), rest)
            told = self._title(c, side, used)
            for i, l in enumerate(c.lines):
                l.at = min(ply if not i else max(common([l, x]) for x in c.lines[:i]), len(l.uci) - 1)
                own = names.special(l.name)
                if own and not names.same(own, told):
                    l.title = own
                    told.append(names.plain(own))
                else:
                    l.title = 'Main line' if not i and not rest else f"{'White' if l.at % 2 == 0 else 'Black'} plays {names.san_line(l.san[l.at:l.at + 1], l.at)}"
            out.append(c)
        return out

    def _title(self, c, side, used):
        """Give the chapter its name. used: names that are taken, those of the chapter are added. Returns the names that its lines need not repeat."""
        b, told, near, own = chess.Board(), list(used), '', ''
        for i, u in enumerate(c.lines[0].uci[:common(c.lines)], 1):
            b.push_uci(u)
            nm = self._names.get(key(b))
            x = names.special(nm[1]) if nm else ''
            if not x or own:
                continue
            if i < len(c.uci) or c.rest:    # on the way there
                if i > c.lines[0].start and not names.same(x, used[:1]):
                    near = x
                told += names.parts(nm[1])
            elif not names.same(x, told):   # the name of the position, or the first one that all its lines reach
                own = x
        move = names.san_line(c.san[-1:], len(c.san) - 1)
        if c.rest:
            n = len(c.uci) // 2 + 1
            c.title = f"{'Black' if side == 'w' else 'White'}’s other {n}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(n, 'th')} moves"
            if names.plain(c.title) in used:
                c.title += f' after {move}'
            used.append(names.plain(c.title))
        else:
            c.title = own or (f'{near}, {move}' if near else f'The {move} line')
            used.append(names.plain(c.title))
        return told + [names.plain(c.title)]
