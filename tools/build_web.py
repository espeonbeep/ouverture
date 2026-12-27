"""Write the data of the website (web/) from the databases of the desktop app.

Usage: build_web.py [STOCKFISH_NPM_PACKAGE_DIR]"""
import json, os, re, shutil, sqlite3, sys, zlib
top = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, top)
import ouverture  # noqa
from ouverture import board, content, names, positions, principles, puzzles, sound
web, src = os.path.join(top, 'web'), os.path.join(top, 'ouverture')
M = 0xffffffff


def imul(a, b):
    return (a * b) & M


def h53(s):
    """cyrb53, the same function as in web/js/rules.js"""
    a, b = 0xdeadbeef, 0x41c6ce57
    for c in s:
        a = imul(a ^ ord(c), 2654435761); b = imul(b ^ ord(c), 1597334677)
    a = imul(a ^ (a >> 16), 2246822507) ^ imul(b ^ (b >> 13), 3266489909)
    b = imul(b ^ (b >> 16), 2246822507) ^ imul(a ^ (a >> 13), 3266489909)
    n, out = 4294967296 * (2097151 & b) + a, ''
    while n:
        n, r = divmod(n, 36)
        out = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + out
    return out or '0'


def write(name, rows):
    p = os.path.join(web, 'data', name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        if isinstance(rows, list):
            f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows) + '\n]\n')
        else:
            json.dump(rows, f, ensure_ascii=False, indent=1)
    print(name, os.path.getsize(p) // 1024, 'KB')


if __name__ == '__main__':
    db = sqlite3.connect(os.path.join(src, 'data', 'book.sqlite'))
    hashes, index, rows = {}, {}, []
    pos = db.execute('select key, epd, cp, best from pos order by ply, key').fetchall()
    for i, (k, epd, cp, best) in enumerate(pos):
        hashes[k], index[k] = h53(' '.join(epd.split()[:3])), i
    if len(set(hashes.values())) != len(hashes):
        print('positions that differ only in en passant:', len(hashes) - len(set(hashes.values())))
    kids = {}
    for p, *e in db.execute('select parent, uci, san, child, w, d, l, li, src from edge'):
        kids.setdefault(p, []).append(e)
    old = {}
    for p, u, san, child, *wdl in db.execute('select parent, uci, san, child, w, d, l from old'):
        old.setdefault(p, {})[u] = san, child, wdl
    for k, epd, cp, best in pos:
        mine = old.get(k, {})
        r = [hashes[k], str(cp), best or '-']
        for uci, san, child, w, d, l, li, s in kids.get(k, ()):
            r.append(','.join(map(str, (uci, san, index[child], w, d, l, li, s, *(mine.pop(uci)[2] if uci in mine else ())))))
        for u, (san, child, wdl) in mine.items():      # only in historical games: the courses leave these out
            r.append(','.join(map(str, (u, san, index[child], 0, 0, 0, 0, -1, *wdl))))
        rows.append(' '.join(r))
    write('book.json', rows)
    write('names.json', [[hashes[k], eco, n, line, lvl, seen, elo] for k, eco, n, line, lvl, seen, elo in db.execute(
        'select n.key, eco, name, line, lvl, n, elo from name n join level l on l.key=n.key order by eco, length(line)')])
    write('notes.json', {hashes[k]: [t, x] for k, t, x in db.execute('select key, title, text from note')})
    games, per = [], {}
    for w, b, res, year, ev, mv, old in db.execute('select white, black, result, year, event, moves, old from game order by we+be desc, year'):
        mv = zlib.decompress(mv).decode()
        root = ' '.join(mv.split()[:6])
        per[root] = per.get(root, 0) + (not old)
        if old or per[root] <= 3:
            games.append([w, b, res, year, ev, mv, old])
    write('games.json', games)
    pz = sqlite3.connect(os.path.join(src, 'data', 'puzzles.sqlite'))
    themes, bands = {}, {}
    order = [t for t, _ in puzzles.THEMES + puzzles.END_THEMES if t]
    order = list(dict.fromkeys(order))
    for t, pid in pz.execute('select theme, pid from theme'):
        themes.setdefault(pid, []).append(order.index(t))
    for rid, *r in pz.execute('select rowid, id, fen, moves, rating from puzzle'):
        bands.setdefault(r[3] // 100 * 100, []).append(r + [sorted(themes.get(rid, []))])
    shutil.rmtree(os.path.join(web, 'data', 'puzzles'), ignore_errors=True)
    for b, r in sorted(bands.items()):
        write(f'puzzles/{b}.json', r)
    meta = dict(db.execute('select k, v from meta'))
    write('content.json', dict(
        courses=content.COURSES, gambits=[c['id'] for c in content.COURSES if names.gambit(c)], historical=[c['id'] for c in content.COURSES if c['id'] in content.HISTORICAL], groups=content.GROUPS, against=content.AGAINST, freeBooks=content.FREE_BOOKS, generalBooks=content.GENERAL_BOOKS,
        structures=positions.STRUCTURES, endgames=positions.ENDGAMES, principles=principles.LIST, principleGroups=principles.GROUPS,
        themes=puzzles.THEMES, endThemes=puzzles.END_THEMES, puzzleGroups=puzzles.GROUPS, themeOrder=order, bands=sorted(bands),
        counts=dict(pz.execute('select theme, count(*) from theme group by theme')), puzzles=pz.execute('select count(*) from puzzle').fetchone()[0],
        short=names.SHORT, special=names.SPECIAL, pieces=board.SETS, games=len(games),
        sizes={k[7:]: int(v) for k, v in meta.items() if k.startswith('course:')},
        meta={k: int(v) for k, v in meta.items() if not k.startswith('course:')}, positions=len(pos), variations=db.execute('select count(*) from name').fetchone()[0]))
    for a, b in (('data/sounds', 'sounds'), ('licenses', 'licenses')):
        shutil.copytree(os.path.join(src, a), os.path.join(web, b), dirs_exist_ok=True, ignore=shutil.ignore_patterns('correct?.wav'))
    shutil.copytree(os.path.join(src, 'pieces'), os.path.join(web, 'pieces'), dirs_exist_ok=True)
    p = os.path.join(web, 'pieces', 'LICENSES.md')
    text = open(p, encoding='utf-8').read().replace('`ouverture/licenses`', '`licenses`')
    open(p, 'w', encoding='utf-8').write(text)
    if len(sys.argv) > 1:
        for f in os.listdir(os.path.join(sys.argv[1], 'bin')):
            if 'lite-single' in f or f.endswith('-asm.js'):
                shutil.copy(os.path.join(sys.argv[1], 'bin', f), os.path.join(web, 'engine', re.sub(r'stockfish-\d+', 'stockfish', f)))
        shutil.copy(os.path.join(sys.argv[1], 'Copying.txt'), os.path.join(web, 'engine', 'LICENSE.txt'))
