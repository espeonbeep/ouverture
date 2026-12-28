"""python3 -m unittest discover tests"""
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import ouverture  # noqa
import chess
from PyQt6.QtGui import QColor
from ouverture import board, coach, content, imports, levels, names, paths, positions, principles, puzzles, rating, sound, store as st, style, widgets
from ouverture.book import Book, key, pack, unpack

BOOK = os.environ.get('OUVERTURE_BOOK')


def after(line):
    b = chess.Board()
    for t in line.split():
        b.push_san(t)
    return b


class Folder(unittest.TestCase):
    """The folder with the progress moves from its old name to the new one."""
    def setUp(self):
        import tempfile
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.base = os.path.realpath(t.name)
        self.old, self.new = os.path.join(self.base, paths.OLD), os.path.join(self.base, 'ouverture')

    def fill(self):
        os.makedirs(os.path.join(self.old, 'app', '9.0'))
        with open(os.path.join(self.old, 'user.sqlite'), 'w') as f:
            f.write('mine')

    def mine(self, folder):
        with open(os.path.join(folder, 'user.sqlite')) as f:
            return f.read() == 'mine'

    def test_first_start(self):
        self.assertEqual(paths._folder(self.base, '/usr/x.py'), self.new)
        self.assertEqual(os.listdir(self.base), [])

    def test_new_installation(self):
        self.fill()
        self.assertEqual(paths._folder(self.base, '/usr/x.py'), self.new)
        self.assertTrue(self.mine(self.new)); self.assertFalse(os.path.lexists(self.old))

    def test_old_installation(self):
        self.fill()
        here = os.path.join(self.old, 'app', '9.0', 'ouverture', 'paths.py')
        for _ in range(2):                  # the old launcher keeps finding the version
            self.assertEqual(paths._folder(self.base, here), self.new)
            self.assertTrue(self.mine(self.new)); self.assertTrue(self.mine(self.old))
        self.assertEqual(paths._folder(self.base, '/usr/x.py'), self.new)
        self.assertTrue(self.mine(self.new)); self.assertFalse(os.path.lexists(self.old))

    def test_old_windows_installation(self):
        self.fill()
        here = os.path.join(self.old, 'app', '9.0', 'ouverture', 'paths.py')
        self.assertEqual(paths._folder(self.base, here, windows=True), self.old)
        self.assertEqual(paths._folder(self.base, '/usr/x.py', windows=True), self.new)
        self.assertTrue(self.mine(self.new)); self.assertFalse(os.path.lexists(self.old))

    def test_in_use(self):
        self.fill()
        rename, os.rename = os.rename, lambda *a: (_ for _ in ()).throw(PermissionError())
        try:
            self.assertEqual(paths._folder(self.base, '/usr/x.py'), self.old)
        finally:
            os.rename = rename
        self.assertTrue(self.mine(self.old))
        link, os.symlink = os.symlink, lambda *a: (_ for _ in ()).throw(PermissionError())
        try:
            self.assertEqual(paths._folder(self.base, os.path.join(self.old, 'app', 'x.py')), self.old)
        finally:
            os.symlink = link
        self.assertTrue(self.mine(self.old)); self.assertFalse(os.path.lexists(self.new))

    def test_both(self):                    # never overwrite
        self.fill(); os.makedirs(self.new)
        self.assertEqual(paths._folder(self.base, '/usr/x.py'), self.new)
        self.assertTrue(self.mine(self.old))


class Order(unittest.TestCase):
    """1.1 comes after 1.6.0: numbering began anew."""
    def test_order(self):
        from ouverture import __version__, update
        n = lambda v: update.num(update.order(v))
        self.assertLess(update.num('1.6.0'), n('1.1')); self.assertLess(n('1.1'), n('1.2')); self.assertLess(n('1.9'), n('1.10')); self.assertLess(n('1.10'), n('2.0'))
        self.assertGreater(n(__version__), update.num('1.6.0'))
        self.assertEqual(update.shown(update.order('1.1')), '1.1')


