"""Reads the games printed in chess books that are in the public domain (Project Gutenberg) and writes them as PGN.
The books use the old English notation (P-K4, QKtxP, Castles); each move is matched against the legal moves, and where
the text leaves two possibilities, the rest of the game decides.
Usage: read_old_books.py FOLDER OUT.pgn    (FOLDER holds g16377.txt, g5614.txt, g33870.txt, g4913.txt)"""
import io, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import ouverture  # noqa
import chess, chess.pgn

T = {'P': 1, 'N': 2, 'B': 3, 'R': 4, 'Q': 5, 'K': 6}
FILES = {'QR': 'a', 'QN': 'b', 'QB': 'c', 'Q': 'd', 'K': 'e', 'KB': 'f', 'KN': 'g', 'KR': 'h', 'R': 'ah', 'N': 'bg', 'B': 'cf'}
PIECE = r'(?:([KQ]?[RNB]|[KQ])?(P)|([KQ]?)([RNB])|([KQ]))'


def clean(t):
    t = re.sub(r'K[tT]', 'N', t); t = re.sub(r'(?i) ?sq(uare)?\b\.?|(?<=[KQRNB])I\b', '1', t); t = re.sub(r'(?<=[PNBRQK]) ?X ?(?=[PNBRQK])', 'x', t).replace('N', 'N').replace('×', 'x').replace('—', '-').replace('–', '-')
    t = re.sub(r'(?i)castles?|\bo ?- ?o( ?- ?o)?\b|0-0(-0)?', lambda m: 'OOO' if len(re.findall('(?i)o|0', m[0])) == 3 else 'OO', t)
    t = re.sub(r'\bQR$', '', t) if t.startswith('OO') else t
    return re.sub(r'(?i)(dis|dbl|double)?\.? ?ch\.?[!?]*$|mate\.?$|e\.? ?p\.?$|[ .,!?()+]', '', t)


def scores(b, text):
    """Legal moves that fit the text, best first. Qualifiers such as the K in KKt are only a preference: old books are not strict."""
    t, out = clean(text), []
    if t.startswith('OO'):
        ms = [m for m in b.legal_moves if b.is_castling(m)]
        if t.startswith('OOO') or '(Q' in text:
            ms = [m for m in ms if b.is_queenside_castling(m)]
        return sorted(ms, key=b.is_queenside_castling)
    a = re.fullmatch(r'([PNBRQK])([a-h][1-8])?([-x])([a-h][1-8])=?([NBRQ])?', t)          # Edward Lasker's own notation
    if a:
        return [m for m in b.legal_moves if b.piece_type_at(m.from_square) == T[a[1]] and chess.square_name(m.to_square) == a[4]
                and (not a[2] or chess.square_name(m.from_square) == a[2]) and (not m.promotion or m.promotion == T[a[5] or 'Q'])]
    m = re.fullmatch(PIECE + r'(?:\(?([KQ]?[RNBKQ]?[1-8])\)?)?([-x])(.+)', re.sub(r'^([RNBQ])-(\(|\[)?([KQ]?[RNB]?\d)[)\]]?(?=[KQRNB])', r'\1\3-', t))
    if not m:
        return []
    kind = 1 if m[2] else T[m[4] or m[5]]
    half, pfile, origin, take, goal = m[3], m[1], m[6], m[7] == 'x', m[8]
    promo = None
    p = re.fullmatch(r'(.*8)[=/(]?([NBRQ])\)?', goal)
    if p:
        goal, promo = p[1], T[p[2]]

    def on(sq, spec):
        f, r = re.fullmatch(r'([KQ]?[RNB]?)([1-8])', spec).groups()
        rank = chess.square_rank(sq) + 1
        return 'abcdefgh'[chess.square_file(sq)] in FILES.get(f, '') and (rank if b.turn else 9 - rank) == int(r)
    for mv in b.legal_moves:
        if b.piece_type_at(mv.from_square) != kind or b.is_castling(mv) or b.is_capture(mv) != take:
            continue
        pen, ff = 0, 'abcdefgh'[chess.square_file(mv.from_square)]
        if take:
            g = re.fullmatch(PIECE + r'(?:\(?([KQ]?[RNB]?[1-8])\)?)?', goal)
            if not g:
                return []
            what = chess.PAWN if b.is_en_passant(mv) else b.piece_type_at(mv.to_square)
            if what != (1 if g[2] else T[g[4] or g[5]]):
                continue
            tf = 'abcdefgh'[chess.square_file(mv.to_square)]
            if g[2] and g[1] and tf not in FILES[g[1]]:
                pen += 2
            if g[3] and (tf in 'abcd') != (g[3] == 'Q'):
                pen += 1
            if g[6] and not on(mv.to_square, g[6]):
                continue
        else:
            if not re.fullmatch(r'[KQ]?[RNB]?[1-8]', goal) or not on(mv.to_square, goal):
                continue
        if mv.promotion and mv.promotion != (promo or 5):
            continue
        if pfile and ff not in FILES[pfile]:
            pen += 2
        if half and (ff in 'abcd') != (half == 'Q'):
            pen += 1
        if origin and re.fullmatch(r'[KQ]?[RNB]?[1-8]', origin) and not on(mv.from_square, origin):
            continue
        if re.search(r'ch\.?[!?]*$|\+', text) and not b.gives_check(mv):
            pen += 3
        out.append((pen, mv.uci(), mv))
    return [x[2] for x in sorted(out, key=lambda x: x[:2])]


