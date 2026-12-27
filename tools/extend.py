"""Step 2e: no line of a course may end after one or two moves of the learner, counted from the start. Where the book ends too early, the engine's choice is added.
Usage: extend.py book.sqlite STOCKFISH   (then finish.py)"""
import os, sqlite3, sys
from multiprocessing import Pool
import chess, chess.engine
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import ouverture  # noqa
from ouverture.book import Book, key
from ouverture.content import COURSES
from ouverture.store import Store
eng = None


def evaluate(epd):
    global eng
    b = chess.Board(epd + ' 0 1')
    if b.is_game_over():
        return epd, (0 if not b.is_checkmate() else (-10000 if b.turn else 10000)), ''
    if eng is None:
        eng = chess.engine.SimpleEngine.popen_uci(sys.argv[2]); eng.configure({'Threads': 1, 'Hash': 64})
    i = eng.analyse(b, chess.engine.Limit(nodes=60000))
    return epd, i['score'].white().score(mate_score=10000), i['pv'][0].uci()


def main():
    with Pool(os.cpu_count()) as pool:
        for _ in range(12):
            bk, stuck = Book(Store(':memory:'), sys.argv[1]), []
            for c in COURSES:
                bk.course(c['line'].split(), c['side'], via=c['via'], stuck=stuck)
            bk.db.close()
            ends = {key(b): b for b in stuck}
            print(len(ends), 'lines end too early', flush=True)
            if not ends:
                break
            db = sqlite3.connect(sys.argv[1])
            new = {}
            for k, b in ends.items():
                r = db.execute('select best from pos where key=?', (k,)).fetchone()
                m = chess.Move.from_uci(r[0] if r and r[0] else evaluate(b.epd())[2])
                c = b.copy(); c.push(m)
                if not db.execute('select 1 from pos where key=?', (key(c),)).fetchone():
                    new[c.epd()] = c
                    db.execute('insert into pos values(?,?,?,null,null)', (key(c), c.ply(), c.epd()))
                db.execute('insert into edge(parent,uci,san,child,w,d,l,src,li) values(?,?,?,?,0,0,0,64,0)', (k, m.uci(), b.san(m), key(c)))
            for epd, cp, best in pool.imap_unordered(evaluate, new, chunksize=4):
                db.execute('update pos set cp=?, best=? where key=?', (cp, best, key(new[epd])))
            db.commit(); db.close()


if __name__ == '__main__':
    main()
