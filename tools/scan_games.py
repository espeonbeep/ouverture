"""Step 1: read the games of the official Lichess broadcasts -> move sequences (fast, no legality check).
The monthly files are on https://database.lichess.org/#broadcasts (CC BY-SA 4.0).

Usage: scan_games.py OUTPUT.pickle DIR...
build_book.py checks legality; there every position is computed only once.
"""
import glob, io, os, pickle, re, sys
from multiprocessing import Pool
import zstandard

TAG = re.compile(r'^\[(\w+)\s+"(.*)"\]\s*$')
JUNK = re.compile(r'\{[^}]*\}|;[^\n]*|\$\d+')
NUM = re.compile(r'^\d+\.*')
RES = {'1-0': 0, '1/2-1/2': 1, '0-1': 2}
PLIES = 32
TITLE = re.compile(r'^(W?[GFIC]M|NM) ')
MIN_ELO, MODEL_ELO = 2200, 2550
ENGINE = re.compile(r'960|freestyle|TCEC|CCRL|engine|computer|\bbots?\b|stockfish|lc0|leela|komodo|berserk|\bodds\b', re.I)


def moves_of(text):
    text = JUNK.sub(' ', text)
    while '(' in text:
        new = re.sub(r'\([^()]*\)', ' ', text)
        if new == text:
            return []
        text = new
    out = []
    for tok in text.split():
        if tok in RES or tok == '*':
            break
        tok = NUM.sub('', tok).rstrip('!?')
        if tok:
            out.append(tok)
    return out


def scan(path):
    out, tags, body = [], {}, []
    month = re.search(r'\d{4}-\d\d', os.path.basename(path))[0]

    def flush():
        res = RES.get(tags.get('Result'))
        if res is None or 'FEN' in tags or not body:
            return
        def elo(k):
            v = tags.get(k, '')
            return int(v) if v.isdigit() else 0
        we, be = elo('WhiteElo'), elo('BlackElo')
        if min(we, be) < MIN_ELO or tags.get('Variant', 'Standard') != 'Standard':
            return
        if any(ENGINE.search(tags.get(k, '')) for k in ('Event', 'BroadcastName', 'White', 'Black')):
            return
        mv = moves_of('\n'.join(body))
        if len(mv) < 10:
            return
        head = ' '.join(mv[:PLIES])
        key = hash(' '.join(mv))
        meta = None
        if (we + be) / 2 >= MODEL_ELO and 30 <= len(mv) <= 160:
            year = next((y for y in (tags.get('Date', '')[:4], tags.get('UTCDate', '')[:4]) if y.isdigit()), month[:4])
            meta = (TITLE.sub('', tags.get('White', '?')), TITLE.sub('', tags.get('Black', '?')), we, be, res,
                    year, tags.get('BroadcastName') or tags.get('Event', ''), ' '.join(mv))
        out.append((key, head, res, meta))

    with open(path, 'rb') as raw:
        f = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(raw, read_across_frames=True), encoding='utf-8', errors='replace')
        for line in f:
            m = TAG.match(line)
            if m:
                if body:
                    flush(); tags, body = {}, []
                tags[m[1]] = m[2]
            elif line.strip():
                body.append(line)
    flush()
    return out


if __name__ == '__main__':
    os.environ.setdefault('PYTHONHASHSEED', '0')
    files = [f for d in sys.argv[2:] for f in glob.glob(d + '/**/*broadcast*.pgn.zst', recursive=True)]
    seen, heads, model = set(), [], []
    with Pool() as p:
        for part in p.imap_unordered(scan, files, chunksize=1):
            for key, head, res, meta in part:
                if key in seen:
                    continue
                seen.add(key)
                heads.append((head, res))
                if meta:
                    model.append(meta)
    heads.sort(); model.sort()
    print(len(files), 'files', len(heads), 'games', len(model), 'model game candidates')
    pickle.dump((heads, model), open(sys.argv[1], 'wb'))
