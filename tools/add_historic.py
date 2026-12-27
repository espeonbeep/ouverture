"""Step 4: historical games. Reads historic/games.pgn into the book: the games to replay and, kept apart from the statistics that the
courses are built on, the moves of their first plies for the explorer. Can be run again at any time; what it added before is replaced.
Usage: add_historic.py book.sqlite STOCKFISH   (after the courses are complete)"""
import os, sqlite3, sys, zlib
from multiprocessing import Pool
import chess, chess.engine, chess.pgn
top = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(top, '..'))
import ouverture  # noqa
from ouverture.book import key

PLIES = 30
eng = None


def evaluate(job):
    global eng
    k, epd = job
    b = chess.Board(epd + ' 0 1')
    if b.is_game_over():
        return (0 if not b.is_checkmate() else (-10000 if b.turn else 10000)), '', k
    if eng is None:
        eng = chess.engine.SimpleEngine.popen_uci(sys.argv[2]); eng.configure({'Threads': 1, 'Hash': 64})
    i = eng.analyse(b, chess.engine.Limit(nodes=60000))
    return i['score'].white().score(mate_score=10000), i['pv'][0].uci(), k


def main():
    db = sqlite3.connect(sys.argv[1])
    if 'old' not in [r[1] for r in db.execute('pragma table_info(game)')]:
        db.execute('alter table game add column old int default 0')
    db.execute('delete from game where old=1')
    db.execute('drop table if exists old')
    db.execute('create table old(parent int, uci text, san text, child int, w int, d int, l int, primary key(parent, uci)) without rowid')
    known, have, edges, fresh, n = {k for k, in db.execute('select key from pos')}, {m for m, in db.execute('select moves from game')}, {}, {}, 0
    f = open(os.path.join(top, 'historic', 'games.pgn'), encoding='utf-8')
    while (g := chess.pgn.read_game(f)):
        h, b, res = g.headers, chess.Board(), {'1-0': 0, '1/2-1/2': 1, '0-1': 2}[g.headers['Result']]
        ucis = [m.uci() for m in g.mainline_moves()]
        for u in ucis[:PLIES]:
            k, san = key(b), b.san(chess.Move.from_uci(u))
            b.push_uci(u)
            c = key(b)
            edges.setdefault((k, u), [san, c, 0, 0, 0])[2 + res] += 1
            if c not in known:
                fresh.setdefault(c, (b.ply(), b.epd()))
        z = zlib.compress(' '.join(ucis).encode(), 9)
        if z in have:
            print('already there:', h['White'], h['Black'])
        db.execute('insert into game(white, black, we, be, result, year, event, moves, old) values(?,?,0,0,?,?,?,?,1)',
                   (h['White'], h['Black'], res, h['Date'] if h['Date'].strip('?.') else '19th c.', h['Event'].strip('?'), z)); n += 1
    db.executemany('insert into old values(?,?,?,?,?,?,?)', [(k, u, *e) for (k, u), e in edges.items()])
    db.executemany('insert into pos(key, ply, epd) values(?,?,?)', [(k, *v) for k, v in fresh.items()])
    db.commit()
    todo = db.execute('select key, epd from pos where cp is null and key in (select child from old)').fetchall()
    with Pool(os.cpu_count()) as pool:
        for i, r in enumerate(pool.imap_unordered(evaluate, todo, 8)):      # may be stopped and continued
            db.execute('update pos set cp=?, best=? where key=?', r)
            if i % 100 == 99:
                db.commit(); print(i + 1, 'of', len(todo), flush=True)
    db.commit()
    print(n, 'games', len(edges), 'moves', len(fresh), 'new positions', len(todo), 'evaluated')


if __name__ == '__main__':
    main()