def solve(texts):
    """Longest legal reading of the moves."""
    best, tries = [], 0

    def go(b, i):
        nonlocal best, tries
        tries += 1
        if i > len(best):
            best = list(b.move_stack)
        if i == len(texts) or tries > 60000:
            return True
        for m in scores(b, texts[i]):
            b.push(m)
            if go(b, i + 1):
                return True
            b.pop()
        return False
    go(chess.Board(), 0)
    return best


def table(lines):
    """Move texts of a game printed in two columns with notes in between."""
    want, half, out = 1, 0, []
    for l in lines:
        m = re.match(r'\s*\(?(\d+)[.)]\s*(.+?)\s*$', re.sub(r',? ?e\. ?p\.', '', l))
        if not m or int(m[1]) != want:
            continue
        cols = [x for x in re.split(r'\s{2,}', m[2].strip()) if x]
        dots = re.fullmatch(r'[.… ]+', cols[0]) is not None
        if dots != (half == 1) or len(cols) > 2 and not dots:
            continue
        looks = lambda t: re.match(r'(?i)^([KQ]{0,1}\s?(R|Kt|B)?\s?P?\s?[a-h1-8]*(\([^)]*\))?\s?(?:[a-h][1-8])?[-xX]\s?\S|castles|o ?- ?o)', t) is not None
        cols = [c for c in (cols[1:] if dots else cols) if not re.match(r'(?i)resign|draw|mate', c)]
        if not cols or not all(looks(c) for c in cols):
            continue
        if any(re.search(r'[,;:]', c) for c in cols):
            continue
        out += cols
        half = (half + len(cols)) % 2
        want += half == 0
    table.stop = next((l for l in lines if re.match(r'\s*\(?%d[.)]' % want, l)), '')
    return out


# printing errors in the books: (book, game, wrong, right)
ERRATA = [('g5614.txt', 14, 'Castles       Kt-P', 'Castles       KtxP'), ('g5614.txt', 16, 'P-Kt4              P-Kt', 'P-Kt4              PxKt'),
          ('g5614.txt', 22, 'P-Kt2', 'P-Kt3'), ('g5614.txt', 34, 'KR-Kt ', 'KR-Kt1 '), ('g5614.txt', 18, 'BxKtQ         PxB', 'BxKt          QPxB'),
          ('g5614.txt', 9, '22. ...             QxP', '21. ...             QxP'), ('g33870.txt', 3, 'P K 4', 'P - K 4'),
          ('g4913.txt', 1, '(18) ... Ktxd2', '(18) ...  Ktxd2')]
