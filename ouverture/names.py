"""Opening names and move notation."""
import re
import unicodedata

# SCID abbreviates families; map them to the full names so that lessons are not grouped twice
SHORT = {
    'Sicilian': 'Sicilian Defense', 'Spanish': 'Ruy Lopez', 'French': 'French Defense', 'Caro-Kann': 'Caro-Kann Defense', 'Vienna': 'Vienna Game',
    'Alekhine': 'Alekhine Defense', 'English': 'English Opening', 'Italian': 'Italian Game', 'Scotch': 'Scotch Game', 'Petroff': "Petrov's Defense",
    'Russian Game': "Petrov's Defense", 'Dutch': 'Dutch Defense', 'Slav': 'Slav Defense', 'Semi-Slav': 'Semi-Slav Defense',
    'QGD': "Queen's Gambit Declined", 'QGA': "Queen's Gambit Accepted", 'QGD Slav': 'Slav Defense', 'QGD Semi-Slav': 'Semi-Slav Defense',
    'QGD Tarrasch': 'Tarrasch Defense', 'KID': "King's Indian Defense", "King's Indian": "King's Indian Defense",
    'Nimzo-Indian': 'Nimzo-Indian Defense', "Queen's Indian": "Queen's Indian Defense", 'Bogo-Indian': 'Bogo-Indian Defense',
    'Grünfeld': 'Grünfeld Defense', 'Neo-Grünfeld': 'Neo-Grünfeld Defense', 'Catalan': 'Catalan Opening',
    'Scandinavian': 'Scandinavian Defense', 'KGA': "King's Gambit Accepted", 'KGD': "King's Gambit Declined", 'Budapest': 'Budapest Defense',
    'Four Knights': 'Four Knights Game', 'Three Knights': 'Three Knights Opening', 'Bird': 'Bird Opening', 'Old Indian': 'Old Indian Defense',
    'Van Geet': 'Van Geet Opening', 'Trompowsky': 'Trompowsky Attack', 'Philidor': 'Philidor Defense', 'Pirc': 'Pirc Defense',
    'Réti': 'Réti Opening', 'Reti': 'Réti Opening', 'Benoni': 'Benoni Defense', 'Tarrasch': 'Tarrasch Defense',
    'Nimzowitsch': 'Nimzowitsch Defense', 'Modern': 'Modern Defense', 'Two Knights': 'Two Knights Defense',
}
# the same variation under a short and a long name
SPECIAL = {k: k + ' Variation' for k in ('Classical', 'Exchange', 'Advance', 'Winawer', 'Najdorf', 'Dragon', 'Symmetrical', 'Fianchetto', 'Closed', 'Open')}
SPECIAL.update({'Berlin': 'Berlin Defense', 'Morphy': 'Morphy Defense', 'Marshall': 'Marshall Attack'})

NOTATION = 'en'
MOVE = re.compile(r'(?<![A-Za-z])[KQRBN][a-h1-8]?x?[a-h][1-8](?![0-9a-z])')
_DE = str.maketrans('NBRQ', 'SLTD')
_FIG = str.maketrans('KQRBN', '♔♕♖♗♘')


def pretty(name):
    fam, _, rest = name.partition(':')
    out = SHORT.get(fam, fam)
    if rest:
        out += ': ' + ', '.join(SPECIAL.get(x.strip(), x.strip()) for x in rest.split(','))
    return moves_in(out)


def split(name):
    """(family, variation, sub-variation)"""
    fam, colon, rest = pretty(name).partition(': ')
    if not colon:
        fam, _, sub = fam.partition(', ')
        return fam, '', sub
    var, _, sub = rest.partition(', ')
    if var[:1].isdigit():
        return fam, '', rest
    return fam, var, sub


def _parts(name):
    xs = [x.strip().replace('Defence', 'Defense') for x in re.split(r': |, | - ', pretty(name))]
    return [x for x in xs if x and not x[0].isdigit() and not x.startswith(('with ', 'without ', 'Main Line'))]


def special(name):
    """The most exact part of a name: "Two Knights Defense" of "Italian Game: Two Knights Defense, 4.d3"."""
    return (_parts(name) or [''])[-1]


def parts(name):
    return [plain(x) for x in _parts(name)]


def same(name, told):
    """Is this one of the names told before? The kind, like Variation or Attack, does not count."""
    core = lambda x: re.sub(r' (variation|defense|attack|gambit|system|opening|game|line)$', '', x)
    a = core(plain(name))
    return any(a == core(t) for t in told)


def plain(s):
    return re.sub(r"['’]", '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())


_TOKEN = re.compile(r'(o-o(-o)?|[kqrbn]?[a-h]?[1-8]?x?[a-h][1-8](=[qrbn])?)[+#]?')


def finder(text):
    """found(title, line, eco) for a search by name, by ECO code or by the first moves, like "1.e4 c5"."""
    words = re.sub(r'\b\d+\.+\s*', '', plain(text)).split()
    names = [x for w in words for x in w.split('-') if x]
    moves = [w.rstrip('+#') for w in words] if words and all(_TOKEN.fullmatch(w) for w in words) else None

    def found(title, line, eco):
        if moves:
            own = [w.rstrip('+#') for w in line.lower().split()]
            n = min(len(own), len(moves))
            return bool(n) and own[:n] == moves[:n] and (len(moves) <= len(own) or n > 1)
        hay = plain(title).replace('-', ' ')
        return all(w in hay or eco.lower().startswith(w) for w in names)
    return found


SHARP = {'maxlange', 'marshall', 'traxler', 'hillbilly'}         # give material without being called gambit
ANSWERS = {'valbin', 'vbenko', 'vbudapest', 'venglund', 'vevans', 'vbdg'}     # take the material of a gambit instead of giving some


def gambit(course):
    return course['id'] in SHARP or 'ambit' in course['title'] and course['id'] not in ANSWERS


def san(s):
    if NOTATION == 'de':
        return s.translate(_DE).replace('O', '0')
    if NOTATION == 'fig':
        return s.translate(_FIG)
    return s


def moves_in(text):
    """Show moves inside running text in the chosen notation."""
    return text if NOTATION == 'en' else MOVE.sub(lambda m: san(m[0]), text).replace('O-O', '0-0' if NOTATION == 'de' else 'O-O')


def san_line(sans, start_ply=0):
    out = []
    for i, s in enumerate(sans, start_ply):
        if i % 2 == 0:
            out.append(f'{i // 2 + 1}.{san(s)}')
        elif i == start_ply:
            out.append(f'{i // 2 + 1}…{san(s)}')
        else:
            out.append(san(s))
    return ' '.join(out)