class Rating(unittest.TestCase):
    def kind(self, b, san, best, post, bm=None, second=None, **k):
        return rating.classify(b, b.parse_san(san), best, post, b.parse_san(bm) if bm else None, second, **k)[0]

    def test_scale(self):
        b = after('e4 e5')
        self.assertEqual(self.kind(b, 'Nf3', 30, 30, 'Nf3', 25), 'best')
        self.assertEqual(self.kind(b, 'Nc3', 30, 30, 'Nf3', 30), 'excellent')         # as good, but not the first choice
        self.assertEqual(self.kind(b, 'Nc3', 30, 45, 'Nf3', 30), 'excellent')
        self.assertEqual(self.kind(b, 'Nc3', 30, 15, 'Nf3'), 'excellent')
        self.assertEqual(self.kind(b, 'd3', 30, -15, 'Nf3'), 'good')
        self.assertEqual(self.kind(b, 'a3', 30, -60, 'Nf3'), 'inaccuracy')
        self.assertEqual(self.kind(b, 'g4', 30, -150, 'Nf3'), 'mistake')
        self.assertEqual(self.kind(b, 'Ke2', 30, -600, 'Nf3'), 'blunder')
        self.assertEqual(self.kind(b, 'Nf3', 30, 30, 'Nf3', -120), 'great')
        self.assertEqual(self.kind(b, 'Nf3', 30, 28, in_book=True), 'book')
        self.assertEqual(self.kind(b, 'g4', 30, -150, in_book=True), 'mistake')

    def test_black_view(self):
        b = after('e4')
        self.assertEqual(self.kind(b, 'g5', 30, 200, 'e5'), 'mistake')

    def test_brilliant_and_miss(self):
        b = after('e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6')          # Legal's mate: 5.Nxe5!
        self.assertEqual(self.kind(b, 'Nxe5', 250, 250, 'Nxe5', 60), 'brilliant')
        self.assertEqual(self.kind(b, 'a3', 250, 0, 'Nxe5', prev_loss=.2), 'miss')
        r = after('e4 d5 exd5')
        self.assertNotEqual(self.kind(r, 'Qxd5', 30, 30, 'Qxd5', 90), 'brilliant')

    def test_accuracy(self):
        self.assertGreater(rating.accuracy([0, 0, 0]), 99)
        self.assertLess(rating.accuracy([.5, .4]), 20)


class Learning(unittest.TestCase):
    def test_srs(self):
        s = st.Store(':memory:')
        real = st.today
        try:
            s.grade(1, 'w', 'e2e4', '', True)
            self.assertEqual(s.due_count(), 0)
            for step, gap in ((1, 3), (3, 7)):
                st.today = lambda d=st.today() + dt.timedelta(step): d
                self.assertEqual(s.due_count(), 1)
                s.grade(1, 'w', 'e2e4', '', True)
                self.assertEqual(round(s.card(1, 'w')[2]), gap)
            s.grade(1, 'w', 'e2e4', '', False)
            self.assertEqual(s.due_count(), 1)
        finally:
            st.today = real

    def test_streak(self):
        s = st.Store(':memory:')
        for i in (1, 2, 3, 5):
            s.db.execute('insert into day values(?,10)', ((dt.date.today() - dt.timedelta(i)).isoformat(),))
        self.assertEqual(s.streak(), 3)
        s.add_xp(5)
        self.assertEqual(s.streak(), 4)


