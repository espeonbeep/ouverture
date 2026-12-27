"""Step 2c: merge Lichess move counts and Wikibooks pages into the book.
Usage: add_sources.py book.sqlite heads.pickle pages.json   (then eval_book.py for new positions)"""
import json, os, pickle, re, sqlite3, sys
import chess, chess.polyglot
MIN_N, MIN_SHARE, SRC_LI, SRC_WIKI = 40, 0.012, 32, 16
db = sqlite3.connect(sys.argv[1])
if 'li' not in [r[1] for r in db.execute('pragma table_info(edge)')]:
    db.execute('alter table edge add column li int default 0')
db.execute('update edge set li=0')
if os.path.exists(sys.argv[3]):                  # without the pages the notes stay as they are
    db.executescript('drop table if exists note; create table note(key integer primary key, title text, text text);')
pos = {k: p for k, p in db.execute('select key, ply from pos')}
edges = {(p, u): c for p, u, c in db.execute('select parent, uci, child from edge')}
npos, nedge, li, src = {}, {}, {}, {}


def key(b):
    k = chess.polyglot.zobrist_hash(b)
    return k - (1 << 64) if k >= 1 << 63 else k


def add(b, m, bit):
    k = key(b)
    e = (k, m.uci())
    if e not in edges:
        c = b.copy(stack=False)
        san = b.san(m); c.push(m)
        ck = key(c)
        edges[e] = ck
        nedge[e] = (san, ck)
        for q, x in ((k, b), (ck, c)):
            if q not in pos:
                pos[q] = npos[q] = x.ply()
                npos[q] = (x.ply(), x.epd())
    src[e] = src.get(e, 0) | bit
    return e


heads = pickle.load(open(sys.argv[2], 'rb'))
S, n0 = [h.split(' ') for h, _ in heads], len(pos)


def walk(lo, hi, d, b):
    i = lo
    while i < hi and len(S[i]) <= d:
        i += 1
    tot = hi - lo
    while i < hi:
        t, j = S[i][d], i
        while j < hi and S[j][d] == t:
            j += 1
        if j - i >= MIN_N and (j - i) / tot >= MIN_SHARE or j - i >= 1500:
            try:
                m = b.parse_san(t)
            except ValueError:
                m = None
            if m:
                e = add(b, m, SRC_LI)
                li[e] = li.get(e, 0) + j - i
                b.push(m); walk(i, j, d + 1, b); b.pop()
        i = j


walk(0, len(S), 0, chess.Board())
print('Lichess: new positions', len(pos) - n0)


def prose(t):
    t = re.sub(r'<!--.*?-->|<ref[^>/]*/>|<ref.*?</ref>|<[^>]+>', '', t, flags=re.S)
    for _ in range(8):
        t = re.sub(r'\{\{[^{}]*\}\}|\{\|.*?\|\}', '', t, flags=re.S)
    t = re.split(r'\n==+\s*(?:References|See also|Theory table|Statistics|External)', t)[0]
    t = re.sub(r'\[\[(?:File|Image|Category):[^\]]*\]\]', '', t)
    t = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r'\[https?:\S+ ?([^\]]*)\]', r'\1', t)
    t = re.sub(r"'{2,}|__\w+__", '', t)
    t = re.sub(r'^=+.*?=+\s*$', '', t, flags=re.M)
    t = re.sub(r'&nbsp;', ' ', t)
    ps = [re.sub(r'\s+', ' ', p).strip() for p in t.split('\n\n')]
    ps = [p for p in ps if len(p) > 60 and not p.startswith(('|', '{', '*', '#', ':', '}'))]
    out = ''
    for p in ps:
        if out and len(out) + len(p) > 1100:
            break
        out += ('\n\n' if out else '') + p
    if len(out) > 1300:
        out = out[:1300].rsplit('. ', 1)[0] + '.'
    return out


pages, n1, notes, bad = json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else {}, len(pos), 0, 0
for title, text in pages.items():
    if not text:
        continue
    b = chess.Board()
    try:
        for part in title.split('/')[1:]:
            b2 = re.sub(r'^\d+\s*\.+\s*', '', part.replace('_', ' ')).strip().rstrip('?!')
            m = b.parse_san(b2)
            add(b, m, SRC_WIKI)
            b.push(m)
    except ValueError:
        bad += 1
        continue
    p = prose(text)
    if p:
        db.execute('replace into note values(?,?,?)', (key(b), title, p)); notes += 1
print('Wikibooks:', notes, 'texts, new positions', len(pos) - n1, 'skipped', bad)
db.executemany('insert into pos values(?,?,?,null,null)', [(k, *v) for k, v in npos.items()])
db.executemany('insert into edge(parent,uci,san,child,w,d,l,src,li) values(?,?,?,?,0,0,0,0,0)', [(*e, *v) for e, v in nedge.items()])
db.executemany('update edge set src = src | ? where parent=? and uci=?', [(s, *e) for e, s in src.items()])
db.executemany('update edge set li=? where parent=? and uci=?', [(n, *e) for e, n in li.items()])
db.execute("replace into meta values('lichess_games', ?)", (str(len(heads)),))
db.commit()
print('total', len(pos), 'positions', len(edges), 'moves')
