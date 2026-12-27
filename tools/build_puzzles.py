"""A selection from the Lichess puzzle database (CC0): well-rated puzzles, spread over ratings and themes.
Usage: build_puzzles.py lichess_db_puzzle.csv.zst puzzles.sqlite [COUNT]"""
import csv, io, os, random, sqlite3, sys
import zstandard
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import ouverture  # noqa
from ouverture.puzzles import END_THEMES, THEMES
KEEP = {t for t, _ in THEMES + END_THEMES if t}
N = int(sys.argv[3]) if len(sys.argv) > 3 else 60000
random.seed(64)
PER = 260                                   # per theme and band of 100
f = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(sys.argv[1], 'rb'), read_across_frames=True), encoding='utf-8')
bins, seen = {}, 0
for r in csv.DictReader(f):
    if int(r['Popularity']) < 88 or int(r['NbPlays']) < 700 or int(r['RatingDeviation']) > 88:
        continue
    rt = int(r['Rating'])
    th = [t for t in r['Themes'].split() if t in KEEP]
    seen += 1
    row = (r['PuzzleId'], r['FEN'], r['Moves'], rt, tuple(th))
    for t in th:
        b = bins.setdefault((t, rt // 100), [0, []])
        b[0] += 1
        if len(b[1]) < PER:
            b[1].append(row)
        else:
            j = random.randrange(b[0])
            if j < PER:
                b[1][j] = row
rows = {x[0]: x for b in bins.values() for x in b[1]}
rows = list(rows.values())
random.shuffle(rows)
rows = rows[:N]
if os.path.exists(sys.argv[2]):
    os.remove(sys.argv[2])
db = sqlite3.connect(sys.argv[2])
db.executescript('create table puzzle(id text, fen text, moves text, rating int); create table theme(theme text, pid int, primary key(theme, pid)) without rowid;')
for i, x in enumerate(rows, 1):
    db.execute('insert into puzzle(rowid, id, fen, moves, rating) values(?,?,?,?,?)', (i, *x[:4]))
    db.executemany('insert into theme values(?,?)', [(t, i) for t in x[4]])
db.execute('create index pr on puzzle(rating)')
db.commit()
print(seen, 'suitable,', len(rows), 'taken,', os.path.getsize(sys.argv[2]) // 1024, 'KB')
