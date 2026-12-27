"""Take the statistics of the master games out of a finished book and put those of another collection in.
Names, Lichess counts, notes, levels and the evaluations of positions that stay are kept.
Usage: swap_games.py book.sqlite games.pickle   (then add_games, eval_book, deepen and finish)"""
import pickle, sqlite3, sys
import chess, chess.polyglot

MIN_GAMES, MIN_SHARE, BIG = 5, 0.01, 60
SRC_GAMES = 4
db = sqlite3.connect(sys.argv[1])
heads, _ = pickle.load(open(sys.argv[2], 'rb'))
S, R = [h.split(' ') for h, _ in heads], [r for _, r in heads]


def key(b):
    k = chess.polyglot.zobrist_hash(b)
    return k - (1 << 64) if k >= 1 << 63 else k


db.execute('update edge set w=0, d=0, l=0')
db.execute('delete from edge where src=?', (SRC_GAMES,))         # known from the old games only
db.execute('update edge set src=src & ~?', (SRC_GAMES,))
stat, new, pos = {}, {}, {}
have = {(p, u) for p, u in db.execute('select parent, uci from edge')}


def walk(lo, hi, d, b):
    i, total = lo, hi - lo
    while i < hi and len(S[i]) <= d:
        i += 1
    while i < hi:
        t, j, r = S[i][d], i, [0, 0, 0]
        while j < hi and S[j][d] == t:
            r[R[j]] += 1
            j += 1
        if j - i >= MIN_GAMES and ((j - i) / total >= MIN_SHARE or j - i >= BIG):
            try:
                m = b.parse_san(t)
            except ValueError:
                m = None
            if m:
                k, san = key(b), b.san(m)
                pos.setdefault(k, (b.ply(), b.epd()))
                b.push(m)
                pos.setdefault(key(b), (b.ply(), b.epd()))
                e = stat.setdefault((k, m.uci()), [0, 0, 0])
                for n in range(3):
                    e[n] += r[n]
                new[k, m.uci()] = (san, key(b))
                walk(i, j, d + 1, b); b.pop()
        i = j


walk(0, len(S), 0, chess.Board())
db.executemany('insert or ignore into pos values(?,?,?,null,null)', [(k, *v) for k, v in pos.items()])
db.executemany('insert into edge(parent,uci,san,child,w,d,l,src,li) values(?,?,?,?,0,0,0,0,0)', [(*e, *v) for e, v in new.items() if e not in have])
db.executemany('update edge set w=?, d=?, l=?, src=src|? where parent=? and uci=?', [(*r, SRC_GAMES, *e) for e, r in stat.items()])
# what can no longer be reached from the starting position goes
kids = {}
for p, c in db.execute('select parent, child from edge'):
    kids.setdefault(p, []).append(c)
seen, todo = set(), [key(chess.Board())]
while todo:
    k = todo.pop()
    if k not in seen:
        seen.add(k); todo += kids.get(k, ())
keep = seen | {k for k, in db.execute('select key from name')}
gone = [(k,) for k, in db.execute('select key from pos') if k not in keep]
db.executemany('delete from pos where key=?', gone)
db.executemany('delete from edge where parent=?', gone)
db.execute("replace into meta values('games_scanned', ?)", (str(len(heads)),))
db.commit()
print('moves with games', len(stat), 'positions', db.execute('select count(*), sum(best is null) from pos').fetchone(), 'gone', len(gone))