# results the books leave out or print wrongly (None: the moves do not fit the result, the game is left out)
RESULTS = [('Morphy', 'Harrwitz', '1858', 69, '1-0'), ('Petrov', 'Russian', '1837', 53, '1-0'), ('Chigorin', 'Pillsbury', '', 52, None), ('Philadelphia', 'New York', '1857', 81, None),
           ('Salwe', 'Marshall', '1908', 74, None), ('Capablanca', 'Alexander', '1913', 57, None), ('Yates', 'Gunsberg', '1914', 49, None), ('Rotlewi', 'Rubinstein', '1907', 50, '0-1'), ('Chajes', 'Capablanca', '1916', 119, '1-0'),
           ('Showalter', 'Lasker', '1917', 59, '0-1'), ('Edward Lasker', 'Capablanca', '1915', 80, '0-1')]
NAMES = {'Lasker, Dr': 'Emanuel Lasker', 'Lasker, E': 'Emanuel Lasker', 'Lewis, Dr': 'Dr. Lewis', 'Tartakower': 'Savielly Tartakower', 'Burn': 'Amos Burn', 'Leonhardt': 'Paul Leonhardt', 'Marshall': 'Frank Marshall', 'Spielmann': 'Rudolf Spielmann', 'Prokes': 'Ladislav Prokeš',
         'Tarrasch': 'Siegbert Tarrasch', 'Capablanca': 'José Raúl Capablanca', 'Griffith': 'Richard Griffith', 'Gunston': 'William Gunston', 'Mason': 'James Mason', 'Gunsberg': 'Isidor Gunsberg',
         'Blackburne': 'Joseph Blackburne', 'Em. Lasker': 'Emanuel Lasker', 'Emanuel Lasker': 'Emanuel Lasker', 'Dr. E. Lasker': 'Emanuel Lasker', 'E. Lasker': 'Emanuel Lasker', 'Ed. Lasker': 'Edward Lasker',
         'Eduard Lasker': 'Edward Lasker', 'Edward Lasker': 'Edward Lasker', 'Salwe': 'Georg Salwe', 'Teichmann': 'Richard Teichmann', 'Schlechter': 'Carl Schlechter', 'Janowski': 'Dawid Janowski',
         'Rubinstein': 'Akiba Rubinstein', 'Aljechin': 'Alexander Alekhine', 'Niemzowitsch': 'Aron Nimzowitsch', 'Yates': 'Fred Yates', 'Englund': 'Fritz Englund', 'Forgacz': 'Leó Forgács',
         'Esser': 'Johannes Esser', 'Atkins': 'Henry Atkins', 'Barry': 'John Barry', 'Blanco': 'Rafael Blanco', 'Alapin': 'Semyon Alapin', 'John': 'Walter John', 'Mieses': 'Jacques Mieses',
         'Barasz': 'Zsigmond Barász', 'Reti': 'Richard Réti', 'Cohn': 'Erich Cohn', 'Rotlewi': 'Georg Rotlewi', 'Bernstein': 'Ossip Bernstein', 'Dus Chotimirski': 'Fyodor Dus-Chotimirsky',
         'Vidmar': 'Milan Vidmar', 'Thomas': 'George Alan Thomas', 'Asztalos': 'Lajos Asztalos', 'Snosko-Borovski': 'Eugene Znosko-Borovsky', 'Chajes': 'Oscar Chajes', 'Morrison': 'John Morrison',
         'Amateurs in consultation': 'Amateurs in consultation', 'Showalter': 'Jackson Showalter', 'Morphy': 'Paul Morphy', 'Boucher': 'Boucher', 'Harrwitz': 'Daniel Harrwitz', 'Bird': 'Henry Bird',
         'Potier': 'Potier', 'Petroff': 'Alexander Petrov', '3 Russian Amateurs': 'Three Russian amateurs', 'Tchigorin': 'Mikhail Chigorin', 'Pillsbury': 'Harry Pillsbury', 'Cochrane': 'John Cochrane',
         'Staunton': 'Howard Staunton', 'Jaenisch': 'Carl Jaenisch', 'Capdebo': 'Capdebo', 'McCabe': 'McCabe', 'Montgomery': 'Hardman Montgomery', 'Horwitz': 'Bernhard Horwitz',
         'St. Amant': 'Pierre de Saint-Amant', 'Popert': 'William Popert', 'Buckle': 'Henry Buckle', 'Anderssen': 'Adolf Anderssen', 'Hillel': 'Hillel', 'Marache': 'Napoleon Marache',
         'der Laza': 'Tassilo von der Lasa', 'Steinitz': 'Wilhelm Steinitz', 'Philadelphia': 'Philadelphia', 'New York': 'New York', 'Meek': 'Alexander Meek', 'Deschapelles': 'Alexandre Deschapelles',
         'Evans': 'William Davies Evans', 'Henderson': 'Henderson', 'De la Bourdonnais': 'Louis de La Bourdonnais', 'La Bourdonnais': 'Louis de La Bourdonnais', 'McDonnell': 'Alexander McDonnell',
         'Walker': 'George Walker', 'Daniels': 'Daniels', 'Stanley': 'Charles Stanley', 'Rousseau': 'Eugène Rousseau', 'Schulten': 'John Schulten', 'Bledow': 'Ludwig Bledow',
         'Von Bilguer': 'Paul von Bilguer', 'Lewis, Dr.': 'Dr. Lewis', 'Szen': 'József Szén', 'Kipping': 'Robert Kipping', 'Desloges': 'Desloges', 'Kieseritzky': 'Lionel Kieseritzky',
         'Bornemann': 'Bornemann', 'Janowsky': 'Dawid Janowski', 'Lasker, E.': 'Emanuel Lasker', 'Lasker, Dr.': 'Emanuel Lasker', 'Bierwirth': 'Bierwirth', 'Preti': 'Jean Preti', 'Clements': 'Clements',
         'Thompson': 'James Thompson', 'Zukertort': 'Johannes Zukertort'}
