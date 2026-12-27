"""Step 3: evaluate every book position with Stockfish (can be resumed).
Usage: eval_book.py book.sqlite STOCKFISH [NODES]   -> book.sqlite.eval (text log), then updates the database"""
import os, sqlite3, sys
from multiprocessing import Pool
import chess, chess.engine
db_f, sf = sys.argv[1:3]
NODES = int(sys.argv[3]) if len(sys.argv) > 3 else 60000
eng = None


def job(row):
    global eng
    if eng is None:
        eng = chess.engine.SimpleEngine.popen_uci(sf); eng.configure({'Threads': 1, 'Hash': 128})
    k, epd = row
    b = chess.Board(epd + ' 0 1')
    if b.is_game_over():
        return k, (0 if not b.is_checkmate() else (-10000 if b.turn else 10000)), ''
    i = eng.analyse(b, chess.engine.Limit(nodes=NODES))
    return k, i['score'].white().score(mate_score=10000), i['pv'][0].uci()


if __name__ == '__main__':
    db = sqlite3.connect(db_f)
    log = db_f + '.eval'
    done = {}
    if os.path.exists(log):
        for l in open(log):
            p = l.rstrip('\n').split(' ')
            if len(p) == 3: done[int(p[0])] = (int(p[1]), p[2])
    todo = [r for r in db.execute('select key, epd from pos order by epd') if r[0] not in done]
    print('to do', len(todo), flush=True)
    with Pool(int(os.environ.get('JOBS', os.cpu_count()))) as p, open(log, 'a') as f:
        for n, (k, cp, mv) in enumerate(p.imap_unordered(job, todo, chunksize=32)):
            done[k] = (cp, mv); f.write(f'{k} {cp} {mv}\n')
            if n % 2000 == 0: f.flush(); print(n, flush=True)
    db.executemany('update pos set cp=?, best=? where key=?', [(c, m, k) for k, (c, m) in done.items()])
    db.commit(); print('done')
