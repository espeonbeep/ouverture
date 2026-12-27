"""Count how often each named variation is reached in every rating band of a Lichess month (or the start of one).
Usage: scan_elo.py book.sqlite month.pgn.zst out.json"""
import io, json, re, sqlite3, sys
import zstandard
sys.path.insert(0, __file__.rsplit('/', 2)[0])
import ouverture  # noqa
import chess

BANDS = (0, 800, 1000, 1200, 1400, 1600, 1800, 2000, 2200)      # lower bounds, average rating of both players
db = sqlite3.connect(sys.argv[1])
trie, count = {}, {}
for k, line in db.execute('select key, line from name'):
    b, t = chess.Board(), trie
    for u in line.split():
        m = b.parse_uci(u)
        s = b.san(m).rstrip('+#'); b.push(m)
        t = t.setdefault(s, {})
    t[None] = k
    count[k] = [0] * len(BANDS)
CLEAN = re.compile(r'\{[^}]*\}|\d+\.+|[?!+#]+|1-0|0-1|1/2-1/2|\*')
total, elo, ok = [0] * len(BANDS), [0, 0], False
f = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(sys.argv[2], 'rb'), read_across_frames=True), encoding='utf-8', errors='replace')
try:
    for l in f:
        c = l[:7]
        if c == '[Event ':
            ok = 'Rated Blitz' in l or 'Rated Rapid' in l or 'Rated Classical' in l
        elif c in ('[WhiteE', '[BlackE'):
            v = l.split('"')[1]; elo[c == '[BlackE'] = int(v) if v.isdigit() else 0
        elif c[:3] == '1. ' and ok and min(elo) > 0:
            a = sum(elo) / 2
            i = sum(a >= x for x in BANDS) - 1
            total[i] += 1
            t = trie
            for s in CLEAN.sub(' ', l[:2600]).split():
                t = t.get(s)
                if t is None:
                    break
                k = t.get(None)
                if k is not None:
                    count[k][i] += 1
except (zstandard.ZstdError, EOFError) as e:
    print('end of excerpt:', e)
json.dump(dict(bands=BANDS, total=total, count={str(k): v for k, v in count.items() if any(v)}), open(sys.argv[3], 'w'))
print(total, sum(total), sum(1 for v in count.values() if any(v)), 'variations seen')
