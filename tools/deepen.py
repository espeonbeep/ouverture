"""Step 2d: more depth for courses with few lines, mostly gambits that masters rarely play.
Follows each course and adds rarer moves from both game collections, then fills gaps with the engine's choice.
Usage: deepen.py book.sqlite games.pickle heads.pickle STOCKFISH [COURSE...]   (then build_levels.py and finish.py)"""
import os, pickle, sqlite3, sys
from bisect import bisect_left
from multiprocessing import Pool
import chess, chess.engine
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import ouverture  # noqa
from ouverture.book import Book, key
from ouverture.content import COURSES
from ouverture.store import Store

DEPTH, NODES = 20, 60000
MIN_N, SHARE = int(os.environ.get('MIN_N', 6)), float(os.environ.get('SHARE', 0.07))     # lower for openings that are rarely played
SRC_GAMES, SRC_LI, SRC_ENGINE = 4, 32, 64
eng = None


def evaluate(job):
    global eng
    k, epd = job
    b = chess.Board(epd + ' 0 1')
    if b.is_game_over():
        return k, (0 if not b.is_checkmate() else (-10000 if b.turn else 10000)), ''
    if eng is None:
        eng = chess.engine.SimpleEngine.popen_uci(sys.argv[4]); eng.configure({'Threads': 1, 'Hash': 64})
    i = eng.analyse(b, chess.engine.Limit(nodes=NODES))
    return k, i['score'].white().score(mate_score=10000), i['pv'][0].uci()


def main():
    f = sys.argv[1]
    db = sqlite3.connect(f)
    known = {k for k, in db.execute('select key from pos')}
    have = {(p, u) for p, u in db.execute('select parent, uci from edge')}
    n0, fresh = len(known), {}
    todo = [c for c in COURSES if c['id'] in sys.argv[5:]]

    def add(b, m, wdl=(0, 0, 0), li=0, src=0):
        k, u, c = key(b), m.uci(), b.copy()
        c.push(m)
        for q, x in ((k, b), (key(c), c)):
            if q not in known:
                known.add(q); fresh[q] = x.epd()
                db.execute('insert into pos values(?,?,?,null,null)', (q, x.ply(), x.epd()))
        if (k, u) not in have:
            have.add((k, u))
            db.execute('insert into edge(parent,uci,san,child,w,d,l,src,li) values(?,?,?,?,?,?,?,?,?)', (k, u, b.san(m), key(c), *wdl, src, li))

    def score(pool):
        jobs = sorted(fresh.items(), key=lambda x: x[1]); fresh.clear()
        for n, (k, cp, best) in enumerate(pool.imap_unordered(evaluate, jobs, chunksize=8)):
            db.execute('update pos set cp=?, best=? where key=?', (cp, best, k))
        db.commit(); print('evaluated', len(jobs), flush=True)

    def walk(lists, b, end):
        """Count the next moves of all games that start with the moves of b."""
        if b.ply() >= end:
            return
        pre, count = ' '.join(sans(b)), {}
        for li, (S, R) in enumerate(lists):
            for i in range(bisect_left(S, pre + ' '), bisect_left(S, pre + '!')):
                t = S[i][len(pre) + 1:].split(' ', 1)[0]
                e = count.setdefault(t, [0, 0, 0, 0])
                e[3 if li else R[i]] += 1
        tot = sum(map(sum, count.values()))
        for t, e in count.items():
            if sum(e) < MIN_N or sum(e) / tot < SHARE:
                continue
            try:
                m = b.parse_san(t)
            except ValueError:
                continue
            add(b, m, e[:3], e[3], (SRC_GAMES if sum(e[:3]) else 0) | (SRC_LI if e[3] else 0))
            b.push(m); walk(lists, b, end); b.pop()

    lists = []
    pre = [' '.join(c['line'].split()) for c in todo]
    for x in sys.argv[2:4]:
        d = pickle.load(open(x, 'rb'))
        d = d[0] if isinstance(d, tuple) else d
        d = sorted((g, r) for g, r in d if any(g.startswith(p) for p in pre))
        lists.append(([g for g, _ in d], [r for _, r in d])); print(x, len(d), 'games', flush=True)
    for c in todo:
        b = chess.Board()
        for t in c['line'].split():
            b.push_san(t)
        for line in c['via']:
            n = b.copy()
            for t in line.split():
                m = n.parse_san(t); add(n, m); n.push(m)
        walk(lists, b, DEPTH)
    print('new positions', len(known) - n0, flush=True)
    with Pool(int(os.environ.get('JOBS', os.cpu_count()))) as pool:
        score(pool)
        for _ in range(4):                      # close gaps: the learner always gets an answer, and a good one
            bk = Book(Store(':memory:'), f)
            gaps, found = 0, []                 # the book reads the file as unchanging, so write only after closing it
            for c in todo:
                white, start = c['side'] == 'w', len(c['line'].split())
                fixed, seen = bk.keymoves(c['line'].split(), c['via'], c['side']), set()

                def visit(b):
                    nonlocal gaps
                    k = key(b)
                    if b.ply() >= start + 20 or k in seen or b.is_game_over():
                        return
                    seen.add(k)
                    ms = bk.moves(b)
                    if b.turn != white:
                        tot, tli = sum(e.w + e.d + e.l for e in ms), sum(e.li for e in ms)
                        ms = [e for e in ms if (k, e.uci) in fixed or (tot and (e.w + e.d + e.l) / tot >= .02) or (tli and e.li / tli >= .04) or e.src & 1 or not tot + tli]
                    else:
                        cp, best = bk.pos(k)
                        s = 1 if white else -1
                        top = max((s * e.cp for e in ms if e.cp is not None), default=None)
                        if k not in fixed and best and cp is not None and (top is None or top < s * cp - 60):
                            m = chess.Move.from_uci(best)
                            if (k, best) not in have:
                                found.append((b.copy(), m))
                        e = bk.pick(b, c['side'], fixed)
                        ms = [e] if e else []
                    for e in ms:
                        b.push_uci(e.uci); visit(b); b.pop()
                b = chess.Board()
                for t in c['line'].split():
                    b.push_san(t)
                visit(b)
            bk.db.close()
            for b, m in found:
                if (key(b), m.uci()) not in have:
                    add(b, m, src=SRC_ENGINE); gaps += 1
            db.commit()
            print('gaps closed', gaps, flush=True)
            if not gaps:
                break
            score(pool)
    print('total', len(known), 'positions')


def sans(b):
    c, out = chess.Board(), []
    for m in b.move_stack:
        out.append(c.san(m)); c.push(m)
    return out


if __name__ == '__main__':
    main()