# what is known about the undated games of the Blue Book
YEARS = [('Morphy', 'Marache', 1857), ('Morphy', '', 1858), ('Bourdonnais', 'McDonnell', 1834), ('Staunton', 'Saint-Amant', 1843), ('Staunton', 'Popert', 1840), ('Staunton', 'Horwitz', 1846),
         ('Staunton', 'Harrwitz', 1846), ('Staunton', 'Cochrane', 1842), ('Stanley', 'Rousseau', 1845), ('Schulten', 'Horwitz', 1846), ('Steinitz', 'Zukertort', 1872), ('Lasker', 'Tarrasch', 1908)]


def full(n):
    n = n.strip().rstrip('.')
    for k in sorted(NAMES, key=len, reverse=True):
        if n == k or k in n:
            return NAMES[k]
    return n


def book(path, head):
    L = open(path, encoding='utf-8').read().split('\n')
    at = [i for i, l in enumerate(L) if re.match(head, l)] + [len(L)]
    return [L[a:b] for a, b in zip(at, at[1:])]


def main():
    d, out, n = sys.argv[1], open(sys.argv[2], 'w', encoding='utf-8'), 0

    seen = set()

    def put(w, b, res, date, event, moves, src):
        nonlocal n
        key = w.split()[-1] + ' ' + ' '.join(m.uci() for m in moves.move_stack[:36])     # the same game may be printed in two books
        if key in seen or any(not m for m in moves.move_stack):
            return
        for a, c, d2, ply, right in RESULTS:
            if a in w and c in b and date in d2 and moves.ply() == ply:
                res = right
        if not res:
            return
        seen.add(key)
        date = date.replace('1012', '1912')
        g = chess.pgn.Game.from_board(moves)
        g.headers.clear()
        for k, v in (('Event', event), ('Date', date), ('White', w), ('Black', b), ('Result', res), ('Source', src)):
            g.headers[k] = v
        print(g, end='\n\n', file=out); n += 1

    text = open(os.path.join(d, 'g16377.txt'), encoding='utf-8').read()
    part = io.StringIO(re.sub(r'\{PGN \d+\}', '', text[text.index('[Event "Blindfold'):text.index('End of PGN Supplement')]))
    while (g := chess.pgn.read_game(part)):
        w, b, res = g.headers['White'], g.headers['Black'], g.headers['Result']
        nobody = any(re.search(r'\?|(?i:amateur)|Berlin Chess|Player|^[A-Z]\.?$|----|Mead', x) for x in (w, b)) and 'Russian' not in b
        if nobody or g.errors or g.board() != chess.Board() or len(list(g.mainline_moves())) < 20:
            print('left out:', w, '-', b); continue
        w, b = full(w), full(b)
        if b == 'Wilhelm Steinitz' and w == 'Johannes Zukertort':       # a Steinitz Gambit: the text of the book has it right
            w, b = b, w
        year = re.sub(r'\D', '', g.headers['Date'][:4]) or next((str(y) for p, q, y in YEARS if (p in w or p in b) and (q in w or q in b)), '')
        ev = {'Blindfold Exhibition': 'Paris, blindfold', '?': ''}.get(g.headers['Event'], g.headers['Event'])
        put(w, b, res, year, ev or ('Philadelphia' if 'Philadelphia' in g.headers['Site'] else ''), g.end().board(), 'The Blue Book of Chess')
    toc = open(os.path.join(d, 'g5614.txt'), encoding='utf-8').read()
    toc = {int(a): (p, y) for a, p, y in re.findall(r'(?m)^ +(\d+)\. .*?\(([^()]*?),? ?(\d{4})\)', toc[toc.index('Tartakower-Burn (Carls') - 30:][:4000])}
    for f, head, src in (('g5614.txt', r'\s*GAME N[Oo]\. \d+', 'Chess Strategy'), ('g33870.txt', r'GAME \d+\. ', 'Chess Fundamentals'), ('g4913.txt', r'GAME +NO\. \d', 'Chess and Checkers')):
        for part in book(os.path.join(d, f), head):
            no = int(re.search(r'\d+', part[0])[0])
            for ff, g, a, c in ERRATA:
                if (ff, g) == (f, no):
                    part = [l.replace(a, c) if a in l + ' ' and l[:9].isspace() | (f != 'g5614.txt') else l for l in part]
            if (f, no) == ('g5614.txt', 1):
                part = [('          15. ...            Q-Kt4ch' if l.strip() == 'Q-Kt4ch' else l) for l in part]
            if (f, no) == ('g33870.txt', 12):
                part = [y for l in part for y in ([l, '        4. ........               P x P'] if l.strip() == '4. B - Q 3' else [l])]
            if f == 'g5614.txt':
                part = [l for l in part if not re.match(r' {0,3}\d', l)] if no not in (40,) else part
            t = table(part); ms = solve(t)
            top = '  '.join(x.strip() for x in part[:14])
            who = re.search(r'White: *(.+?)\.? +Black: *(.+?)(?:  |$)', top)
            who = {('g5614.txt', 18): ('Emanuel Lasker', 'José Raúl Capablanca'), ('g4913.txt', 1): ('Jackson Showalter', 'Edward Lasker'), ('g4913.txt', 2): ('Edward Lasker', 'José Raúl Capablanca')}.get((f, no)) or who.groups()
            if f == 'g5614.txt':
                where, year = toc.get(no, ('', ''))
            else:
                where, year = {('g4913.txt', 1): ('Lexington, Western Championship', '1917'), ('g4913.txt', 2): ('New York', '1915')}.get((f, no)) or re.search(r'\(([^()]*?),? (\d{4})\)', top).groups()
            b = chess.Board()
            for m in ms:
                b.push(m)
            whole = '\n'.join(part)
            end = re.findall(r'(?i)\bresigns|\bdrawn?\b\.?$', whole, re.M)
            res = b.result() if b.is_checkmate() else '1/2-1/2' if end and end[-1].lower().startswith('draw') else ('0-1' if b.turn else '1-0') if end else '*'
            ok = len(ms) == len(t) and len(t) > 20
            if not ok or res == '*':
                print('' if ok else 'INCOMPLETE', f, no, who, len(ms), 'of', len(t), t[len(ms) - 1:len(ms) + 1], res, 'next:', table.stop.strip()[:60])
            if ok:
                put(full(who[0]), full(who[1]), res, year, where, b, src)
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'historic', 'famous.txt'), encoding='utf-8'):
        if l.startswith('#') or not l.strip():
            continue
        w, b, year, ev, res, mv = [x.strip() for x in l.split(' | ')]
        c = chess.Board()
        for t in mv.split():
            c.push_san(t)
        assert not c.is_checkmate() or c.result() == res, l
        put(w, b, res, year, ev, c, 'famous')
    print(n, 'games')


if __name__ == '__main__':
    main()