class Content(unittest.TestCase):
    def test_lines_legal(self):
        self.assertEqual(len({c['id'] for c in content.COURSES}), len(content.COURSES))
        for c in content.COURSES:
            after(c['line'])
            self.assertIn(c['group'], content.GROUPS)
        for s in positions.STRUCTURES:
            after(s[3])
        for e in positions.ENDGAMES:
            self.assertTrue(chess.Board(e[3]).is_valid(), e[1])

    def test_coach(self):
        b = after('e4 e5 Nf3 Nc6')
        self.assertIn('pins', coach.explain(after('e4 e5 Nf3 d6 d4'), chess.Move.from_uci('c8g4')).lower())
        self.assertTrue(coach.explain(b, chess.Move.from_uci('f1b5')).startswith('Develops'))
        self.assertEqual(coach.explain(after('f3 e5 g4'), chess.Move.from_uci('d8h4')), 'Checkmate.')

    def test_names(self):
        self.assertEqual(names.split('Sicilian Defense: Najdorf Variation, English Attack')[0], 'Sicilian Defense')
        self.assertEqual(names.san('Nxe5'), 'Nxe5')

    def test_principles(self):
        for p in principles.LIST:
            b = chess.Board(p[5]) if '/' in p[5] else after(p[5])
            self.assertTrue(b.is_valid(), p[0])
            mine = 0
            self.assertEqual(len(p[6].split()), len(p[10]), p[0])
            for t in p[6].split():
                mine += (b.turn == chess.WHITE) == (p[9] == 'w')
                b.push_san(t)
            self.assertTrue(mine, p[0])

    def test_coach_lesson(self):
        b = after('e4 e5 Nf3 Nc6 Bc4 Nd4')
        rows = coach.lesson(b, b.parse_san('Nxe5'), 'mistake', None, None, 'full', 'w')
        self.assertTrue(rows and all(len(r) == 3 for r in rows))
        for _, _, k in rows:
            self.assertTrue(k is None or k in principles.BY_KEY)

    def test_levels(self):
        for c in content.COURSES:
            self.assertTrue(400 <= c['level'] <= 2400, c['id'])
        self.assertLess(levels.variation(1000, 0, None), levels.variation(1000, 6, None) + 1)

    def test_licences(self):
        d = os.path.join(os.path.dirname(ouverture.__file__), 'licenses')
        text = open(os.path.join(d, 'README.md'), encoding='utf-8').read()
        for f in ('GPL-3.0', 'GPL-2.0', 'AGPL-3.0', 'Apache-2.0', 'CC-BY-4.0', 'CC-BY-SA-4.0', 'CC0-1.0', 'MIT-eco.json', 'MIT-chess-art'):
            self.assertGreater(os.path.getsize(os.path.join(d, f + '.txt')), 900, f)
        self.assertIn('Lichess broadcasts', text)

    def test_assets(self):
        home = os.path.dirname(ouverture.__file__)
        for _, d in board.SETS:
            for s in 'KQRBNP':
                for c in 'wb':
                    self.assertTrue(os.path.exists(f'{home}/pieces/{d}/{c}{s}.svg'), d)
        for _, d in sound.SETS:
            for n in sound.NAMES if d else ():
                self.assertTrue(os.path.exists(f'{home}/data/sounds/{d}/{n}.wav'), d)


