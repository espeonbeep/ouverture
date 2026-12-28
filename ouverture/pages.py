"""Pages without a board: Dashboard, Openings, Course, Principles, Middlegame, Endgame, Play, Games, Settings, Welcome."""
import datetime as dt
import os
import random

import chess
from PyQt6.QtCore import QRectF, QSize, Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor, QKeySequence, QPainterPath, QPen, QShortcut
from PyQt6.QtWidgets import (QButtonGroup, QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
                             QSlider, QSpinBox, QStackedWidget, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from . import __version__, engine, imports, levels, names, paths, principles, sound, style, update
from .board import SETS, SPEEDS, Board, later, piece_renderer
from .content import AGAINST, COURSES, FREE_BOOKS, GENERAL_BOOKS, GROUPS, HISTORICAL
from .positions import ENDGAMES, STRUCTURES
from .puzzles import GROUPS as PUZZLES
from .widgets import Flow, Gallery, Shelf, Marker, Tree, Veil, Avatar, MOTION, logo, tick, Picker, Progress, Week, button, clear, label, open_url, row, rule, scroll

ROLE = Qt.ItemDataRole.UserRole
SIDE = {'w': 'White', 'b': 'Black'}
BY_ID = {c['id']: c for c in COURSES}
FIRST = {'e4': GROUPS[:2], 'd4': GROUPS[2:4], 'other': GROUPS[4:]}
STATES = ('', 'learned', 'solid', 'mastered')


class Page(QWidget):
    def __init__(self, app, title):
        super().__init__()
        self.app = app
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(32, 26, 32, 24)
        self.v.setSpacing(14)
        self.title = label(title, 'h1')
        self.v.addWidget(self.title)

    def refresh(self):
        pass


def tree(headers, widths, stretch=0, on=None):
    t = Tree(headers, widths, stretch)
    t.setUniformRowHeights(True)
    t.setVerticalScrollMode(QTreeWidget.ScrollMode.ScrollPerPixel)
    if on:
        t.itemActivated.connect(on)
        t.itemClicked.connect(on)
    return t


def bold(it):
    f = it.font(0)
    f.setBold(True)
    it.setFont(0, f)
    return it


def dim(it):
    for c in range(it.columnCount()):
        it.setForeground(c, QColor(style.T['muted']))


def tabs(owner, stack, titles):
    """Row of tab buttons for a stacked widget."""
    g = QButtonGroup(owner)
    h = QHBoxLayout()
    h.setSpacing(0)
    for i, t in enumerate(titles):
        b = button(t, lambda i=i: stack.setCurrentIndex(i), 'tab')
        b.setCheckable(True)
        b.setChecked(i == 0)
        g.addButton(b, i)
        h.addWidget(b)
    g.marker = Marker(g, below=True)
    h.addStretch()
    return g, h


def card(title, *rows):
    """Box on the dashboard; rows are widgets, layouts or gaps."""
    f = QFrame(objectName='card')
    v = QVBoxLayout(f)
    v.setContentsMargins(18, 14, 18, 16); v.setSpacing(8)
    if title:
        v.addWidget(label(title, 'h2'))
    for x in rows:
        v.addStretch() if x is None else v.addSpacing(x) if isinstance(x, int) else v.addWidget(x) if isinstance(x, QWidget) else v.addLayout(x)
    return f


class Dashboard(Page):
    """Everything at a glance: what comes next, the day's goal, and a way into every kind of training."""
    rising = None               # its cards are just coming up

    def __init__(self, app):
        super().__init__(app, 'Ouverture')
        self.v.removeWidget(self.title)
        self.day = label('', 'muted')
        t = QVBoxLayout()
        t.setSpacing(0)
        t.addStretch(); t.addWidget(self.title); t.addWidget(self.day); t.addStretch()
        h = QHBoxLayout()
        h.setSpacing(16)
        self.mark = QLabel()
        h.addWidget(self.mark); h.addLayout(t, 1)
        self.v.addLayout(h)
        w = QWidget(objectName='plain')
        self.grid = QGridLayout(w)
        self.grid.setContentsMargins(0, 0, 12, 0)
        self.grid.setSpacing(14)
        self.v.addWidget(scroll(w), 1)
        self.wide = None

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.wide is not None and self.wide != self.is_wide():
            self.place()

    def is_wide(self):
        return self.width() > 960 * style.SCALE

    def refresh(self):
        if self.rising:
            self.rising.stop()
            self.rising = None
        clear(self.grid)
        s, app, today = self.app.store, self.app, dt.date.today()
        self.mark.setPixmap(logo(64, self.devicePixelRatioF()))
        st, xp, goal = s.streak(), s.xp_on(today), s.get('goal')
        self.day.setText(f'{today:%A}, {today.day} {today:%B}' + (f'  ·  {st} day{"" if st == 1 else "s"} in a row' if st else ''))
        mine = s.courses()
        fresh = not mine
        if fresh:
            mine = [(c['id'], c['title'], c['side'], None) for c in app.suggestions()]

        # what comes next
        cid, title, side, root = mine[0]
        line = app.next_line(app.course(cid, root, side)[1], s.lessons(cid))
        done, total = app.course_progress(cid, root, side)
        b = Board()
        b.loud, b.speed = False, 0
        b.setMinimumSize(200, 200); b.setFixedSize(200, 200)
        b.flip = side == 'b'
        if line:
            pos = chess.Board()
            for u in line.uci[:line.start + 1]:
                pos.push_uci(u)
            b.show_board(pos, pos.peek() if pos.move_stack else None)
        p = Progress(6)
        p.set(done / total if total else 0)
        t = QVBoxLayout()
        t.setSpacing(6)
        for x in (label('Start here' if fresh else 'Go on here', 'muted'), label(title, 'h1'), label(f'{SIDE[side]}  ·  {done} of {total} lines', 'muted'), p):
            t.addWidget(x)
        t.addSpacing(6)
        t.addLayout(row(button('Continue' if done else 'Start lesson', lambda: app.next_lesson(cid, title, side, root), 'primary'),
                        button('See the course', lambda: app.open_course(cid, title, side, root))))
        t.addStretch()
        h = QHBoxLayout()
        h.setSpacing(20)
        h.addWidget(b, 0, Qt.AlignmentFlag.AlignTop); h.addLayout(t, 1)
        first = card(None, h)

        p = Progress(8)
        p.set(xp / goal)
        w = Week()
        w.goal = goal
        w.data = [('Mon Tue Wed Thu Fri Sat Sun'.split()[d.weekday()], s.xp_on(d)) for d in (today - dt.timedelta(i) for i in range(6, -1, -1))]
        aim = card('Daily goal', label(f'{xp} of {goal} points' + ('  ·  done' if xp >= goal else ''), 'muted'), p, 4, w, None)

        # ways into training
        due = s.due_count()
        tiles = Shelf(wide=200, lines=1)
        tiles.edge, tiles.counted = 0, False
        go = {'review': app.review if due else lambda: app.go('Openings'), 'puzzle': lambda: app.puzzle('', 'Mixed puzzles', 'Dashboard'), 'guess': lambda: app.guess('Dashboard'), 'play': lambda: app.go('Play')}
        tiles.opened.connect(lambda k: go[k]())
        tiles.show_groups([('Practise', [
            dict(data='review', title='Review', text=f'{due} position{"" if due == 1 else "s"} to repeat' if due else 'Nothing is due', near=bool(due)),
            dict(data='puzzle', title='Puzzles', text=f'Your level: {levels.show(s.get("puzzle_rating"))}'),
            dict(data='guess', title='Guess the move', text='Think like a master'),
            dict(data='play', title='Play', text=f'Stockfish: {strength(s.get("level"))}')])])

        # courses and numbers
        rows = [label(f'These suit your level: {levels.show(app.elo())}.', 'muted')] if fresh else []
        for cid2, title2, side2, root2 in mine[1:4]:        # the first one is the big card above
            d, n = app.course_progress(cid2, root2, side2)
            p = Progress(4)
            p.set(d / n if n else 0)
            g = QGridLayout()
            g.setContentsMargins(0, 2, 0, 2)
            g.setHorizontalSpacing(16); g.setVerticalSpacing(3)
            g.addWidget(button(title2, lambda a=(cid2, title2, side2, root2): app.open_course(*a), 'link'), 0, 0)
            g.addWidget(label(f'{SIDE[side2]}  ·  {d} of {n} lines', 'muted'), 1, 0)
            g.addWidget(p, 2, 0)
            g.addWidget(button('Continue' if d else 'Start', lambda a=(cid2, title2, side2, root2): app.next_lesson(*a)), 0, 1, 3, 1, Qt.AlignmentFlag.AlignVCenter)
            g.setColumnStretch(0, 1)
            rows.append(g)
        rows.append(row(button('All openings', lambda: app.go('Openings'), 'link')))
        courses = card('Also for you' if fresh else 'Your other courses' if len(mine) > 1 else 'More courses', *rows, None)
        g = QGridLayout()
        g.setHorizontalSpacing(24); g.setVerticalSpacing(0)
        for i, (n, t) in enumerate(((s.card_count(), 'positions learned'), (s.puzzle_stats()[1], 'puzzles solved'), (s.xp_total(), 'points in total'), (levels.show(app.elo()), 'your level'))):
            g.addWidget(label(str(n), 'num'), i // 2 * 3, i % 2)
            g.addWidget(label(t, 'muted'), i // 2 * 3 + 1, i % 2)
        g.setRowMinimumHeight(2, 8)
        k = principles.LIST[today.toordinal() % len(principles.LIST)]
        numbers = card('So far', g, 10, row(label('Principle of the day:', 'muted', False), button(k[3], lambda: app.show_principle(k[0]), 'link'), spacing=6), None)
        self.parts = first, aim, tiles, courses, numbers
        self.place()

    def place(self):
        """The cards in two columns, or one below the other in a narrow window."""
        self.wide = self.is_wide()
        first, aim, tiles, courses, numbers = self.parts
        while self.grid.count():
            self.grid.takeAt(0)
        spots = ((0, 0, 1, 1), (0, 1, 1, 1), (1, 0, 1, 2), (2, 0, 1, 1), (2, 1, 1, 1)) if self.wide else tuple((i, 0, 1, 1) for i in range(5))
        for i in range(6):
            self.grid.setRowStretch(i, 0)
        for w, at in zip((first, aim, tiles, courses, numbers), spots):
            self.grid.addWidget(w, *at)
            w.show()
        self.grid.setColumnStretch(0, 3); self.grid.setColumnStretch(1, 2 if self.wide else 0)
        self.grid.setRowStretch(3 if self.wide else 5, 1)


class Openings(Page):
    def __init__(self, app):
        super().__init__(app, 'Openings')
        self.places = {}
        self.stack = QStackedWidget()
        self.tabs, h = tabs(self, self.stack, ('Courses', 'All variations', 'Your own books'))
        h.addWidget(button('Free board', lambda: app.explore([], 'Explorer', False, 'Openings')))
        self.v.addLayout(h)
        self.v.addWidget(self.stack, 1)

        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(12)
        self.by = QComboBox()
        self.by.addItems(['By first move', 'By level'])
        self.find = QLineEdit()
        self.find.setPlaceholderText('Find an opening: name, moves or ECO, like “gambit”, “e4 c5” or “B90”')
        self.find.setAccessibleName('Search openings')
        self.find.setClearButtonEnabled(True)
        self.find.textChanged.connect(lambda _: self.fill_courses())
        QShortcut(QKeySequence.StandardKey.Find, self, activated=self.search_here)
        self.by.setAccessibleName('Group courses')
        self.by.setCurrentIndex(app.store.get('group_by'))
        self.by.currentIndexChanged.connect(lambda i: (app.store.set('group_by', i), self.fill_courses()))

        def chip(text, on, tip=None):
            b = button(text, None, 'chip', tip)
            b.setCheckable(True); b.setChecked(on)
            return b
        self.side = QButtonGroup(self)
        sides = [chip(t, i == 0, g) for i, (t, g) in enumerate((('Both colors', 'Every course'), ('White', 'Only openings you play with White'), ('Black', 'Only openings you play with Black')))]
        for i, b in enumerate(sides):
            self.side.addButton(b, i)
        self.side.idClicked.connect(self.pick_side)
        self.first = {k: chip(t, False, g) for k, t, g in (('e4', '1.e4', 'Openings after 1.e4'), ('d4', '1.d4', 'Openings after 1.d4'), ('other', 'Other', 'All other first moves'))}
        for k, b in self.first.items():
            b.clicked.connect(lambda _, k=k: self.pick_first(k))
        self.against = QComboBox()
        self.against.setAccessibleName('Against an opening')
        self.against.setMaxVisibleItems(16)
        self.against.activated.connect(lambda _: self.pick_against())
        self.fill_against()
        self.sharp = chip('Gambits', False, 'Only openings that offer material')
        self.sharp.toggled.connect(lambda _: self.fill_courses())
        self.old = chip('Historical', False, 'Openings of earlier times that are rarely played today')
        self.old.toggled.connect(lambda _: self.fill_courses())
        self.fit = chip('My level', app.store.get('only_mine'))
        self.fit.toggled.connect(lambda b: (app.store.set('only_mine', b), self.fill_courses()))
        gaps = [QFrame(objectName='rule') for _ in range(1)]
        for g in gaps:
            g.setFixedSize(1, 24)
        self.flt_btn = button('Filter', None, 'chip', 'First move, opponent, kind and level')
        self.flt_btn.setCheckable(True)
        v.addLayout(row(self.find, *sides, self.flt_btn, spacing=8, stretch=False))
        self.filters = QFrame(objectName='card')
        f = QVBoxLayout(self.filters)
        f.setContentsMargins(14, 12, 14, 12); f.setSpacing(10)
        self.wipe = button('Reset', self.no_filters, 'link')
        f.addLayout(Flow(*self.first.values(), gaps[0], self.sharp, self.old, self.fit))
        f.addLayout(row(self.against, self.by, self.wipe, spacing=10))
        self.filters.hide()
        self.flt_btn.toggled.connect(self.filters.setVisible)
        v.addWidget(self.filters)
        self.courses = Gallery()
        self.courses.opened.connect(lambda d: app.open_course(*d))
        self.shelf = scroll(self.courses)
        self.shelf.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.empty = label('No course fits this choice.', 'muted')
        self.more = button('', self.see_foe, 'link')
        v.addWidget(self.empty)
        v.addWidget(self.more)
        v.addWidget(self.shelf, 1)
        self.none = button('', self.search_all, 'link')
        v.addWidget(self.none)
        v.addStretch()                 # only takes room while the shelf is hidden
        self.stack.addWidget(w)

        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(0, 0, 0, 0)
        self.q = QLineEdit()
        self.q.setPlaceholderText('Name or ECO code, for example “Najdorf” or “B90”')
        self.q.setClearButtonEnabled(True)
        self.tier = QComboBox()
        self.tier.setAccessibleName('Level')
        self.tier.addItem('All levels', None)
        for i in range(len(levels.TIERS)):
            self.tier.addItem(levels.tier_name(i), i)
        self.count = label('', 'muted')
        self.flt = button('', self.unfilter, 'link')
        self.found = tree(['Opening', 'Level', 'ECO', 'Moves'], (0, 118, 50, 380), on=self.open_found)
        self.found.itemExpanded.connect(self.expand)
        self.q.textChanged.connect(self.search)
        self.tier.currentIndexChanged.connect(lambda _: self.search())
        v.addLayout(row(self.q, self.tier, stretch=False))
        v.addWidget(self.flt); v.addWidget(self.count)
        v.addWidget(self.found, 1)
        self.stack.addWidget(w)
        self.prefix = ''

        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(0, 8, 0, 0); v.setSpacing(12)
        v.addWidget(label('Read in PGN files from books, Lichess studies or courses. All variations and comments join your book and can be trained like any other course.', 'muted'))
        v.addLayout(row(button('Open PGN file', self.load_pgn, 'primary')))
        self.own = tree(['Title', 'Moves', 'Added'], (0, 90, 120), on=self.open_own)
        self.own.setRootIsDecorated(False)
        v.addWidget(self.own, 1)
        v.addWidget(label('Free online', 'h2'))
        for n, u in FREE_BOOKS:
            v.addWidget(button(n, lambda u=u: open_url(u), 'link', u))
        v.addWidget(label('Further reading', 'h2'))
        v.addWidget(label('\n'.join(GENERAL_BOOKS), 'muted'))
        self.stack.addWidget(w)
        self.filled = False
        self.stack.currentChanged.connect(self.fill_directory)

    def show_tab(self, i):
        self.tabs.button(i).setChecked(True)
        self.stack.setCurrentIndex(i)

    def refresh(self):
        self.fill_courses()
        self.fill_directory()
        self.own.clear()
        for iid, title, side, root, at in self.app.store.db.execute('select id, title, side, root, at from import order by id desc').fetchall():
            n = self.app.store.db.execute('select count(*) from uedge where import_id=?', (iid,)).fetchone()[0]
            it = QTreeWidgetItem([title, str(n), at[:10]])
            it.setData(0, ROLE, (iid, title, root))
            self.own.addTopLevelItem(it)

    def fill_directory(self, _=0):
        """The list of all variations is only made when somebody wants to see it."""
        if not self.filled and self.stack.currentIndex() == 1:
            self.search()
            self.filled = True

    def search_here(self):
        box = self.q if self.stack.currentIndex() == 1 else self.find
        if self.stack.currentIndex() == 2:
            self.show_tab(0)
        box.setFocus(); box.selectAll()

    def see_foe(self):
        a = self.against.currentData()
        b = chess.Board()
        for t in a['lines'][0].split():
            b.push_san(t)
        self.show_from(' '.join(m.uci() for m in b.move_stack), a['name'])

    def search_all(self):
        self.show_tab(1)
        self.q.setText(self.find.text())

    # --- filters: color, first move, opening of the opponent
    def fill_against(self):
        """The openings on offer in the list, for the chosen color."""
        box, now, side = self.against, self.against.currentData(), ' wb'[max(0, self.side.checkedId())]
        box.clear()
        box.addItem('Against any opening', None)
        for s, t in (('w', 'You play White'), ('b', 'You play Black')):
            if side in (' ', s):
                box.addItem(t)
                box.model().item(box.count() - 1).setEnabled(False)
                for a in AGAINST:
                    if a['side'] == s:
                        box.addItem('Against ' + a['name'], a)
        box.setCurrentIndex(next((i for i in range(1, box.count()) if now and (box.itemData(i) or {}) == now), 0))

    def no_filters(self):
        for b in (*self.first.values(), self.sharp, self.old, self.fit):
            b.setChecked(False)
        self.against.setCurrentIndex(0)
        self.filtered()

    def pick_side(self, _=0):
        self.fill_against()
        self.filtered()

    def pick_first(self, k):
        for x, b in self.first.items():
            b.setChecked(x == k and b.isChecked())
        a = self.against.currentData()
        if a and self.first[k].isChecked() and self.first_of(a) != k:
            self.against.setCurrentIndex(0)
        self.filtered()

    def pick_against(self):
        a = self.against.currentData()
        for k, b in self.first.items():
            b.setChecked(b.isChecked() and (not a or self.first_of(a) == k))
        self.filtered()

    @staticmethod
    def first_of(a):
        m = a['lines'][0].split()[0]
        return m if m in FIRST else 'other'

    def filtered(self):
        self.shelf.verticalScrollBar().setValue(0)
        self.fill_courses()

    def fill_courses(self):
        elo, want = self.app.elo(), self.find.text()
        typed, found = bool(want.strip()), names.finder(want)
        side, first, foe = ' wb'[self.side.checkedId()].strip(), next((k for k, b in self.first.items() if b.isChecked()), None), self.against.currentData()
        some = side or first or foe or self.sharp.isChecked() or self.old.isChecked()
        on = sum(map(bool, (first, foe, self.sharp.isChecked(), self.old.isChecked(), self.fit.isChecked())))
        self.flt_btn.setText(f'Filter ({on})' if on else 'Filter')
        self.wipe.setVisible(bool(on))
        self.fit.setToolTip(f'Only what suits your level: {levels.show(elo)}')
        self.none.setText(f'Search all {self.app.book.names_total():,} variations for “{want.strip()}”' if typed else '')
        self.none.setVisible(typed)
        self.more.setVisible(bool(foe))
        if foe:
            self.more.setText(f'See all variations: {foe["name"]}')
            self.empty.setText('No course fits this choice.' if foe['courses'] else 'There is no course against this opening yet. You can study its variations:')
        else:
            self.empty.setText('No course fits this choice.')
        ok = lambda c: (found(c['title'], c['line'], self.app.book.eco(c['line'])) and (not self.sharp.isChecked() or names.gambit(c)) and (not self.old.isChecked() or c['id'] in HISTORICAL) and (not side or c['side'] == side)
                        and (not first or c['group'] in FIRST[first]) and (not foe or c['side'] == foe['side'] and c['id'] in foe['courses'])
                        and (typed or not self.fit.isChecked() or levels.fits(c['level'], elo) and levels.tier(c['level']) >= levels.tier(elo) - 1))
        mine, groups = self.app.store.courses(), []
        own = [self.card_of(*c) for c in mine if c[0] not in BY_ID and found(c[1], '', '') and side in ('', c[2])] if not first and not foe and not self.sharp.isChecked() and not self.old.isChecked() else []
        if own:
            groups.append(('Your own courses', own))
        if not typed and not some and not self.fit.isChecked():
            open_ = [c for c in (self.card_of(*c) for c in mine if c[0] in BY_ID) if c['done'] < c['total']]
            if open_:
                groups.append(('Keep going', open_[:3]))
        pick = lambda f: [self.card_of(c['id'], c['title'], c['side'], None) for c in sorted(COURSES, key=lambda c: c['level'] if self.by.currentIndex() else 0) if f(c) and ok(c)]
        if self.by.currentIndex():
            groups += [(levels.tier_name(i), pick(lambda c, i=i: levels.tier(c['level']) == i)) for i in range(len(levels.TIERS))]
        else:
            groups += [(g, pick(lambda c, g=g: c['group'] == g)) for g in GROUPS]
        groups = [g for g in groups if g[1]]
        self.empty.setVisible(not groups); self.shelf.setVisible(bool(groups))
        self.courses.show_groups(groups)

    def card_of(self, cid, title, side, root):
        c = BY_ID.get(cid)
        if cid not in self.places:
            b = chess.Board()
            sans = c['line'].split() if c else []
            if c and c['via'] and any(x is not c and x['line'] == c['line'] for x in COURSES):      # the moves that set it apart
                sans += c['via'][0].split()
            for t in sans or (root or '').split():
                b.push_san(t) if c else b.push_uci(t)
            self.places[cid] = b, names.san_line(sans)
        b, moves = self.places[cid]
        done, total = self.app.course_progress(cid, root, side)
        return dict(data=(cid, title, side, root), title=title, moves=moves, position=b, last=b.peek() if b.move_stack else None,
                    flip=side == 'b', side=SIDE[side], level=levels.show(c['level']) if c else '', near=bool(c) and levels.fits(c['level'], self.app.elo()), done=done, total=total)

    # --- directory
    def show_from(self, prefix, title):
        """All named variations that start with these moves."""
        self.prefix = prefix
        self.flt.setText(f'Only variations of {title}. Show all')
        for w in (self.q, self.tier):
            w.blockSignals(True)
        self.q.clear(); self.tier.setCurrentIndex(0)
        for w in (self.q, self.tier):
            w.blockSignals(False)
        self.filled = True
        self.search()
        self.show_tab(1)

    def unfilter(self):
        self.prefix = ''
        self.search()

    def search(self, _=None):
        self.flt.setVisible(bool(self.prefix))
        self.found.clear()
        text, tier, book = self.q.text(), self.tier.currentData(), self.app.book
        if not text and not self.prefix:        # everything: a tree of families
            fams = {}
            for r in book.search('', 10 ** 6, '', tier):
                fams.setdefault(names.split(r[1])[0], []).append(r)
            total = sum(map(len, fams.values()))
            self.count.setText(f'{total:,} named variations in {len(fams):,} openings')
            for fam in sorted(fams, key=lambda f: (-len(fams[f]), f)):
                self.found.addTopLevelItem(self.branch(fam, fams[fam], 0))
            return
        hits = book.search(text, 400 if text else 5000, self.prefix, tier)
        self.count.setText(f'{len(hits)}{"+" if len(hits) == 400 else ""} variations')
        for r in hits:
            self.found.addTopLevelItem(self.leaf(r, names.pretty(r[1])))

    def branch(self, title, rows, depth):
        it = bold(QTreeWidgetItem([title, levels.show(min(rows, key=lambda r: len(r[2]))[3]), '', f'{len(rows)} variation{"s" if len(rows) != 1 else ""}']))
        it.setData(1, ROLE, (rows, depth))
        it.setChildIndicatorPolicy(QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator)
        return it

    def leaf(self, r, text):
        eco, name, line, lvl = r
        b, sans = chess.Board(), []
        for u in line.split():
            sans.append(b.san(chess.Move.from_uci(u)))
            b.push_uci(u)
        it = QTreeWidgetItem([text, levels.show(lvl), eco, names.san_line(sans)])
        it.setToolTip(0, names.pretty(name)); it.setToolTip(3, names.san_line(sans))
        it.setData(0, ROLE, line)
        if not levels.fits(lvl, self.app.elo()):
            dim(it)
        return it

    def expand(self, it):
        d = it.data(1, ROLE)
        if not d or it.childCount():
            return
        rows, depth = d
        subs = {}
        for r in rows:
            subs.setdefault(names.split(r[1])[1] if depth == 0 else r[2], []).append(r)
        for k, rs in sorted(subs.items(), key=lambda x: (x[0] != '', -len(x[1]), x[0])):
            if depth == 0 and k and len(rs) > 1:
                it.addChild(self.branch(k, rs, 1))
            else:
                for r in rs:
                    f, v, s = names.split(r[1])
                    it.addChild(self.leaf(r, (s or 'Main position') if depth else ', '.join(x for x in (v, s) if x) or f))

    def open_found(self, it, _=0):
        line = it.data(0, ROLE)
        if line is None:
            it.setExpanded(not it.isExpanded())
            return
        line = line.split()
        self.app.explore(line, it.toolTip(0), len(line) % 2 == 0 and bool(line), 'Openings')

    # --- own books
    def load_pgn(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Open PGN', os.path.expanduser('~'), 'PGN (*.pgn);;All files (*)')
        if path:
            self.import_file(path)

    def import_file(self, path):
        with open(path, 'rb') as f:
            raw = f.read()
        try:
            text = raw.decode('utf-8-sig')
        except UnicodeDecodeError:
            text = raw.decode('latin-1')
        n, moves, _ = imports.import_pgn(self.app.store, text, os.path.splitext(os.path.basename(path))[0])
        self.app.forget_courses()
        if not moves:
            QMessageBox.information(self, 'PGN', 'The file has no games that begin at the starting position.')
        self.refresh()

    def open_own(self, it, _=0):
        iid, title, root = it.data(0, ROLE)
        self.app.explore(root.split(), title, False, 'Openings')


class Course(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        v = QVBoxLayout(self)
        v.setContentsMargins(32, 18, 32, 24)
        v.setSpacing(12)
        v.addLayout(row(button('Back', lambda: app.go('Openings'), 'link'), 1, button('Reset course', self.reset, 'link'), stretch=False))
        self.title = label('', 'h1')
        self.sub = label('', 'muted')
        v.addWidget(self.title); v.addWidget(self.sub)
        h = QHBoxLayout()
        h.setSpacing(32)
        v.addLayout(h, 1)
        left = QWidget()
        self.text = QVBoxLayout(left)
        self.text.setContentsMargins(0, 0, 12, 0)
        self.text.setSpacing(8)
        self.left = sc = scroll(left)
        h.addWidget(sc)
        r = QVBoxLayout()
        r.setSpacing(12)
        self.go_btn = button('', self.next, 'primary')
        self.var_btn = button('Learn variation', self.learn_variation)
        r.addLayout(row(self.go_btn, self.var_btn, button('Explorer', self.explore, tip='Look at the opening move by move'), spacing=10))
        self.tree = tree(['Variation', 'Level', 'Moves', 'Status'], (0, 118, 70, 90), on=self.pick)
        self.tree.headerItem().setToolTip(1, 'The level at which the line is worth learning')
        self.tree.setTextElideMode(Qt.TextElideMode.ElideMiddle)     # the end tells the lines apart
        self.tree.currentItemChanged.connect(lambda it, _: self.selected(it))
        r.addWidget(self.tree, 1)
        self.note = label('', 'muted')
        r.addWidget(self.note)
        h.addLayout(r, 1)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.left.setFixedWidth(max(270, min(400, round(self.width() * .32))))

    def show_course(self, cid, title, side, root):
        self.cid, self.side, self.root = cid, side, root
        self.title.setText(title)
        self.name = title
        c, elo = BY_ID.get(cid), self.app.elo()
        lines, units = self.app.course(cid, root, side)
        self.lines = lines
        done = self.app.store.lessons(cid)
        clear(self.text)
        first = names.san_line(lines[0].san[:lines[0].start]) if lines else ''
        self.sub.setText('  ·  '.join(x for x in (SIDE[side], levels.show(c['level']) if c else '', first, f'{len(lines)} lines') if x))
        T, m = self.text, names.moves_in

        def block(head, items):
            if items:
                T.addSpacing(6)
                T.addWidget(label(head, 'h2'))
                for i in items:
                    T.addWidget(i if isinstance(i, QWidget) else label(i))
        if c:
            T.addWidget(label(m(c['idea'])))
            block('Plans', [m(x) for x in c['plans']])
            block('Watch out', [m(c['watch'])])
            block('Books', c['books'] or GENERAL_BOOKS[:2])
            block('Videos', [button(n, lambda u=u: open_url(u), 'link', u) for n, u in c['videos']])
        q = 'chess opening ' + (c['title'] if c else title)
        T.addWidget(button('Search YouTube for more', lambda: open_url('https://www.youtube.com/results?search_query=' + q.replace(' ', '+')), 'link'))
        ms = lines[0].uci[:lines[0].start] if lines else []
        prefix = ' '.join(ms)
        n = len(self.app.book.find_games('', prefix, 60)) if ms else 0
        if n:
            T.addWidget(button(f'Master games in this opening ({n}{"+" if n == 60 else ""})', lambda: self.app.show_games(prefix, title), 'link'))
        T.addStretch()

        # --- variation > sub-variation > line
        self.tree.clear()
        self.nextline = None
        later = 0
        for unit, subs in units:
            ls = [l for _, x in subs for l in x]
            top = bold(QTreeWidgetItem([unit, levels.show(min(l.level for l in ls)), '', f'{sum(l.id in done for l in ls)} / {len(ls)}']))
            top.setToolTip(0, unit)
            top.setIcon(0, tick(sum(l.id in done for l in ls), len(ls)))
            top.setData(1, ROLE, ls)
            self.tree.addTopLevelItem(top)
            for sub, x in subs:
                parent = top
                if sub and len(subs) > 1 and len(x) > 1:
                    parent = QTreeWidgetItem([sub, levels.show(min(l.level for l in x)), '', f'{sum(l.id in done for l in x)} / {len(x)}'])
                    parent.setData(1, ROLE, x)
                    parent.setToolTip(0, sub)
                    parent.setIcon(0, tick(sum(l.id in done for l in x), len(x)))
                    top.addChild(parent)
                prev = None
                for l in x:
                    at = 0                  # from the first move; after that only where the line differs from the one above
                    while prev and at < min(len(l.uci), len(prev.uci)) - 1 and l.uci[at] == prev.uci[at]:
                        at += 1
                    prev = l
                    text = ('… ' if at else '') + names.san_line(l.san[at:], at)
                    if sub and parent is top:
                        text = f'{sub}:  {text}'
                    mine = sum(1 for i in range(len(l.san)) if (i % 2 == 0) == (side == 'w'))
                    it = QTreeWidgetItem([text, levels.show(l.level), str(mine), STATES[done[l.id][0]] if l.id in done else ''])
                    it.setIcon(0, tick(l.id in done))
                    it.setToolTip(0, (names.pretty(l.name) + '\n' if l.name else '') + names.san_line(l.san))
                    it.setData(0, ROLE, l)
                    if not levels.fits(l.level, elo):
                        dim(it)
                        later += 1
                    parent.addChild(it)
        self.nextline = self.app.next_line(units, done)
        if self.nextline is None and lines:         # everything learned: weakest line first
            self.nextline = min(lines, key=lambda l: done.get(l.id, (0, 0)))
        if self.nextline and self.tree.topLevelItemCount():
            for i in range(self.tree.topLevelItemCount()):
                if self.nextline in self.tree.topLevelItem(i).data(1, ROLE):
                    self.tree.topLevelItem(i).setExpanded(True)
        self.selected(None)
        self.note.setText(f'Grey lines are above your level ({levels.show(elo)}). They come last, but you can start them at any time.' if later else '')
        self.note.setVisible(bool(later))
        self.go_btn.setText('Continue' if done else 'Start course')
        self.go_btn.setEnabled(bool(lines))

    def selected(self, it):
        d = it.data(1, ROLE) if it else None
        self.group = d if isinstance(d, list) else None
        self.var_btn.setEnabled(bool(self.group))
        self.var_btn.setToolTip('' if self.group else 'Select a variation in the list first')

    def pick(self, it, _=0):
        l = it.data(0, ROLE)
        if hasattr(l, 'uci'):
            self.app.lesson(self.cid, self.name, self.side, self.root, l)

    def learn_variation(self):
        done = self.app.store.lessons(self.cid)
        todo = [l for l in self.group if l.id not in done] or sorted(self.group, key=lambda l: done[l.id])
        self.app.lesson(self.cid, self.name, self.side, self.root, todo[0])

    def next(self):
        self.app.lesson(self.cid, self.name, self.side, self.root, self.nextline)

    def explore(self):
        l = self.group[0] if self.group else self.nextline
        n = l.start if l else 0
        if self.group:                      # common start of the selected variation
            n = min(len(x.uci) for x in self.group)
            while any(x.uci[:n] != l.uci[:n] for x in self.group):
                n -= 1
        self.app.explore(l.uci[:n] if l else [], self.name, self.side == 'b', 'Course')

    def reset(self):
        if QMessageBox.question(self, 'Reset course', f'Delete your progress in “{self.name}”? Your review positions are kept.') == QMessageBox.StandardButton.Yes:
            self.app.store.drop_course(self.cid)
            self.app.go('Openings')


class Principles(Page):
    """The rules of thumb as cards, those already learned with a tick."""
    def __init__(self, app):
        super().__init__(app, 'Principles')
        self.sub = label('', 'muted')
        self.v.addWidget(self.sub)
        self.t = Shelf(wide=300, lines=2)
        self.t.opened.connect(lambda k: app.show_principle(k, 'Principles'))
        self.v.addWidget(scroll(self.t), 1)

    def refresh(self):
        known, elo = self.app.store.get('principles'), self.app.elo()
        self.sub.setText('You make the moves yourself and learn why they are played.' + (f'  ·  {len(known)} of {len(principles.LIST)} done' if known else ''))
        self.t.show_groups([(g, [dict(data=p[0], title=p[3], text=p[4].split('. ')[0].rstrip('.') + '.', note='' if p[0] in known or levels.fits(p[2], elo) else levels.show(p[2]), done=p[0] in known, moves=p[4]) for p in principles.LIST if p[1] == g])
                            for g in principles.GROUPS])


class PuzzlePage(Page):
    """All puzzles by theme."""
    def __init__(self, app):
        super().__init__(app, 'Puzzles')
        self.sub = label('', 'muted')
        self.v.addWidget(card('Mixed puzzles', self.sub, row(button('Solve puzzles', lambda: app.puzzle('', 'Mixed puzzles', 'Puzzles'), 'primary'))))
        self.t = Shelf(wide=210, lines=0)
        self.t.opened.connect(lambda x: app.puzzle(*x, 'Puzzles'))
        self.v.addWidget(scroll(self.t), 1)

    def refresh(self):
        n, ok = self.app.store.puzzle_stats()
        self.sub.setText(f'Your level: {levels.show(self.app.store.get("puzzle_rating"))}' + (f'  ·  {ok} of {n} solved' if n else '') + '. The puzzles get harder as you improve.')
        if not self.t.groups:
            counts = self.app.puzzles.counts()
            self.t.show_groups([(name, [dict(data=(th, t), title=t, note=f'{counts[th]:,}') for th, t in themes if counts.get(th)]) for name, themes in PUZZLES])


class Midgame(Page):
    def __init__(self, app):
        super().__init__(app, 'Middlegame')
        h = QHBoxLayout()
        h.setSpacing(14)
        h.addWidget(card('Guess the move', label('Eight positions from a master game. Find the winner’s moves.', 'muted'), None, row(button('Draw a game', lambda: app.guess('Middlegame'), 'primary'))), 1)
        h.addWidget(card('Middlegame puzzles', label('Tactics from the middle of real games.', 'muted'), None, row(button('Solve puzzles', lambda: app.puzzle('middlegame', 'Middlegame', 'Middlegame')))), 1)
        self.v.addLayout(h)
        self.v.addSpacing(4)
        self.v.addWidget(label('Typical structures', 'h2'))
        self.v.addWidget(label('Play one on against Stockfish. The coach rates every move and helps with hints.', 'muted'))
        self.s = Shelf(picture=92, wide=300)
        self.s.opened.connect(lambda t: app.structure(t, 'Middlegame'))
        self.v.addWidget(scroll(self.s), 1)

    def refresh(self):
        if not self.s.groups:
            def one(x):
                b = chess.Board()
                for t in x[3].split():
                    b.push_san(t)
                return dict(data=x[0], title=x[0], text=x[4], moves=x[4], position=b, flip=x[1] == 'b', level=levels.show(x[2]), near=levels.fits(x[2], self.app.elo()), note=SIDE[x[1]])
            self.s.show_groups([('', [one(x) for x in sorted(STRUCTURES, key=lambda x: x[2])])])


class Endgame(Page):
    def __init__(self, app):
        super().__init__(app, 'Endgame')
        self.sub = label('', 'muted')
        self.v.addWidget(self.sub)
        self.e = Shelf(picture=92, wide=300)
        self.e.opened.connect(lambda t: app.endgame(t, 'Endgame'))
        self.v.addWidget(scroll(self.e), 1)

    def refresh(self):
        done, elo, groups = self.app.store.endgames(), self.app.elo(), {}
        n = sum(bool(done.get(e[1])) for e in ENDGAMES)
        self.sub.setText('Win or hold these positions against Stockfish at full strength.' + (f'  ·  {n} of {len(ENDGAMES)} done' if n else ''))
        for g, title, lvl, fen, goal, why in ENDGAMES:
            b = chess.Board(fen)
            groups.setdefault(g, []).append(dict(data=title, title=title, text=why, moves=why, position=b, flip=not b.turn, level=levels.show(lvl), near=levels.fits(lvl, elo),
                                                 note='Goal: win' if goal == 'win' else 'Goal: draw', done=bool(done.get(title))))
        self.e.show_groups(list(groups.items()))


FULL = 'Full strength'


def strength(elo):
    return FULL if elo >= 3000 else levels.show(elo)


class Play(Page):
    """A game in three choices, with a look at the board it starts from."""
    COLORS = (('White', 'w'), ('Black', 'b'), ('Random', ''))

    def __init__(self, app):
        super().__init__(app, 'Play')
        s = app.store
        self.v.addWidget(label('A game against Stockfish. The coach rates and explains each of your moves.', 'muted'))

        def choice(options, fn):
            g = QButtonGroup(self)
            g.all = [button(t, None, 'chip') for t in options]      # keeps them alive until they are in the window
            for i, b in enumerate(g.all):
                b.setCheckable(True); b.setChecked(i == 0)
                g.addButton(b, i)
            g.idClicked.connect(fn)
            return g, Flow(*g.all, gap=6)
        self.level, lv = choice([*(t[1] for t in levels.TIERS), FULL], lambda i: (s.set('level', [*levels.OWN, 3000][i]), self.show_level()))
        self.color, co = choice([t for t, _ in self.COLORS], lambda _: self.look())
        self.open = QComboBox()
        self.open.addItem('Starting position', '')
        for c in COURSES:
            self.open.addItem(f"{c['title']} ({SIDE[c['side']]}, {levels.show(c['level'])})", c['id'])
        self.open.setMaxVisibleItems(18)
        self.open.setAccessibleName('Opening')
        self.open.currentIndexChanged.connect(lambda _: self.fit_side())
        self.board = Board()
        self.board.loud, self.board.speed, self.board.free = False, 0, False
        self.board.setMinimumSize(280, 280); self.board.setFixedSize(280, 280)
        left = QVBoxLayout()
        left.setSpacing(8)
        for t, x in (('Strength', lv), ('Your color', co), ('Opening', self.open)):
            left.addWidget(label(t, 'h3', False))
            (left.addWidget if isinstance(x, QWidget) else left.addLayout)(x)
            left.addSpacing(10)
        left.addLayout(row(button('Start game', self.start, 'primary')))
        left.addStretch()
        h = QHBoxLayout()
        h.setSpacing(28)
        h.addLayout(left, 1); h.addWidget(self.board, 0, Qt.AlignmentFlag.AlignTop)
        self.v.addWidget(card(None, h))
        self.v.addStretch()
        self.look()

    def refresh(self):
        self.show_level()

    def show_level(self):
        self.level.button(next(i for i, t in enumerate([*(t[1] for t in levels.TIERS), FULL]) if t == strength(self.app.store.get('level')))).setChecked(True)

    def start_board(self):
        b, c = chess.Board(), BY_ID.get(self.open.currentData())
        for t in (c['line'].split() if c else ()):
            b.push_san(t)
        return b, c

    def fit_side(self):
        """An opening is played from the side it is taught for, until the learner chooses otherwise."""
        c = BY_ID.get(self.open.currentData())
        if c:
            self.color.button(0 if c['side'] == 'w' else 1).setChecked(True)
        self.look()

    def look(self):
        b, _ = self.start_board()
        self.board.flip = self.color.checkedId() == 1
        self.board.show_board(b, b.peek() if b.move_stack else None)
        self.board.update()

    def start(self):
        b, c = self.start_board()
        side = self.COLORS[self.color.checkedId()][1] or random.choice('wb')
        self.app.play(b, side, c['title'] if c else 'Game against Stockfish', names.moves_in(c['idea']) if c else '', back='Play', elo=self.app.store.get('level'))


class Fetch(QThread):
    ok, bad = pyqtSignal(str), pyqtSignal(str)

    def __init__(self, fn, user, parent):
        super().__init__(parent)
        self.fn, self.user = fn, user

    def run(self):
        try:
            self.ok.emit(self.fn(self.user))
        except Exception as e:
            code = getattr(e, 'code', None)
            self.bad.emit('There is no player with this name.' if code == 404 else 'Too many requests. Wait a minute and try again.' if code == 429
                          else f'No connection ({e}).')


PERIODS = ('Before 1900', (0, 1899)), ('1900 to 1949', (1900, 1949)), ('1950 to 1999', (1950, 1999)), ('2000 to 2020', (2000, 2020))


class Games(Page):
    def __init__(self, app):
        super().__init__(app, 'Game library')
        self.prefix = ''
        self.stack = QStackedWidget()
        self.tabs, h = tabs(self, self.stack, ('Master games', 'My games'))
        self.v.addLayout(h)
        self.v.addWidget(self.stack, 1)
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(0, 0, 0, 0)
        self.q = QLineEdit()
        self.q.setPlaceholderText('Player, event or year, for example “Morphy Paris 1858”')
        self.q.setClearButtonEnabled(True)
        self.q.returnPressed.connect(self.search)
        self.flt = button('', self.unfilter, 'link')
        self.when = QComboBox()
        self.when.setAccessibleName('Which games')
        for t, x in (('All games', None), ('Historical games', True), *PERIODS, ('Games of today', False)):
            self.when.addItem(t, x)
        self.when.activated.connect(lambda _: self.search())
        v.addLayout(row(self.q, self.when, button('Search', self.search), stretch=False))
        v.addWidget(self.flt)
        self.t = tree(['White', 'Black', 'Result', 'Year', 'Event'], (0, 210, 80, 60, 230), on=self.open)
        self.t.setRootIsDecorated(False)
        v.addWidget(self.t, 1)
        self.stack.addWidget(w)

        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(0, 8, 0, 0); v.setSpacing(12)
        v.addWidget(label('Fetch your last 100 games and see where you leave the book yourself. Only the user name is sent.', 'muted'))
        self.site = QComboBox(); self.site.addItems(['Lichess', 'chess.com'])
        self.user = QLineEdit(); self.user.setPlaceholderText('User name'); self.user.setMaximumWidth(260)
        self.site.currentIndexChanged.connect(self.fill_user)
        self.user.returnPressed.connect(self.fetch)
        self.get = button('Fetch games', self.fetch, 'primary')
        v.addLayout(row(self.site, self.user, self.get, button('PGN file', self.from_file)))
        self.msg = label('', 'muted')
        v.addWidget(self.msg)
        self.m = tree(['Opponent', 'Color', 'Result', 'Opening', 'Left the book'], (190, 80, 80, 0, 170), 3, on=self.open_mine)
        self.m.setRootIsDecorated(False)
        v.addWidget(self.m, 1)
        self.stack.addWidget(w)
        self.fill_user()

    def fill_user(self, _=0):
        self.user.setText(self.app.store.get(('lichess', 'chesscom')[self.site.currentIndex()]))

    def refresh(self):
        self.search()
        self.fill_mine()

    def filter(self, prefix, title):
        self.prefix = prefix
        self.flt.setText(f'Only {title}. Show all')
        self.q.clear(); self.when.setCurrentIndex(0)
        self.tabs.button(0).setChecked(True); self.stack.setCurrentIndex(0)

    def unfilter(self):
        self.prefix = ''
        self.search()

    def search(self):
        self.flt.setVisible(bool(self.prefix))
        self.t.clear()
        self.t.scrollToTop()
        for gid, w, b, we, be, res, year, ev in self.app.book.find_games(self.q.text(), self.prefix, old=self.when.currentData()):
            it = QTreeWidgetItem([w, b, ('1–0', '½–½', '0–1')[res], year, ev])
            it.setData(0, ROLE, (gid, f'{w} – {b}, {year}'))
            self.t.addTopLevelItem(it)

    def open(self, it, _=0):
        gid, title = it.data(0, ROLE)
        self.app.explore(self.app.book.game_moves(gid).split(), title, False, 'Games', at=0)

    def fetch(self):
        u = self.user.text().strip()
        if not u:
            return
        i = self.site.currentIndex()
        self.app.store.set(('lichess', 'chesscom')[i], u)
        self.get.setEnabled(False)
        self.msg.setText('Fetching games …')
        self.th = Fetch((imports.fetch_lichess, imports.fetch_chesscom)[i], u, self)
        self.th.ok.connect(lambda t: self.add(t, u, ('lichess', 'chesscom')[i]))
        self.th.bad.connect(lambda e: (self.msg.setText(e), self.get.setEnabled(True)))
        self.th.start()

    def from_file(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Open games', os.path.expanduser('~'), 'PGN (*.pgn);;All files (*)')
        if path:
            with open(path, encoding='utf-8', errors='replace') as f:
                self.add(f.read(), self.user.text().strip(), 'pgn')

    def add(self, text, user, src):
        self.get.setEnabled(True)
        rows = imports.parse_games(text, user, src)
        db = self.app.store.db
        for r in rows:
            db.execute('replace into mygame values(?,?,?,?,?,?,?,?,?)', (*r[:7], imports.deviation(self.app.book, r[6].split(), r[5]), r[7]))
        db.commit()
        self.msg.setText(f'{len(rows)} games added.' if rows else 'No suitable games found.')
        self.fill_mine()

    def fill_mine(self):
        self.m.clear()
        for gid, w, b, res, date, side, moves, dev in self.app.store.db.execute('select id, white, black, result, date, side, moves, dev from mygame order by date desc limit 500').fetchall():
            board = chess.Board()
            for u in moves.split()[:24]:
                board.push_uci(u)
            nm = self.app.book.name_for(board)
            it = QTreeWidgetItem([b if side == 'w' else w, SIDE[side], res.replace('1/2', '½').replace('-', '–'), names.pretty(nm[1]) if nm else '',
                                  f'you, move {dev // 2 + 1}' if dev is not None else 'opponent first'])
            it.setToolTip(3, names.pretty(nm[1]) if nm else '')
            it.setData(0, ROLE, (moves, f'{w} – {b}', side, dev))
            self.m.addTopLevelItem(it)

    def open_mine(self, it, _=0):
        moves, title, side, dev = it.data(0, ROLE)
        self.app.explore(moves.split(), title, side == 'b', 'Games', at=dev if dev is not None else 0)


# ---------------------------------------------------------------- settings

class Settings(Page):
    def __init__(self, app):
        super().__init__(app, 'Settings')
        s = app.store
        self.stack = QStackedWidget()
        self.tabs, h = tabs(self, self.stack, ('Look', 'Board', 'Sound', 'Coach and training', 'Engine and data'))
        self.v.addLayout(h)
        self.v.addWidget(self.stack, 1)

        def combo(k, opts):
            c = QComboBox()
            for t, v in opts:
                c.addItem(t, v)
            c.setCurrentIndex(max(0, c.findData(s.get(k))))
            c.currentIndexChanged.connect(lambda _: (s.set(k, c.currentData()), app.apply()))
            return c

        def check(k, t):
            c = QCheckBox(t)
            c.setChecked(bool(s.get(k)))
            c.toggled.connect(lambda v: (s.set(k, v), app.apply()))
            return c

        def page(rows, *more):
            w = QWidget()
            v = QVBoxLayout(w)
            v.setContentsMargins(0, 12, 0, 0); v.setSpacing(18)
            g = QGridLayout()
            g.setHorizontalSpacing(32); g.setVerticalSpacing(16)
            for i, (t, x) in enumerate(rows):
                g.addWidget(label(t, wrap=False) if isinstance(t, str) else t, i, 0, Qt.AlignmentFlag.AlignTop if t == '' or isinstance(x, Picker) else Qt.AlignmentFlag.AlignVCenter)
                if isinstance(x, (QComboBox, QSpinBox)):
                    x.setMinimumWidth(340)
                if isinstance(x, (QComboBox, QSpinBox, QSlider)):
                    x = row(x)
                (g.addWidget if isinstance(x, QWidget) else g.addLayout)(x, i, 1)
            g.setColumnStretch(1, 1)
            v.addLayout(g)
            for m in more:
                (v.addWidget if isinstance(m, QWidget) else v.addLayout)(m)
            v.addStretch()
            self.stack.addWidget(scroll(w))

        # --- look
        def swatch(p, k, r):
            dark = style.dark(s.get('theme'))
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(style.ACCENTS[k][3 if dark else 1]))
            p.drawRoundedRect(r.adjusted(4, 4, -4, -4), 3, 3)

        def pair(p, k, r):
            p.fillRect(QRectF(0, 0, r.width() / 2, r.height()), QColor(style.T['sq_l']))
            p.fillRect(QRectF(r.width() / 2, 0, r.width() / 2, r.height()), QColor(style.T['sq_d']))
            w = r.width() / 2
            piece_renderer('N', k).render(p, QRectF(0, 0, w, w)); piece_renderer('q', k).render(p, QRectF(w, 0, w, w))

        def squares(p, k, r):
            w, b = r.width() / 4, style.BOARDS[k]
            for x in range(4):
                for y in range(2):
                    p.fillRect(QRectF(x * w, y * w, w, w), QColor(b[1 + (x + y) % 2]))
            p.setOpacity(.6); p.fillRect(QRectF(w, 0, w, w), QColor(b[3]))

        def pick(k, opts, *a):
            x = Picker(opts, s.get(k), *a)
            x.picked.connect(lambda v: (s.set(k, v), app.apply()))
            return x

        def window(p, k, r):
            """A theme as a small window."""
            c = style.colours(k)
            path = QPainterPath()
            path.addRoundedRect(r.adjusted(1, 1, -1, -1), 5, 5)
            p.setClipPath(path)
            style.wallpaper(p, k, r, c)
            p.setPen(QPen(QColor(c['line']), 1)); p.setBrush(QColor(c['surface']))
            n = min(4, int(c['r']) / 2)
            p.drawRoundedRect(QRectF(5, 6, 20, r.height() - 12), n, n)
            p.drawRoundedRect(QRectF(30, 6, r.width() - 36, r.height() - 12), n, n)
            p.setPen(Qt.PenStyle.NoPen)
            b = style.BOARDS[style.MATCH[k][1] if k in style.MATCH else 'slate']
            for i in range(16):
                p.setBrush(QColor(b[1 + (i % 4 + i // 4) % 2])); p.drawRect(QRectF(35 + i % 4 * 7, 11 + i // 4 * 7, 7, 7))
            p.setBrush(QColor(c['ink']))
            for y in (12, 18):
                p.drawRect(QRectF(68, y, 15, 2))
            p.setBrush(QColor(c['accent'])); p.drawRoundedRect(QRectF(68, 28, 15, 8), n / 2, n / 2)

        def theme(v):
            old = app.root.grab() if app.isVisible() and s.get('motion') else None
            style.match(s, v)
            app.apply()
            if old:
                Veil(app.root, old, 260, 0)
        self.theme = Picker([(t, k) for t, k in style.THEMES], s.get('theme'), QSize(92, 50), QSize(112, 82), 170, window)
        self.theme.picked.connect(theme)
        self.accent = pick('accent', [(v[0], k) for k, v in style.ACCENTS.items()], QSize(44, 30), QSize(84, 66), 72, swatch)
        self.pieces = pick('pieces', SETS, QSize(88, 44), QSize(104, 78), 162, pair)
        self.colors = pick('board', [(v[0], k) for k, v in style.BOARDS.items()], QSize(80, 40), QSize(96, 74), 80, squares)
        self.demo = Board()
        self.demo.loud = False
        self.demo.setFixedSize(264, 264)
        self.demo.setMinimumSize(264, 264)
        b = chess.Board('r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4')
        self.demo.show_board(b)
        self.demo.free = True
        self.demo.moved.connect(self.try_move)
        self.clear = c = QSlider(Qt.Orientation.Horizontal)
        c.setRange(0, 100); c.setFixedWidth(220); c.setValue(s.get('clear')); c.setAccessibleName('Glass transparency')
        clear_it = lambda: c.value() != s.get('clear') and (s.set('clear', c.value()), app.apply())
        c.sliderReleased.connect(clear_it)
        c.valueChanged.connect(lambda _: c.isSliderDown() or clear_it())
        c.setToolTip('For the glass themes. Without a compositor they show the picture of your desktop, if it was set by a program like feh.')
        self.glass = label('Glass transparency', wrap=False)
        power = combo('power', (('Automatic', 'auto'), ('Everything on', 'full'), ('Spare the computer', 'low')))
        power.setToolTip('Sparing means: no blur, no page transitions, a coach that keeps still, and Stockfish on one core with little memory')
        self.sparing = label('', 'muted')
        page((('Theme', self.theme), (self.glass, c), ('Accent', self.accent),
              ('Text size', combo('scale', (('Small', .9), ('Normal', 1.0), ('Large', 1.15), ('Very large', 1.3)))),
              ('Animations', check('motion', 'Animate pages, bars and the coach')), ('Performance', power), ('', self.sparing)))

        # --- board and sound
        vol = QSlider(Qt.Orientation.Horizontal)
        vol.setRange(0, 100); vol.setFixedWidth(220); vol.setValue(s.get('volume')); vol.setAccessibleName('Volume')
        vol.valueChanged.connect(lambda v: (s.set('volume', v), sound.setup(s.get('sound'), v)))
        vol.sliderReleased.connect(lambda: sound.play('move'))
        snd = combo('sound', sound.SETS)
        snd.currentIndexChanged.connect(lambda _: sound.play('capture'))
        listen = [button(t, lambda ev=ev: sound.play(ev)) for t, ev in (('Move', 'move'), ('Capture', 'capture'), ('Castling', 'castle'), ('Check', 'check'), ('Checkmate', 'mate'), ('Right', 'correct'),
                  ('Wrong', 'wrong'), ('In a row', 'streak'), ('Hint', 'hint'), ('Win', 'finish'), ('Goal', 'goal'), ('Coach', 'snort'))]
        heard = QWidget()
        heard.setLayout(Flow(*listen, gap=6))
        speed = combo('speed', SPEEDS)
        big = QSlider(Qt.Orientation.Horizontal)
        big.setRange(40, 100); big.setFixedWidth(220); big.setValue(s.get('boardsize')); big.setAccessibleName('Board size')
        big.setToolTip('On a board you can also drag the strip beside it, or press Ctrl and + or −')
        big.valueChanged.connect(lambda v: s.set('boardsize', v))
        self.big = big
        page((('Pieces', self.pieces), ('Board', self.colors), ('Board size', big), ('Piece animation', speed),
              ('Show', row(check('coords', 'Coordinates'), check('dots', 'Legal moves'), check('evalbar', 'Evaluation bar'), spacing=18)),
              ('Notation', combo('notation', (('English (N, B, R, Q, K)', 'en'), ('Figurines (♘ ♗ ♖ ♕ ♔)', 'fig'), ('German (S, L, T, D, K)', 'de'))))), label('Try it', 'h2'), row(self.demo), row(button('Show a brilliant move', self.show_brilliant)))
        page((('Sounds', snd), ('Volume', vol), ('Coach', check('coachsound', 'The coach snorts at repeated mistakes')), ('Listen', heard)))

        # --- coach and training
        goal = QSpinBox()
        goal.setRange(10, 500); goal.setSingleStep(10); goal.setValue(s.get('goal'))
        goal.valueChanged.connect(lambda v: s.set('goal', v))
        self.own = QComboBox()
        self.own.addItems([t[1] for t in levels.TIERS])
        self.own.setAccessibleName('Your level')
        about = label('', 'muted')
        say = lambda i: about.setText(levels.ABOUT[i] + ' Your level decides which openings and lines are offered first.')
        self.own.currentIndexChanged.connect(say)
        self.own.activated.connect(lambda i: s.set('elo', levels.OWN[i]))
        self.own.setCurrentIndex(levels.tier(app.elo())); say(levels.tier(app.elo()))
        page((('Your level', self.own), ('', about),
              ('Coach explains', combo('coach', (('In full, with the rules behind the moves', 'full'), ('Briefly', 'brief'), ('Only the rating of the move', 'off')))),
              ('Daily goal in points', goal)))

        # --- engine and data
        self.path = QLineEdit(s.get('engine'))
        self.path.setPlaceholderText('search automatically')
        self.path.setMinimumWidth(320)
        self.path.editingFinished.connect(self.set_engine)
        self.state = label('', 'muted')
        self.fetch = button('Download Stockfish', self.app.fetch_engine)
        self.fetch.setToolTip('The official build from the Stockfish project, about 70 MB. It goes into your own folder.')
        self.about = label('', 'muted')
        page((('Stockfish', row(self.path, button('Choose', self.choose))), ('', self.state), ('', row(self.fetch)),
              ('Thinking time for ratings', combo('think', (('Fast (0.2 s)', .2), ('Normal (0.4 s)', .4), ('Thorough (1 s)', 1.0), ('Very thorough (3 s)', 3.0))))),
             *self.updates(check), rule(), label('About the data', 'h2'), self.about)

    def updates(self, check):
        if not update.channel():
            return ()
        self.news = label(f'This is version {__version__}.', 'muted')

        def look():
            self.news.setText('Looking for a new version …')
            self.app.look_for_update(True)

        def done(version, error):
            self.news.setText(f'Version {update.shown(version)} is ready and runs from the next start on.' if version else f'The check did not work: {error}' if error
                              else f'Version {__version__} is the newest.')
        self.app.updated.connect(done)
        return rule(), label('Updates', 'h2'), check('autoupdate', 'Fetch new versions automatically'), row(button('Check now', look), self.news)

    def show_brilliant(self):
        """Légal's mate: White gives the queen."""
        b = chess.Board('rn1qkbnr/ppp2p1p/3p2p1/4p3/2B1P1b1/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 0 5')
        self.demo.loud = False
        self.demo.show_board(b, animate=False)
        m = chess.Move.from_uci('f3e5')

        def go():
            if self.demo.board.fen() != b.fen():
                return
            t = b.copy()
            t.push(m)
            self.demo.loud = True
            self.demo.show_board(t, m)
            self.demo.set_badge(m.to_square, 'brilliant')
        later(self, 350, go)

    def try_move(self, m):
        b = self.demo.board.copy()
        b.push(m)
        self.demo.loud = True
        self.demo.show_board(b, m)
        self.demo.set_badge(m.to_square, 'best')

    def restyle(self):
        g = self.app.store.get
        for p, k in ((self.theme, 'theme'), (self.accent, 'accent'), (self.pieces, 'pieces'), (self.colors, 'board')):
            p.choose(g(k))
            p.paint_icons()
        for w in (self.clear, self.glass):
            w.setVisible(g('theme').startswith('glass'))
        self.sparing.setText('This computer is spared now: no blur, fewer animations, Stockfish on one core.' if MOTION['light'] else 'Everything is on. Choose “Spare the computer” if the app is slow.')
        self.demo.speed, self.demo.coords, self.demo.dots = g('speed'), g('coords'), g('dots')
        self.demo.update()

    def show_engine(self):
        a, w = self.app, self.app.loading
        self.state.setText(f'Downloading … {w:.0%}' if w is not None else f'Active: {a.engine.path}' if a.engine.ok else
                           f'The download did not work: {a.engine_error}' if a.engine_error else 'Not found. Without it moves cannot be rated.')
        self.fetch.setVisible(w is None and not a.engine.ok and engine.downloadable())

    def refresh(self):
        self.big.setValue(self.app.store.get('boardsize'))
        self.restyle()
        self.own.setCurrentIndex(levels.tier(self.app.elo()))
        bk = self.app.book
        self.show_engine()
        n = lambda sql: f'{bk.db.execute(sql).fetchone()[0]:,}'
        m = lambda k: f'{int(bk.meta(k)):,}'
        self.about.setText(
            f"Opening book: {n('select count(*) from name')} named variations and {n('select count(*) from pos')} positions. "
            f"Statistics from {m('games_scanned')} master games ({n('select count(*) from game where old=0')} to replay, and {n('select count(*) from game where old=1')} historical games from 1475 to 2020) and {m('lichess_games')} Lichess games of experienced players.\n"
            f"Levels: set by hand for each opening, refined for the variations with {m('elo_games')} Lichess games of players of every strength. They are a guide, not a rule.\n"
            f"{self.app.puzzles.total():,} puzzles.\n\n"
            'Sources: lichess-org/chess-openings (CC0), eco.json (MIT), old chess books from Project Gutenberg (public domain), Lichess broadcasts (CC BY-SA 4.0), database.lichess.org (CC0), Wikibooks (CC BY-SA 4.0). '
            f'Licence of this app: GPL-3.0-or-later. All licence texts: {os.path.join(os.path.dirname(os.path.abspath(__file__)), "licenses")}\n\n'
            f'Your progress: {self.app.store.path}')

    def choose(self):
        p, _ = QFileDialog.getOpenFileName(self, 'Choose Stockfish', '' if paths.WINDOWS else '/usr')
        if p:
            self.path.setText(p)
            self.set_engine()

    def set_engine(self):
        if self.path.text() != self.app.store.get('engine'):
            self.app.store.set('engine', self.path.text().strip())
            self.app.start_engine()
            self.refresh()


class Welcome(QWidget):
    """First start: level and look."""
    def __init__(self, app):
        super().__init__()
        self.app = app
        out = QVBoxLayout(self)
        out.addStretch(2)
        box = QWidget()
        box.setFixedWidth(520)
        v = QVBoxLayout(box)
        v.setSpacing(14)
        a = Avatar()
        v.addLayout(row(label('Welcome to Ouverture', 'h1', False), a, spacing=14))
        v.addWidget(label('How strong do you play? Your level decides which openings and lines come first. You can change it at any time.'))
        self.own = QButtonGroup(self)
        chips = [button(t[1], None, 'chip') for t in levels.TIERS]
        for i, b in enumerate(chips):
            b.setCheckable(True)
            self.own.addButton(b, i)
        chips[0].setChecked(True)
        about = label(levels.ABOUT[0], 'muted')
        self.own.idToggled.connect(lambda i, on: on and about.setText(levels.ABOUT[i]))
        v.addLayout(row(*chips))
        v.addWidget(about)
        self.theme = QComboBox()
        for t, k in style.THEMES:
            self.theme.addItem(t, k)
        self.theme.currentIndexChanged.connect(lambda _: (style.match(app.store, self.theme.currentData()), app.apply()))
        v.addSpacing(8)
        v.addWidget(label('Theme'))
        v.addWidget(self.theme)
        v.addSpacing(12)
        v.addLayout(row(button('Start', self.done, 'primary')))
        out.addLayout(row(1, box, 1, stretch=False))
        out.addStretch(3)

    def done(self):
        r, s = levels.OWN[self.own.checkedId()], self.app.store
        s.set('elo', r)
        s.set('level', r)
        s.set('puzzle_rating', r)
        self.app.go('Dashboard')
