"""Step 2b: put master games to replay into book.sqlite.
Usage: add_games.py games.pickle book.sqlite"""
import pickle, re, sqlite3, statistics, sys, zlib
import chess

_, model = pickle.load(open(sys.argv[1], 'rb'))
db = sqlite3.connect(sys.argv[2])
db.executescript('drop table game; create table game(id integer primary key, white text, black text, we int, be int, result int, year text, event text, moves blob);')
# Model games: the strongest ones per branch (first 8 plies)
model.sort(key=lambda g: (-(g[2] + g[3]), g[5]))
elos = {}
for g in model:
    for name, e in ((g[0], g[2]), (g[1], g[3])):
        elos.setdefault(name, []).append(e)
usual = {n: statistics.median(v) for n, v in elos.items()}
per, rows = {}, []
for g in model:
    if max(g[2], g[3]) > 2890 or abs(g[2] - usual[g[0]]) > 90 or abs(g[3] - usual[g[1]]) > 90 or max(g[2], g[3]) > 2820 and len(elos[g[0]]) < 20 or re.search(r'U-?\d\d|TCEC|Computer|[Cc]omp\b', g[6]) or re.search(r'Stockfish|Komodo|Houdini|LCZero|Fritz|Rybka|Shredder|Junior|Hiarcs|Deep |Engine', g[0] + g[1]):
        continue                    # engine and youth games, and broken ratings
    toks = [t for t in g[7].split(' ') if t not in ('-1', '-0', '/2-1/2')]
    q = ' '.join(toks[:8])
    c = per.setdefault(q, [0])
    if c[0] >= 12:
        continue
    b, ok = chess.Board(), []
    try:
        for t in toks:
            mv = b.parse_san(t); ok.append(mv.uci()); b.push(mv)
    except ValueError:
        continue
    c[0] += 1
    rows.append(g[:7] + (zlib.compress(' '.join(ok).encode(), 9),))
db.executemany('insert into game(white,black,we,be,result,year,event,moves) values(?,?,?,?,?,?,?,?)', rows)
db.commit()
print('games', len(rows))