@unittest.skipUnless(os.path.exists(BOOK or os.path.join(os.path.dirname(__file__), '../ouverture/data/book.sqlite')), 'no book')
class BookTest(unittest.TestCase):
    def setUp(self):
        self.s = st.Store(':memory:')
        self.b = Book(self.s, BOOK)

    def test_courses(self):
        for cid, side in (('caro', 'b'), ('italian', 'w'), ('kid', 'b')):
            c = next(c for c in content.COURSES if c['id'] == cid)
            lines = self.b.course(c['line'].split(), side, level=c['level'], via=c['via'])
            self.assertGreaterEqual(min(l.level for l in lines), 400)
            self.assertGreater(len(self.b.chapters(lines, 'w')), 2)
            self.assertGreater(len(lines), 20)
            choice = {}
            for l in lines:
                b = chess.Board()
                for i, u in enumerate(l.uci):
                    if i >= l.start and (i % 2 == 0) == (side == 'w'):
                        self.assertEqual(choice.setdefault(key(b), u), u)     # one repertoire move per position
                    b.push_uci(u)
                self.assertEqual(len(l.uci) % 2 == 1, side == 'w')

    def test_no_short_lines(self):
        """Every line has at least three moves of the learner, counted from the first move, unless it is mate before."""
        for c in content.COURSES:
            stuck = []
            for l in self.b.course(c['line'].split(), c['side'], via=c['via'], stuck=stuck):
                n = sum((i % 2 == 0) == (c['side'] == 'w') for i in range(len(l.uci)))
                self.assertTrue(n >= 3 or l.san[-1].endswith('#'), (c['id'], l.san))
            self.assertFalse(stuck, c['id'])

    def test_key_moves(self):
        """Every course teaches the opening it is named after."""
        for c in content.COURSES:
            root = c['line'].split()
            lines = {tuple(l.san) for l in self.b.course(root, c['side'], via=c['via'])}
            self.assertGreater(len(lines), 1, c['id'])
            for v in c['via']:
                want = root + v.split()
                if (len(want) % 2 == 1) != (c['side'] == 'w'):
                    want.pop()
                self.assertTrue(any(list(l[:len(want)]) == want for l in lines), (c['id'], v))

    def test_override(self):
        b = after('e4')
        alt = chess.Move.from_uci('c7c5')
        self.s.set_override(key(b), 'b', 'c7c5')
        self.assertEqual(self.b.pick(b, 'b').uci, alt.uci())

    def test_import(self):
        pgn = '[Event "x"]\n\n1. e4 e5 (1... a5 {Odd} 2. h4 (2. d4 a4)) 2. Nf3 *\n'
        n, moves, root = imports.import_pgn(self.s, pgn, 'Book')
        self.assertEqual((n, moves), (1, 7))
        e = next(e for e in self.b.moves(after('e4')) if e.uci == 'a7a5')
        self.assertEqual(e.comment, 'Odd')

    def test_deviation(self):
        mv = 'e2e4 e7e5 g1f3 b8c6 f1b5 a7a6 h2h4'.split()
        self.assertEqual(imports.deviation(self.b, mv, 'w'), 6)
        self.assertIsNone(imports.deviation(self.b, mv, 'b'))



def qt():
    """The one Qt application of all tests. Pictures that are kept in memory live only as long as it does."""
    from PyQt6.QtWidgets import QApplication
    qt.app = getattr(qt, 'app', None) or QApplication([])
    return qt.app


class Quick(unittest.TestCase):
    """What keeps the app fast must not change what it says."""
    def test_keys(self):
        import random
        import chess.polyglot
        rnd = random.Random(5)
        for _ in range(12):
            b = chess.Board()
            while not b.is_game_over() and b.ply() < 90:
                b.push(rnd.choice(list(b.legal_moves)))
                k = chess.polyglot.zobrist_hash(b)
                self.assertEqual(key(b), k - (1 << 64) if k >= 1 << 63 else k)

    def test_kept_course(self):
        s = st.Store(':memory:')
        lines = Book(s, BOOK).course('e4 e5 f4'.split(), 'w')
        s.keep('x a', pack(lines))
        back = unpack(s.cached('x a'))
        look = lambda ls: [(l.id, l.uci, l.san, l.weight, l.name, l.start, l.level) for l in ls]
        self.assertEqual(look(back), look(lines))
        s.keep('y a', b'')
        s.forget(but='x')
        self.assertTrue(s.cached('x a'))
        self.assertIsNone(s.cached('y a'))
        s.forget()
        self.assertIsNone(s.cached('x a'))


class Chapters(unittest.TestCase):
    """Every course leads through all of its lines, in chapters with names of their own."""
    def test_all(self):
        b = Book(st.Store(':memory:'), BOOK)
        for c in content.COURSES[::4]:
            lines = b.course(c['line'].split(), c['side'], level=c['level'], via=c['via'])
            cs = b.chapters(lines, c['side'], c['title'])
            self.assertEqual(sorted(l.id for x in cs for l in x.lines), sorted(l.id for l in lines))
            self.assertLessEqual(len(cs), 32, c['title'])
            for x in cs:
                self.assertTrue(x.title and all(l.title for l in x.lines))
                self.assertNotEqual(x.title, c['title'])
                self.assertTrue(all(l.uci[:len(x.uci)] == x.uci for l in x.lines), x.title)
                if x.uci:               # it begins with a move of the opponent, the rare ones before it
                    self.assertEqual(len(x.uci) % 2 == 0, (c['side'] == 'w') != x.rest, x.title)


