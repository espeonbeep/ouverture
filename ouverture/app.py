"""Main window and navigation."""
import os
import sys
import threading

import chess
from PyQt6.QtCore import QDateTime, QLocale, QPoint, QRectF, QSize, QStandardPaths, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QIcon, QImage, QKeySequence, QPainter, QPixmap, QShortcut
from PyQt6.QtWidgets import QApplication, QButtonGroup, QFrame, QHBoxLayout, QMainWindow, QMessageBox, QStackedWidget, QVBoxLayout, QWidget

from . import __version__, board, engine, glass, launcher, levels, names, pages, paths, screens, sound, style, update, widgets
from .book import Book, key, pack, unpack
from .engine import Engine, find_engine
from .positions import ENDGAMES, STRUCTURES
from .puzzles import END_THEMES, THEMES, Puzzles
from .store import Store
from .widgets import Veil, button, label

NAV = [('Dashboard', pages.Dashboard), ('Openings', pages.Openings), ('Principles', pages.Principles), ('Puzzles', pages.PuzzlePage), ('Middlegame', pages.Midgame), ('Endgame', pages.Endgame),
       ('Play', pages.Play), ('Games', pages.Games), ('Settings', pages.Settings)]
HEADS = {'Openings': 'Learn', 'Puzzles': 'Practise', 'Play': 'Games'}       # headings in the navigation, above these pages
SHOWN = {'Games': 'Game library'}
HOME = {'Course': 'Openings', 'Lesson': 'Openings', 'Tour': 'Openings', 'Puzzle': 'Puzzles', 'Game': 'Play', 'Explorer': 'Openings', 'Guess': 'Middlegame', 'Principle': 'Principles'}      # page a screen belongs to


class Root(QWidget):
    """The ground of the window. Behind glass lies the desktop: through the compositor, or without one its picture."""
    clear = False
    behind = None               # picture of the desktop
    pm = made = None

    def paintEvent(self, _):
        p, r = QPainter(self), self.devicePixelRatioF()
        at = self.mapToGlobal(QPoint(0, 0)) if self.behind else None
        want = (style.THEME, style.T['bg'], self.size(), r, self.clear, at, style.CLEAR)
        if want != self.made:
            self.pm, self.made = QPixmap(self.size() * r), want
            self.pm.fill(Qt.GlobalColor.transparent)
            self.pm.setDevicePixelRatio(r)
            q = QPainter(self.pm)
            q.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            glass = style.THEME.startswith('glass')
            if self.behind:
                q.drawImage(QRectF(self.rect()), self.behind, QRectF(at.x() * r, at.y() * r, self.width() * r, self.height() * r))
            style.wallpaper(q, style.THEME, QRectF(self.rect()), alpha=style.tint() if self.clear or self.behind else 1.0)
            if glass and not self.clear and not self.behind:
                self.pieces(q)
            q.end()
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        p.drawPixmap(0, 0, self.pm)

    def pieces(self, q):
        """Something to see through the glass where the desktop cannot be had."""
        w, h = self.width(), self.height()
        im = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
        im.fill(Qt.GlobalColor.transparent)
        g = QPainter(im)
        for sym, x, y, size, turn in (('N', .02, .3, .75, -8), ('q', .42, -.12, .62, 10), ('K', .72, .42, .7, -12), ('r', .3, .68, .42, 14)):
            g.save()
            g.translate(x * w + size * h / 2, y * h + size * h / 2); g.rotate(turn)
            board.piece_renderer(sym, 'cburnett').render(g, QRectF(-size * h / 2, -size * h / 2, size * h, size * h))
            g.restore()
        g.end()
        q.setOpacity(.1 + .2 * style.CLEAR)
        q.drawImage(0, 0, glass.soften(im, 6))
        q.setOpacity(1)


