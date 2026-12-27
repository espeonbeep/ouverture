"""PGN import (books, studies) and own games from Lichess and chess.com."""
import datetime as dt
import io
import json
import re
import urllib.parse
import urllib.request

import chess
import chess.pgn

from . import __version__
from .book import key

UA = {'User-Agent': f'ouverture/{__version__}'}
MARK = re.compile(r'\[%[^\]]*\]')


def _comment(node):
    """From python-chess 2 on the comment is a list."""
    c = getattr(node, 'comments', None)
    return ' '.join(c) if c is not None else node.comment


def import_pgn(store, text, title):
    """Add all variations of a PGN file to the own book. Returns (games, moves, common start)."""
    f, n, total, common = io.StringIO(text), 0, 0, None
    cur = store.db.execute('insert into import(title, side, root, at) values(?,?,?,?)', (title, 'w', '', dt.datetime.now().isoformat()))
    iid = cur.lastrowid
    while True:
        g = chess.pgn.read_game(f)
        if g is None:
            break
        if g.errors and not g.variations or g.headers.get('FEN'):
            continue
        n += 1
        main = [m.uci() for m in g.mainline_moves()]
        common = main if common is None else common[:next((i for i, (a, b) in enumerate(zip(common, main)) if a != b), min(len(common), len(main)))]
        stack = [(g, g.board())]
        while stack:
            node, b = stack.pop()
            if b.ply() >= 60:
                continue
            for v in node.variations:
                c = b.copy(stack=False)
                san, k = b.san(v.move), key(b)
                c.push(v.move)
                com = MARK.sub('', _comment(v)).strip()
                store.db.execute('''insert into uedge values(?,?,?,?,?,?) on conflict(parent, uci) do update set
                    comment = case when excluded.comment<>'' then excluded.comment else comment end''', (k, v.move.uci(), san, key(c), com, iid))
                total += 1
                stack.append((v, c))
    if not total:
        store.db.rollback()
        return 0, 0, []
    store.db.execute('update import set root=? where id=?', (' '.join(common or []), iid))
    store.db.commit()
    return n, total, common or []


def _get(url, accept):
    with urllib.request.urlopen(urllib.request.Request(url, headers={**UA, 'Accept': accept}), timeout=40) as r:
        return r.read().decode('utf-8', 'replace')


def fetch_lichess(user, count=100):
    q = urllib.parse.quote(user, safe='')
    return _get(f'https://lichess.org/api/games/user/{q}?max={count}&perfType=bullet,blitz,rapid,classical&opening=false', 'application/x-chess-pgn')


def fetch_chesscom(user, count=100):
    q = urllib.parse.quote(user.lower(), safe='')
    months = json.loads(_get(f'https://api.chess.com/pub/player/{q}/games/archives', 'application/json'))['archives']
    pgns = []
    for url in reversed(months[-6:]):
        if not url.startswith('https://api.chess.com/'):
            continue
        games = json.loads(_get(url, 'application/json'))['games']
        pgns += [g['pgn'] for g in reversed(games) if g.get('rules') == 'chess' and g.get('pgn')]
        if len(pgns) >= count:
            break
    return '\n\n'.join(pgns[:count])


def parse_games(text, user, src):
    """PGN text -> list of (id, white, black, result, date, side, uci moves, source)."""
    out, f = [], io.StringIO(text)
    while True:
        g = chess.pgn.read_game(f)
        if g is None:
            return out
        h = g.headers
        if h.get('FEN') or h.get('Variant', 'Standard') not in ('Standard', 'standard'):
            continue
        mv = [m.uci() for m in g.mainline_moves()]
        if len(mv) < 4:
            continue
        side = 'w' if h.get('White', '').lower() == user.lower() else 'b'
        gid = h.get('Link') or h.get('Site') or f"{h.get('White')}{h.get('Black')}{h.get('Date')}{len(mv)}"
        if not gid.startswith('http'):
            gid += ' '.join(mv[:20])
        out.append((gid, h.get('White', '?'), h.get('Black', '?'), h.get('Result', '*'), h.get('UTCDate', h.get('Date', '')), side, ' '.join(mv), src))


def deviation(book, moves, side):
    """Ply at which the player was the first to leave the book (or None)."""
    b = chess.Board()
    for i, u in enumerate(moves):
        ms = book.moves(b)
        if not ms:
            return None
        if u not in [e.uci for e in ms]:
            return i if (i % 2 == 0) == (side == 'w') else None
        b.push_uci(u)
    return None