class Window(unittest.TestCase):
    """The whole app without a screen."""
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from ouverture import app
        cls.qt = qt()
        s = st.Store(':memory:')
        s.set('elo', 1200); s.set('motion', False); s.set('sound', '')
        cls.w = app.Main(s)
        cls.w.apply(); cls.w.show(); cls.qt.processEvents()

    @classmethod
    def tearDownClass(cls):
        cls.w.close()

    def here(self):
        from ouverture.app import NAV
        return NAV[self.w.nav.checkedId()][0]

    def test_pages(self):
        from ouverture.app import NAV
        for name, _ in NAV:
            self.w.go(name); self.qt.processEvents()
            self.assertEqual(self.here(), name)

    def game(self, moves, side, **o):
        self.w.play(chess.Board(), side, 'Game against Stockfish', **o)
        g = self.w.extra['Game']
        self.w.engine.cancel(g)
        for t in moves.split():
            g.board.push_san(t)
        g.show_pos(); g.turn(); self.qt.processEvents()
        return g

    def test_result(self):
        for side, mood in (('w', 'win'), ('b', 'loss')):
            g = self.game('e4 e5 Bc4 Nc6 Qh5 Nf6 Qxf7#', side)
            self.assertEqual(g.result.mood, mood)
            self.assertEqual(self.here(), 'Play')
            g.escape()                      # first only the closing screen goes
            self.assertIsNone(g.result)
            self.assertIs(self.w.stack.currentWidget(), g)
        g = self.game('e3 a5 Qh5 Ra6 Qxa5 h5 h4 Rah6 Qxc7 f6 Qxd7+ Kf7 Qxb7 Qd3 Qxb8 Qh7 Qxc8 Kg6 Qe6', 'w')     # stalemate
        self.assertEqual(g.result.mood, 'draw')
        g.result.buttons[1].click()         # play again
        self.assertIsNone(g.result)
        self.assertFalse(g.over)

    def test_course(self):
        """From the page of a course through a whole chapter, and the tour."""
        w, c = self.w, next(c for c in content.COURSES if c['id'] == 'jerome')
        w.store.drop_course('jerome')
        w.open_course('jerome', c['title'], 'w')
        page = w.extra['Course']
        self.assertEqual(page.opened, {0})
        page.pick(('open', 1))
        self.assertEqual(page.opened, {0, 1})
        page.next()
        g, seen = w.extra['Lesson'], []
        self.assertEqual(g.phase, 'intro')
        for _ in range(20):
            for _ in range(400):
                if g.phase == 'end':
                    break
                if g.phase == 'intro':
                    g.go()
                elif g.phase == 'ask':
                    g.on_move(chess.Move.from_uci(g.step.uci))
                else:
                    g.advance()
            self.assertEqual(g.phase, 'end')
            seen.append(g.next.text())
            if g.next.text() == 'Done':
                break
            g.go()
        self.qt.processEvents()
        self.assertEqual(seen.count('Next variation'), len(page.chapters) - 1)
        self.assertEqual(g.result.accessibleName(), 'Opening complete!')
        self.assertEqual(len(w.store.lessons('jerome')), len(page.lines))
        w.open_course('jerome', c['title'], 'w')
        self.assertEqual(page.go_btn.text(), 'Practise again')
        page.tour()
        t = w.extra['Tour']
        t.go()
        self.assertEqual(t.at, 1)
        self.assertEqual(self.here(), 'Openings')
        t.leave()
        self.assertIs(w.stack.currentWidget(), page)

    def test_where_a_screen_belongs(self):
        self.w.endgame('Two rooks', 'Endgame')
        self.assertEqual(self.here(), 'Endgame')
        self.w.guess('Dashboard')
        self.assertEqual(self.here(), 'Middlegame')

    def test_spare(self):
        s = self.w.store
        for v, light in (('low', True), ('full', False)):
            s.set('power', v); self.w.apply()
            self.assertEqual(widgets.MOTION['light'], light)
            self.assertEqual(self.w.engine.light, light)


