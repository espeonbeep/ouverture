"""Step 2: named theory lines + master games -> book.sqlite (no evaluations yet).

Usage: build_book.py games.pickle LICHESS_TSV_DIR ECOJSON_DIR OUTPUT.sqlite
"""
import glob, json, os, pickle, re, sqlite3, sys
import chess, chess.polyglot

MIN_GAMES, MIN_SHARE = 5, 0.01
SRC_LICHESS, SRC_ECOJSON, SRC_GAMES = 1, 2, 4
games_f, lich, ecoj, out = sys.argv[1:5]


def key(b):
    k = chess.polyglot.zobrist_hash(b)
    return k - (1 << 64) if k >= 1 << 63 else k


pos, edges, names = {}, {}, {}   # key->(ply, epd) ; (key,uci)->[san,child,w,d,l,src] ; key->(prio,eco,name,line)


def node(b):
    k = key(b)
    if k not in pos or pos[k][0] > b.ply():
        pos[k] = (b.ply(), b.epd())
    return k


def edge(b, mv, res=(0, 0, 0), src=0):
    k = node(b)
    e = edges.get((k, mv.uci()))
    if not e:
        san = b.san(mv)
        b.push(mv); c = node(b); b.pop()
        e = edges[k, mv.uci()] = [san, c, 0, 0, 0, 0]
    for i in range(3):
        e[2 + i] += res[i]
    e[5] |= src


def theory(eco, name, pgn, src, prio):
    b = chess.Board()
    line = []
    for t in re.sub(r'\d+\.+', ' ', pgn).split():
        if t in ('*', '1-0', '0-1', '1/2-1/2'):
            continue
        try:
            mv = b.parse_san(t)
        except ValueError:
            return False
        edge(b, mv, src=src)
        line.append(mv.uci())
        b.push(mv)
    k = node(b)
    if k not in names or names[k][0] > prio:
        names[k] = (prio, eco, name, ' '.join(line))
    return True


bad = 0
for f in sorted(glob.glob(lich + '/*.tsv')):
    for l in open(f, encoding='utf-8'):
        eco, name, pgn = l.rstrip('\n').split('\t')
        if eco != 'eco':
            bad += not theory(eco, name, pgn, SRC_LICHESS, 0)
print('lichess', len(names), 'bad', bad)
for f in sorted(glob.glob(ecoj + '/eco?.json')):
    for v in json.load(open(f, encoding='utf-8')).values():
        bad += not theory(v['eco'], v['name'], v['moves'], SRC_ECOJSON, 1)
print('with eco.json', len(names), 'positions', len(pos), 'bad', bad)

heads, _ = pickle.load(open(games_f, 'rb'))
S = [h.split(' ') for h, _ in heads]
R = [r for _, r in heads]
sys.setrecursionlimit(10000)


def walk(lo, hi, d, b):
    i = lo
    while i < hi and len(S[i]) <= d:
        i += 1
    total = hi - lo
    while i < hi:
        t, j, r = S[i][d], i, [0, 0, 0]
        while j < hi and S[j][d] == t:
            r[R[j]] += 1
            j += 1
        if j - i >= MIN_GAMES and ((j - i) / total >= MIN_SHARE or j - i >= 150):
            try:
                mv = b.parse_san(t)
            except ValueError:
                mv = None
            if mv:
                edge(b, mv, r, SRC_GAMES)
                b.push(mv); walk(i, j, d + 1, b); b.pop()
        i = j


walk(0, len(S), 0, chess.Board())
print('positions', len(pos), 'moves', len(edges))

if os.path.exists(out):
    os.remove(out)
db = sqlite3.connect(out)
db.executescript('''
create table pos(key integer primary key, ply int, epd text, cp int, best text);
create table edge(parent int, uci text, san text, child int, w int, d int, l int, src int, primary key(parent, uci)) without rowid;
create table name(key integer primary key, eco text, name text, line text);
create table game(id integer primary key, white text, black text, we int, be int, result int, year text, event text, moves blob);
create table meta(k text primary key, v text);
''')
db.executemany('insert into pos values(?,?,?,null,null)', [(k, p, e) for k, (p, e) in pos.items()])
db.executemany('insert into edge values(?,?,?,?,?,?,?,?)', [(k, u, *e) for (k, u), e in edges.items()])
db.executemany('insert into name values(?,?,?,?)', [(k, e, n, l) for k, (_, e, n, l) in names.items()])

db.executemany('insert into meta values(?,?)', [('games_scanned', str(len(heads)))])
db.commit()
print('file', os.path.getsize(out) // 1024, 'KB')