class Screens(dict):
    """Pages by name. Each is built when it is opened for the first time, so the start is quick; `name in` knows them all."""
    def __init__(self, app, kinds):
        super().__init__()
        self.app, self.kinds = app, dict(kinds)

    def __contains__(self, name):
        return name in self.kinds

    def __missing__(self, name):
        w = self[name] = self.kinds[name](self.app)
        self.app.stack.addWidget(w)
        return w

    def ready(self, name):
        """The page if it has been built."""
        return dict.get(self, name)


class Main(QMainWindow):
    updated = pyqtSignal(object, str)       # a check for updates has ended: new version or None, error
    engine_part = pyqtSignal(float)         # Stockfish is being fetched: share that is there
    engine_there = pyqtSignal(str)          # it has ended: error text or nothing
    loading, engine_error = None, ''

    def __init__(self, store=None, book_path=None, puzzle_path=None):
        super().__init__()
        self.setWindowTitle('Ouverture')
        self.resize(1260, 820)
        self.setMinimumSize(1000, 660)
        if not paths.WINDOWS:               # only a new window can become translucent, so it is from the start; the other themes paint it opaque
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.store = store or Store()
        self.store.on_goal = lambda: sound.play('goal', 1100)
        self.book = Book(self.store, book_path)
        self.mark_of_book = f"{__version__}/{self.book.meta('games_scanned')}"
        self.store.forget(but=self.mark_of_book)
        self.puzzles = Puzzles(puzzle_path)
        self.courses = {}
        self.configure()
        self.engine_part.connect(self.engine_progress); self.engine_there.connect(self.engine_done)
        self.engine = None
        self.start_engine()

        self.root = root = Root()
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)
        self.panel = QWidget(objectName='panel')        # bar of the Linux theme: pages as workspaces, load and clock
        self.panel.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        bar = QHBoxLayout(self.panel)
        bar.setContentsMargins(0, 0, 12, 0); bar.setSpacing(0)
        self.spaces = [button(str(i + 1), lambda n=n: self.go(n), tip=n) for i, (n, _) in enumerate(NAV)]
        for b in self.spaces:
            b.setCheckable(True); b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            bar.addWidget(b)
        bar.addStretch()
        self.status = label('', wrap=False)
        bar.addWidget(self.status)
        outer.addWidget(self.panel)
        self.frame = h = QHBoxLayout()
        outer.addLayout(h, 1)
        self.side = nav = QWidget(objectName='nav')
        nav.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        v = QVBoxLayout(nav)
        v.setContentsMargins(0, 14, 0, 16); v.setSpacing(0)
        self.stack = QStackedWidget()
        self.nav, self.pages = QButtonGroup(self), Screens(self, NAV)
        for i, (name, cls) in enumerate(NAV):
            if name in HEADS:
                v.addWidget(label(HEADS[name], 'group', False))
            elif name == 'Settings':
                v.addStretch()
            b = button(SHOWN.get(name, name) if i else 'Ouverture', lambda n=name: self.go(n))
            b.setCheckable(True)
            self.nav.addButton(b, i)
            v.addWidget(b)
            if not i:                   # the name of the app is the way home
                b.setObjectName('home'); b.setIconSize(QSize(30, 30)); b.setToolTip('Dashboard'); b.setAccessibleName('Ouverture, dashboard')
                v.addSpacing(2)
            QShortcut(QKeySequence(f'Ctrl+{i + 1}'), self, activated=lambda n=name: self.go(n))
        self.marker = widgets.Marker(self.nav)
        self.fresh = button('', self.restart)
        self.fresh.setToolTip('The new version is ready. Your progress stays as it is.')
        self.fresh.hide()
        v.addWidget(self.fresh)
        window = QFrame(objectName='window')
        w = QVBoxLayout(window)
        w.setSpacing(0)
        self.inside = w
        self.titlebar = label('', wrap=False)
        self.titlebar.setObjectName('titlebar')
        w.addWidget(self.titlebar); w.addWidget(self.stack, 1)
        h.addWidget(nav); h.addWidget(window, 1)
        self.ticker = QTimer(self, interval=5000, timeout=self.tick)
        self.setCentralWidget(root)
        self.extra = Screens(self, (('Course', pages.Course), ('Lesson', screens.LessonScreen), ('Tour', screens.TourScreen), ('Puzzle', screens.PuzzleScreen), ('Game', screens.PlayScreen),
                                    ('Explorer', screens.ExplorerScreen), ('Guess', screens.GuessScreen), ('Principle', screens.PrincipleScreen), ('Welcome', pages.Welcome)))
        self.last_course = None
        if self.store.get('elo') is None:
            self.side.setEnabled(False)
            self.stack.setCurrentWidget(self.extra['Welcome'])
            self.where('Welcome')
        else:
            self.go('Dashboard')

    # --- updates
    def watch_updates(self):
        self.updated.connect(self.update_done)
        self.clock = QTimer(self, interval=update.EVERY * 1000, timeout=self.look_for_update)
        self.clock.start()
        QTimer.singleShot(5000, update.started)
        QTimer.singleShot(3000, self.look_for_update)

    def look_for_update(self, by_hand=False):
        if not self.fresh.isHidden():
            self.updated.emit(self.ready, '')
        elif update.channel() and (by_hand or self.store.get('autoupdate')):
            update.in_background(self.updated.emit)

    def update_done(self, version, error):
        if version:
            self.ready = version
            self.fresh.setText(f'Restart for {update.shown(version)}')
            self.fresh.show()

    def restart(self):
        self.close()
        env = {k: v for k, v in os.environ.items() if k != 'OUVERTURE_VERSION'}
        update.started()
        paths.start(['-P', '-m', 'ouverture'], env)
        QApplication.quit()

    # --- engine and settings
    def start_engine(self):
        if self.engine:
            self.engine.stop()
        self.engine = Engine(find_engine(self.store.get('engine')), self, widgets.MOTION['light'])
        self.engine.failed.connect(lambda e: print('Stockfish:', e, file=sys.stderr))
        if self.engine.path:
            self.engine.start()

    def fetch_engine(self):
        """Get Stockfish in the background; the page Settings shows how far it is."""
        if self.loading is not None:
            return
        self.loading = 0.0

        def run():
            try:
                engine.download(self.engine_part.emit)
                self.engine_there.emit('')
            except Exception as e:          # offline, full disk, wrong file
                self.engine_there.emit(str(e) or type(e).__name__)
        threading.Thread(target=run, daemon=True).start()

    def engine_progress(self, share):
        self.loading = share
        if self.pages.ready('Settings'):
            self.pages['Settings'].show_engine()

    def engine_done(self, error):
        self.loading, self.engine_error = None, error
        if not error:
            self.start_engine()
        if self.pages.ready('Settings'):
            self.pages['Settings'].show_engine()

    def elo(self):
        return self.store.get('elo') or 1000

    def configure(self):
        g = self.store.get
        names.NOTATION = g('notation')
        style.choose(g('theme'), g('accent'), g('board'), g('scale'), g('clear'))
        board.use_set(g('pieces'))
        sound.setup(g('sound'), g('volume'))
        sound.coach = bool(g('coachsound'))
        widgets.MOTION['on'] = board.MOTION = bool(g('motion'))
        widgets.MOTION['light'] = g('power') == 'low' or g('power') == 'auto' and paths.weak()

    def apply(self):
        light = widgets.MOTION['light']
        self.configure()
        if light != widgets.MOTION['light']:        # Stockfish gets less to do, or more
            self.start_engine()
        QApplication.instance().setPalette(style.palette())
        QApplication.instance().setStyleSheet(style.sheet())
        self.arrange()
        for name, fn in (('Openings', lambda p: setattr(p, 'filled', False)), ('Settings', lambda p: p.restyle())):
            if self.pages.ready(name):
                fn(self.pages[name])

    def arrange(self):
        """Glass and the Linux desktop show panes on a wallpaper, the other themes fill the window."""
        t = style.THEME
        gap, linux = {'glass': 14, 'glassdark': 14, 'linux': 8}.get(t, 0), t == 'linux'
        self.frame.setContentsMargins(gap, gap, gap, gap); self.frame.setSpacing(gap)
        self.inside.setContentsMargins(*[2 if linux else 0] * 4)
        self.side.setFixedWidth(round(178 * max(1, style.SCALE * .92)) + (12 if gap else 0))
        self.panel.setVisible(linux); self.titlebar.setVisible(linux)
        self.ticker.start() if linux else self.ticker.stop()
        self.tick()
        see = t.startswith('glass') and style.CLEAR > 0
        clear = see and glass.composited()
        self.root.behind = glass.desktop() if see and not clear else None
        self.root.made = None
        self.marker.show_on(not t.startswith('glass'))
        self.nav.button(0).setIcon(QIcon(widgets.logo(30, self.devicePixelRatioF())))
        for i, (name, _) in enumerate(NAV[1:], 1):
            self.nav.button(i).setIcon(widgets.nav_icon(name, self.devicePixelRatioF())); self.nav.button(i).setIconSize(QSize(22, 22))
        self.root.clear = clear
        if self.isVisible():
            glass.blur_behind(int(self.winId()), clear and not widgets.MOTION['light'])
        self.root.update()

    def showEvent(self, e):
        super().showEvent(e)
        glass.blur_behind(int(self.winId()), self.root.clear and not widgets.MOTION['light'])

    def moveEvent(self, e):
        super().moveEvent(e)
        if self.root.behind:
            self.root.update()

    def tick(self):
        load = f'load {os.getloadavg()[0]:.2f}   ' if hasattr(os, 'getloadavg') else ''
        self.status.setText(f'{load}{QLocale("en").toString(QDateTime.currentDateTime(), "ddd d MMM   HH:mm")}')

    def where(self, name):
        self.titlebar.setText(f'learner@ouverture: ~/{name.lower()}')

    # --- navigation
    def switch(self, w):
        """Change the page; the old one fades out on top of the new one."""
        old = self.stack.currentWidget()
        self.engine.cancel(old)
        name = next(n for d in (self.pages, self.extra) for n, p in d.items() if p is w)
        self.where(name)
        self.mark(name, getattr(w, 'back_to', None))
        t = getattr(old, 'timer', None)
        if t:
            t.stop()
        if old is w:
            return
        veil = self.stack.grab() if widgets.MOTION['on'] and not widgets.MOTION['light'] and self.isVisible() else None
        self.stack.setCurrentWidget(w)
        if veil:
            Veil(self.stack, veil)
            if w is self.pages['Dashboard']:
                widgets.rise(w, w.grid)

    def mark(self, name, back=None):
        """Show in the navigation where the learner is. A game that belongs to another page, like an endgame, counts as that page."""
        page = name if name in self.pages else back if name == 'Game' and back in self.pages and back != 'Dashboard' else HOME.get(name)
        if page:
            self.nav.button([n for n, _ in NAV].index(page)).setChecked(True)
            for b, (n, _) in zip(self.spaces, NAV):
                b.setChecked(n == page)

    def go(self, name):
        self.side.setEnabled(True)
        self.pages[name].refresh()
        self.switch(self.pages[name])
        self.nav.button([n for n, _ in NAV].index(name)).setFocus()

    def back(self, name):
        if name and name[0] == '@':         # back to a running lesson or game
            w = self.show_extra(name[1:])
            widgets.Mood.enter(w.place)
            w.resume()
        elif name == 'Course' and self.last_course:
            self.open_course(*self.last_course)
        else:
            self.go(name if name in self.pages else 'Dashboard')

    def show_extra(self, name):
        w = self.extra[name]
        self.switch(w)
        w.setFocus()
        return w

    # --- courses
    def suggestions(self, n=3):
        """For a beginner's list: one opening as White, one against 1.e4, one against 1.d4, close to the own level."""
        elo, out = self.elo(), []
        for groups in ((pages.GROUPS[0], pages.GROUPS[2]), (pages.GROUPS[1],), (pages.GROUPS[3],)):
            fit = [c for c in pages.COURSES if c['group'] in groups and levels.fits(c['level'], elo) and c['id'] not in ('e5black', 'antisic', 'vlondon') and not c['title'].startswith('Against') and (not names.gambit(c) or 'Queen’s' in c['title'])]
            fit = fit or [min((c for c in pages.COURSES if c['group'] in groups), key=lambda c: c['level'])]
            solid = ('italian', 'ruy', 'caro', 'najdorf', 'qgd', 'nimzo', 'semislav', 'scandi', 'catalan')
            out.append(max(fit, key=lambda c: (c['level'] >= elo - 500, c['id'] in solid, c['level'])))
        return out[:n]

    def root_of(self, cid, root):
        c = pages.BY_ID.get(cid)
        return c['line'].split() if c else (root or '').split()

    def course(self, cid, root, side):
        if cid not in self.courses:
            info = pages.BY_ID.get(cid, {})
            k = f'{self.mark_of_book} {cid}'
            raw = self.store.cached(k)
            if raw:
                lines = unpack(raw)
            else:
                lines = self.book.course(self.root_of(cid, root), side, level=info.get('level'), via=info.get('via', ()))
                self.store.keep(k, pack(lines))
            self.courses[cid] = (lines, self.book.chapters(lines, side, info.get('title', '')))
            self.store.set(self.size_key(cid), len(lines))
        return self.courses[cid]

    def forget_courses(self):
        """The learner has changed the book."""
        self.book.cache.clear(); self.courses.clear(); self.store.forget()

    def size_key(self, cid):
        return f"n:{cid}:{self.book.meta('games_scanned')}"      # a rebuilt book has other lines

    def course_progress(self, cid, root, side):
        """Lines done and lines in total; the total is remembered so that the list shows at once."""
        ids = self.store.lessons(cid)
        if cid in self.courses:
            lines = self.courses[cid][0]
            return sum(l.id in ids for l in lines), len(lines)
        n = self.store.get(self.size_key(cid)) or self.book.course_size(cid)
        if n is None:
            n = len(self.course(cid, root, side)[0])
        return min(len(ids), n), n

    def next_line(self, chapters, done, after=None):
        """The way through a course: the open lines of a chapter that suit the learner, then the next chapter, and the harder lines at the end.
        after: the line that was learned last"""
        i = next((i for i, c in enumerate(chapters) if any(l.id == after for l in c.lines)), 0)
        todo = [l for c in chapters[i:] + chapters[:i] for l in c.lines if l.id not in done]
        fit = [l for l in todo if levels.fits(l.level, self.elo())]
        return fit[0] if fit else min(todo, key=lambda l: levels.tier(l.level), default=None)

    def open_course(self, cid, title, side, root=None):
        self.last_course = (cid, title, side, root)
        self.extra['Course'].show_course(cid, title, side, root)
        self.switch(self.extra['Course'])
        self.extra['Course'].setFocus()

    def next_lesson(self, cid, title, side, root=None):
        l = self.next_line(self.course(cid, root, side)[1], self.store.lessons(cid))
        if l:
            return self.lesson(cid, title, side, root, l, 'Dashboard')
        self.open_course(cid, title, side, root)

    def lesson(self, cid, title, side, root, line, back='Course'):
        self.last_course = (cid, title, side, root)
        self.store.start_course(cid, title, side, self.root_of(cid, root))
        self.show_extra('Lesson').start_lesson(cid, side, line, title, back, self.course(cid, root, side)[1])

    def tour(self, cid, title, side, root, at=0):
        self.last_course = (cid, title, side, root)
        self.show_extra('Tour').start(cid, side, title, self.course(cid, root, side)[1], at)

    def open_line(self, ucis, side):
        """From the explorer: open an own course that starts at this position."""
        b = chess.Board()
        for u in ucis:
            b.push_uci(u)
        nm = self.book.name_for(b)
        title = names.pretty(nm[1]) if nm else 'All openings'
        cid = f'x{key(b)}{side}'
        if not self.course(cid, ' '.join(ucis), side)[0]:
            del self.courses[cid]
            QMessageBox.information(self, 'Training', 'The book has no further moves for this side here. Go back a few moves.')
            return
        self.open_course(cid, title, side, ' '.join(ucis))

    def review(self):
        cards = self.store.due(20)
        if cards:
            self.show_extra('Lesson').start_review(cards, 'Dashboard')

    def show_directory(self, prefix, title):
        self.go('Openings')
        self.pages['Openings'].show_from(prefix, title)

    # --- exercises
    def puzzle(self, theme, title, back):
        self.show_extra('Puzzle').start(theme, title, back)

    def guess(self, back):
        self.show_extra('Guess').start(back)

    def play(self, start, side, title, text='', goal=None, elo=1500, tag=None, back='Play'):
        self.show_extra('Game').start(start, side, title, text, goal, elo, tag, back)
        self.mark('Game', back)

    def structure(self, title, back):
        _, side, _, line, idea, task = next(s for s in STRUCTURES if s[0] == title)
        b = chess.Board()
        for t in line.split():
            b.push_san(t)
        self.play(b, side, title, names.moves_in(idea + '\n\n' + task), back=back, elo=self.store.get('level'))

    def endgame(self, title, back):
        g, _, _, fen, goal, why = next(e for e in ENDGAMES if e[1] == title)
        b = chess.Board(fen)
        self.play(b, 'w' if b.turn else 'b', title, names.moves_in(why), goal, 3200, f'{g}|{title}', back)

    def show_principle(self, k, back=None):
        if back is None:                    # link inside another page: come back to where the learner was
            cur = self.stack.currentWidget()
            back = next((n for n, p in self.pages.items() if p is cur), None) or next(('@' + n for n, p in self.extra.items() if p is cur), 'Principles')
        self.show_extra('Principle').start(k, back)

    def practise(self, target, title):
        kind, what = target
        if kind == 'puzzle':
            self.puzzle(what, dict(THEMES + END_THEMES)[what], 'Principles')
        elif kind == 'structure':
            self.structure(what, 'Principles')
        elif kind == 'endgame':
            self.endgame(what, 'Principles')
        else:
            c = pages.BY_ID[what]
            self.open_course(what, c['title'], c['side'])

    def explore(self, ucis, title, flip, back, at=None, rate=False):
        self.show_extra('Explorer').start(ucis, title, flip, back, at, rate)

    def show_games(self, prefix, title):
        self.pages['Games'].filter(prefix, title)
        self.go('Games')

    def closeEvent(self, e):
        self.engine.cancel(self.stack.currentWidget())
        self.engine.stop()
        super().closeEvent(e)


def main():
    if paths.WINDOWS:                       # a button of its own in the taskbar, not that of python
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('espeonbeep.ouverture')
    app = QApplication(sys.argv)
    app.setApplicationName('ouverture')
    app.setApplicationDisplayName('Ouverture')
    app.setDesktopFileName('ouverture')
    app.setStyle('Fusion')
    app.setWindowIcon(QIcon.fromTheme('ouverture', QIcon(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons', 'logo.svg'))))
    glass.look()
    w = Main()
    w.apply()
    if hasattr(app.styleHints(), 'colorSchemeChanged'):        # since Qt 6.5
        app.styleHints().colorSchemeChanged.connect(lambda _: w.apply())
    w.show()
    if '--selftest' in sys.argv:            # for packagers: open the window and close it again
        QTimer.singleShot(400, w.close)
    else:
        launcher.rename(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DesktopLocation))
        w.watch_updates()
        if paths.WINDOWS and not w.engine.path and engine.downloadable():
            w.fetch_engine()                # no package manager there that could bring it
    code = app.exec()
    if '--selftest' not in sys.argv:
        update.started()
    sys.exit(code)