class Looks(unittest.TestCase):
    def test_mood_of_its_own(self):
        """An angry coach in one place is friendly in the next, and remembers the first."""
        m = widgets.Mood
        m.enter('fork')
        for _ in range(3):
            m.judge(False)
        m.enter('danish')
        self.assertEqual((m.level, m.streak), (0, 0))
        m.judge(True)
        m.enter('fork')
        self.assertEqual((m.level, m.news), (3, ''))
        m.enter('danish')
        self.assertEqual(m.streak, 1)

    def test_theme_gives_back(self):
        """A special theme brings accent and board; afterwards the own choice returns."""
        s = st.Store(':memory:')
        s.set('accent', 'wine'); s.set('board', 'walnut')
        for t in ('glass', 'club', 'linux'):
            style.match(s, t)
            self.assertEqual((s.get('accent'), s.get('board')), style.MATCH[t])
        style.match(s, 'dark')
        self.assertEqual((s.get('theme'), s.get('accent'), s.get('board')), ('dark', 'wine', 'walnut'))

    def test_sheets(self):
        for _, t in style.THEMES[1:]:
            style.choose(t, 'ink', 'slate')
            self.assertNotIn('%(', style.sheet())

    def test_readable(self):
        """Text, links and buttons of the plain themes stand out from what they are on."""
        def light(c):
            return sum(w * (v / 12.92 if v <= .04 else ((v + .055) / 1.055) ** 2.4) for w, v in zip((.2126, .7152, .0722), QColor(c).getRgbF()))

        def contrast(a, b):
            a, b = sorted((light(a), light(b)))
            return (b + .05) / (a + .05)
        for _, t in style.THEMES[1:]:
            c = style.colours(t)
            if len(c['surface']) == 9:      # translucent: depends on what is behind
                continue
            for a in ('ink', 'muted', 'accent', 'good', 'bad'):
                for b in ('bg', 'surface'):
                    self.assertGreater(contrast(c[a], c[b]), 4.3, (t, a, b))
            self.assertGreater(contrast(c['on'], c['fill']), 3.5, t)      # bold text

    def test_themes_everywhere(self):
        """The website knows the same themes, accents and boards."""
        web = os.path.join(os.path.dirname(__file__), '..', 'web')
        with open(os.path.join(web, 'js', 'pages.js'), encoding='utf-8') as f, open(os.path.join(web, 'css', 'app.css'), encoding='utf-8') as g:
            js, css = f.read(), g.read()
        for k, v in list(style.ACCENTS.items()) + list(style.BOARDS.items()):
            self.assertIn(f"{k}: ['{v[0]}', '{v[1]}'", js)
        for k, v in style.MATCH.items():
            self.assertIn(f"{k}: ['{v[0]}', '{v[1]}']", js)
            self.assertIn(f'[data-look={k}]', css)

    def test_brilliant(self):
        """Only a brilliant move shines, it ends by itself, and without animations there is none."""
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from PyQt6.QtTest import QTest
        from ouverture import board as bd
        qt()
        style.choose('light')
        b = bd.Board()
        b.speed = 20
        b.show()
        try:
            for kind, on in (('best', True), ('brilliant', False), ('brilliant', True)):
                bd.MOTION = on
                b.set_badge(None, None)
                b.set_badge(chess.E2, kind)
                QTest.qWait(120)
                self.assertEqual(b.shine is not None, kind == 'brilliant' and on)
                self.assertEqual(b.badge, (chess.E2, kind))
            b.grab()
            QTest.qWait(bd.SHINE)
            self.assertIsNone(b.shine)
            self.assertAlmostEqual(b.pop_t, 1.0)
        finally:
            bd.MOTION = True
            b.close()

    def test_clear_glass(self):
        """More transparency means a thinner tint, down to none of the light one's own colour in the way."""
        seen = []
        for c in (0, 50, 100):
            style.choose('glass', 'aqua', 'frost', clear=c)
            seen.append(style.tint())
            self.assertIn('#card', style.sheet())
        self.assertEqual(seen[0], 1)
        self.assertTrue(seen[0] > seen[1] > seen[2] < .1)
        style.choose('light')

    def test_against(self):
        """The filter “Against” names the courses whose lines really meet that opening."""
        bk = Book(st.Store(':memory:'))
        ids = {c['id'] for c in content.COURSES}
        reach = {}
        for c in content.COURSES:
            lines = bk.course(c['line'].split(), c['side'], via=c['via'])
            tot = sum(l.weight for l in lines)
            for l in lines:
                b, seen = chess.Board(), set()
                for u in l.uci:
                    b.push_uci(u); seen.add(key(b))
                for k in seen:
                    reach.setdefault((c['side'], k), {}).setdefault(c['id'], 0)
                    reach[c['side'], k][c['id']] += l.weight / tot
        first = {c['id']: c['line'].split()[0] for c in content.COURSES}
        for a in content.AGAINST:
            self.assertLessEqual(set(a['courses']), ids)
            want = set()
            for line in a['lines']:
                b = chess.Board()
                for t in line.split():
                    b.push_san(t)
                self.assertEqual(b.turn == chess.WHITE, a['side'] == 'w', a['id'])
                want |= {i for i, w in reach.get((a['side'], key(b)), {}).items() if w >= .015 and first[i] == line.split()[0]}
            self.assertEqual(set(a['courses']), want, a['id'])

    def test_historical(self):
        """The old games are there with their results, and the courses do not see their moves."""
        bk = Book(st.Store(':memory:'))
        old = bk.find_games(old=True)
        self.assertEqual([g[6] for g in old[:3]], ['1475', '1560', '1620'])
        self.assertTrue(all(not g[3] and not g[4] for g in old))
        parts = [bk.find_games(old=x) for x in ((0, 1899), (1900, 1949), (1950, 1999), (2000, 2020))]
        self.assertEqual(sum(map(len, parts)), len(old))
        self.assertTrue(all(len(p) > 40 for p in parts))
        self.assertTrue(all(1950 <= int(g[6]) <= 1999 for g in parts[2]))
        self.assertTrue(any('Kasparov' in g[1] and 'Topalov' in g[2] for g in bk.find_games('Kasparov')))
        opera = next(g for g in old if 'Opera' in g[7])
        b = chess.Board()
        for u in bk.game_moves(opera[0]).split():
            self.assertIn(chess.Move.from_uci(u), b.legal_moves)
            if b.ply() < 30:
                e, wdl = next((e, x) for e, x in bk.moves_old(b) if e.uci == u)
                self.assertGreater(wdl[0], 0)
            b.push_uci(u)
        self.assertTrue(b.is_checkmate())
        b = after('e4 b6 d4 Bb7 Bd3 f5')     # Greco’s bait: in the explorer, not in the course
        self.assertEqual([e for e, _ in bk.moves_old(b)][:len(bk.moves(b))], bk.moves(b))
        self.assertFalse(any('f7f5' in l.id for l in bk.course('e4 b6'.split(), 'b', via=['d4 Bb7 Bd3 e6']) if l.id.startswith('e2e4 b7b6 d2d4 c8b7 f1d3 f7f5')))
        self.assertLessEqual(content.HISTORICAL, {c['id'] for c in content.COURSES})

    def test_levels(self):
        """Four levels with names, and no rating anywhere."""
        from ouverture import levels
        self.assertEqual([levels.show(x) for x in levels.OWN], ['Beginner', 'Intermediate', 'Advanced', 'Master'])
        self.assertTrue(levels.fits(1350, 1200)); self.assertFalse(levels.fits(1400, 1200))

    def test_find_opening(self):
        """The search takes names, ECO codes and moves."""
        from ouverture import names
        def hits(q):
            f = names.finder(q)
            return {c['id'] for c in content.COURSES if f(c['title'], c['line'], '')}
        self.assertEqual(hits('danish'), {'danish'})
        self.assertIn('boden', hits('boden kieseritzky'))
        self.assertIn('kg', hits('King’s gambit'))
        self.assertIn('danish', hits('1.e4 e5 2.d4 exd4 3.c3'))
        self.assertNotIn('morra', hits('e4 e5'))
        self.assertEqual(len(hits('')), len(content.COURSES))
        self.assertEqual(hits('zzz'), set())
        self.assertGreater(len([c for c in content.COURSES if names.gambit(c)]), 50)

    def test_puzzle_groups(self):
        all_ = [k for _, ts in puzzles.GROUPS for k, _ in ts]
        self.assertEqual(sorted(all_), sorted(k for k, _ in puzzles.THEMES + puzzles.END_THEMES if k))


