"""Read a monthly Lichess file (or just its start): count opening moves of good club players.
Usage: scan_lichess.py file.pgn.zst output.pickle"""
import io, pickle, re, sys
import zstandard

CLEAN = re.compile(r'\{[^}]*\}|\d+\.+|[?!]+|1-0|0-1|1/2-1/2|\*')
heads, n, elo, ok, res = [], 0, [0, 0], False, 1
R = {'1-0': 0, '1/2-1/2': 1, '0-1': 2}
f = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(sys.argv[1], 'rb'), read_across_frames=True), encoding='utf-8', errors='replace')
try:
    for l in f:
        c = l[:7]
        if c == '[Event ':
            ok = 'Rated Blitz' in l or 'Rated Rapid' in l or 'Rated Classical' in l
        elif c == '[Result':
            res = R.get(l.split('"')[1], -1)
        elif c == '[WhiteE':
            v = l.split('"')[1]; elo[0] = int(v) if v.isdigit() else 0
        elif c == '[BlackE':
            v = l.split('"')[1]; elo[1] = int(v) if v.isdigit() else 0
        elif c[:3] == '1. ':
            n += 1
            if ok and res >= 0 and min(elo) >= 1600:
                t = CLEAN.sub(' ', l[:2600]).split()[:24]
                if len(t) >= 10:
                    heads.append((' '.join(t), res))
except (zstandard.ZstdError, EOFError) as e:
    print('end of the excerpt:', e)
heads.sort()
pickle.dump(heads, open(sys.argv[2], 'wb'))
print(n, 'games read,', len(heads), 'used')
