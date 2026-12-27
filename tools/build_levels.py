"""Grade every named variation by rating. Run after scan_elo.py.
Usage: build_levels.py book.sqlite elo.json"""
import json, os, sqlite3, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import ouverture  # noqa
import chess
from ouverture import levels
from ouverture.book import key
from ouverture.content import COURSES

RATE, MIN_N = 1 / 3000, 20
d = json.load(open(sys.argv[2]))
MID = (700, 900, 1100, 1300, 1500, 1700, 1900, 2100, 2350)
roots = {}
for c in COURSES:
    b = chess.Board()
    for t in c['line'].split():
        b.push_san(t)
    k = key(b)
    roots[k] = min(c['level'], roots.get(k, 9999))
db = sqlite3.connect(sys.argv[1])
db.executescript('drop table if exists level; create table level(key integer primary key, lvl int, n int, elo int);')
rows = []
for k, line in db.execute('select key, line from name').fetchall():
    b, base, at = chess.Board(), 900, 0
    for i, u in enumerate(line.split(), 1):
        b.push_uci(u)
        r = roots.get(key(b))
        if r is not None:
            base, at = r, i
    c = d['count'].get(str(k), [])
    n, seen = sum(c), None
    if n >= MIN_N:
        seen = next((lo for lo, x, tot in zip(d['bands'], c, d['total']) if x >= 3 and x / tot >= RATE), 2000)
    elo = round(sum(x * m for x, m in zip(c, MID)) / n) if n >= 50 else None
    rows.append((k, levels.variation(base, b.ply() - at, seen), n, elo))
db.executemany('insert into level values(?,?,?,?)', rows)
db.execute("replace into meta values('elo_games', ?)", (str(sum(d['total'])),))
db.commit()
h = {}
for r in rows:
    h[levels.tier(r[1])] = h.get(levels.tier(r[1]), 0) + 1
print({levels.tier_name(i): h[i] for i in sorted(h)})