class LauncherTest(unittest.TestCase):
    OLD = '[Desktop Entry]\nType=Application\nName=Tabiya\nExec=tabiya\nIcon=tabiya\nCategories=Game;\n'

    def setUp(self):
        from ouverture import launcher, paths
        self.l, self.p, self.was = launcher, paths, paths._data
        self.d = tempfile.mkdtemp()
        self.home, self.sys = os.path.join(self.d, 'home'), os.path.join(self.d, 'sys')
        paths._data = os.path.join(self.home, 'ouverture')

    def tearDown(self):
        self.p._data = self.was
        shutil.rmtree(self.d)

    def put(self, *f, text=OLD):
        f = os.path.join(self.d, *f)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, 'w') as h:
            h.write(text)
        return f

    def test_menu(self):
        """An entry with the old name is shown with the new one, and only once."""
        self.put('sys', 'applications', 'tabiya.desktop')
        copy, other = self.put('desk', 'tabiya.desktop'), self.put('desk', 'x.desktop', text='[Desktop Entry]\nName=Other\n')
        for _ in range(2):
            self.l.linux(self.home, [self.sys], [copy, other])
            new, old = (self.l._read(os.path.join(self.home, 'applications', n)) for n in ('ouverture.desktop', 'tabiya.desktop'))
            for t in (new, old, self.l._read(copy)):
                self.assertIn('\nName=Ouverture\n', t)
                self.assertNotIn('Tabiya', t)
                self.assertTrue(os.path.isfile(re.search('(?m)^Icon=(.*)$', t)[1]))
            self.assertIn('NoDisplay=true', old); self.assertNotIn('NoDisplay', new)
            self.assertIn('Exec=tabiya', self.l._read(copy))
            self.assertIn('Name=Other', self.l._read(other))
        start = re.search('(?m)^Exec="(.*)"$', new)[1]
        cmd = self.put('bin', 'tabiya', text='#!/bin/sh\necho started "$1"\n'); os.chmod(cmd, 0o755)
        env = dict(os.environ, HOME=self.d, PATH=os.path.join(self.d, 'bin') + ':/usr/bin:/bin')
        self.assertEqual(subprocess.run([start, 'x'], env=env, capture_output=True, text=True).stdout, 'started x\n')
        # the new package brings its own entry
        os.remove(os.path.join(self.sys, 'applications', 'tabiya.desktop'))
        self.put('sys', 'applications', 'ouverture.desktop', text='[Desktop Entry]\nName=Ouverture\nExec=ouverture\n')
        self.l.linux(self.home, [self.sys])
        self.assertEqual(os.listdir(os.path.join(self.home, 'applications')), [])

    def test_nothing_to_do(self):
        self.l.linux(self.home, [self.sys])
        self.assertFalse(os.path.exists(self.home))

    def test_windows(self):
        a, b = self.put('desk', 'Tabiya.lnk', text='a'), self.put('menu', 'Tabiya.lnk', text='b')
        self.put('menu', 'Ouverture.lnk', text='c')
        self.l.windows([os.path.dirname(a), os.path.dirname(b), os.path.join(self.d, 'none')])
        self.assertEqual([os.listdir(os.path.join(self.d, x)) for x in ('desk', 'menu')], [['Ouverture.lnk']] * 2)
        self.assertEqual(self.l._read(os.path.join(self.d, 'menu', 'Ouverture.lnk')), 'c')


if __name__ == '__main__':
    unittest.main()
