"""Chessboard: drag or click, arrows, highlights, move ratings, animation, piece sets."""
import math
import os

import chess
from PyQt6.QtCore import QEasingCurve, QPointF, QRectF, QSize, Qt, QTimer, QVariantAnimation, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QPolygonF, QRadialGradient
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QSizePolicy, QWidget

from . import sound
from .rating import KINDS, expected, fmt
from .style import T

PIECES = os.path.join(os.path.dirname(__file__), 'pieces')
SETS = [('Classic', 'cburnett'), ('Merida', 'merida'), ('Chessnut', 'chessnut'), ('Fantasy', 'fantasy'), ('Celtic', 'celtic'), ('Spatial', 'spatial'),
        ('Block', 'mpchess'), ('Rhos', 'rhosgfx'), ('Papercut', 'papercut'), ('Totoy', 'totoy'), ('Pixel', 'pixel'), ('Letters', 'letter')]
SPEEDS = [('Off', 0), ('Fast', 110), ('Normal', 190), ('Slow', 380)]
MOTION = True               # interface animations, switched in the settings
SHINE = 1150                # milliseconds a brilliant move shines
_svg = {}
_set = 'cburnett'
_mini = {}


def later(owner, ms, fn):
    """Call fn after ms, unless the owner is gone by then."""
    t = QTimer(owner)
    t.setSingleShot(True)
    t.timeout.connect(fn); t.timeout.connect(t.deleteLater)
    t.start(ms)


def use_set(name):
    global _set
    if name != _set and os.path.isdir(os.path.join(PIECES, name)):
        _set = name


def piece_renderer(sym, name=None):
    k = (name or _set, sym)
    if k not in _svg:
        _svg[k] = QSvgRenderer(os.path.join(PIECES, k[0], ('w' if sym.isupper() else 'b') + sym.upper() + '.svg'))
    return _svg[k]


def mini(position, size, flip=False, ratio=1.0, last=None):
    """Small picture of a position, kept until the look of the board changes."""
    n = round(size * ratio / 8) * 8
    k = (position.board_fen(), last, n, flip, _set, T['sq_l'], T['sq_d'], T['mark'])
    if k not in _mini:
        if len(_mini) > 600:
            _mini.clear()
        pm, s = QPixmap(n, n), n // 8
        p = QPainter(pm)
        for sq in chess.SQUARES:
            x, y = chess.square_file(sq), 7 - chess.square_rank(sq)
            r = QRectF((7 - x if flip else x) * s, (7 - y if flip else y) * s, s, s)
            p.fillRect(r, QColor(T['sq_d' if (x + y) % 2 else 'sq_l']))
            if last and sq in (last.from_square, last.to_square):
                c = QColor(T['mark']); c.setAlphaF(.72)
                p.fillRect(r, c)
            piece = position.piece_at(sq)
            if piece:
                piece_renderer(piece.symbol()).render(p, r)
        p.end()
        _mini[k] = pm
    pm = _mini[k]
    pm.setDevicePixelRatio(n / size)
    return pm


def draw_mark(p, kind, r):
    """Draw the round badge of a move rating into the rectangle r."""
    color = QColor(KINDS[kind][2])
    p.setPen(QPen(QColor(255, 255, 255, 230), r.width() * .07))
    p.setBrush(color)
    p.drawEllipse(r)
    c, u = r.center(), r.width()
    white = QColor('white')
    if kind == 'best':
        pts = [QPointF(c.x() + math.sin(i * math.pi / 5) * u * (.33 if i % 2 == 0 else .14),
                       c.y() - math.cos(i * math.pi / 5) * u * (.33 if i % 2 == 0 else .14)) for i in range(10)]
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(white); p.drawPolygon(QPolygonF(pts))
    elif kind in ('excellent', 'good'):
        p.setPen(QPen(white, u * .11, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPolyline(QPolygonF([QPointF(c.x() - u * .2, c.y() + u * .02), QPointF(c.x() - u * .05, c.y() + u * .17), QPointF(c.x() + u * .22, c.y() - u * .16)]))
    elif kind == 'book':
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(white)
        for d in (-1, 1):
            p.drawPolygon(QPolygonF([QPointF(c.x() + d * u * .03, c.y() - u * .14), QPointF(c.x() + d * u * .27, c.y() - u * .2),
                                     QPointF(c.x() + d * u * .27, c.y() + u * .15), QPointF(c.x() + d * u * .03, c.y() + u * .22)]))
    else:
        f = QFont(p.font()); f.setPixelSize(max(6, int(u * .62))); f.setBold(True)
        p.setFont(f); p.setPen(white)
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, KINDS[kind][1])


def shine_under(p, r, t):
    """Brilliant move, below the pieces: light spreads from the square r. t runs from 0 to 1."""
    s, c, e = r.width(), r.center(), 1 - (1 - t) ** 3
    g = QRadialGradient(c, s * (.6 + .75 * e))
    for at, a in ((0, .8), (.45, .45), (1, 0)):
        k = QColor(KINDS['brilliant'][2]).lighter(135)
        k.setAlphaF(a * (1 - t))
        g.setColorAt(at, k)
    p.setPen(Qt.PenStyle.NoPen); p.setBrush(g)
    p.drawEllipse(c, s * (.6 + .75 * e), s * (.6 + .75 * e))
    p.setBrush(Qt.BrushStyle.NoBrush)
    for late in (0, .18):
        u = (t - late) / (1 - late)
        if u > 0:
            p.setPen(QPen(QColor(255, 255, 255, round(210 * (1 - u))), max(.5, s * .07 * (1 - u))))
            q = s * (.4 + .8 * (1 - (1 - u) ** 3))
            p.drawEllipse(c, q, q)


def shine_over(p, r, t):
    """Brilliant move, above the pieces: a gleam crosses the square and small stars fly off."""
    s, c, e = r.width(), r.center(), 1 - (1 - t) ** 3
    u = (t - .08) / .42
    if 0 < u < 1:
        x = r.left() - s * .5 + 2 * s * u
        g = QLinearGradient(QPointF(x - s * .3, r.top()), QPointF(x + s * .1, r.top() + s * .3))
        for at, a in ((0, 0), (.5, 150), (1, 0)):
            g.setColorAt(at, QColor(255, 255, 255, a))
        p.fillRect(r, g)
    p.setPen(Qt.PenStyle.NoPen)
    for i in range(10):
        a, far = math.radians(36 * i - 72), (1.12, .8)[i % 2]
        size = s * (.2, .14)[i % 2] * math.sin(math.pi * min(1, .12 + .88 * t))
        at = c + QPointF(math.cos(a), math.sin(a)) * s * (.25 + (far - .25) * e)
        p.setBrush(QColor(('#ffffff', '#63e0d4', '#ffe08a')[i % 3]))
        p.drawPolygon(QPolygonF([at + QPointF(math.sin(k * math.pi / 4 + t), -math.cos(k * math.pi / 4 + t)) * (size if k % 2 == 0 else size * .32) for k in range(8)]))


def mark_pixmap(kind, size=18):
    pm = QPixmap(size * 2, size * 2)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    draw_mark(p, kind, QRectF(2, 2, size * 2 - 4, size * 2 - 4))
    p.end()
    pm.setDevicePixelRatio(2)
    return pm


class Board(QWidget):
    moved = pyqtSignal(object)      # chess.Move played by the user (already legal)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.board = chess.Board()
        self.flip = False
        self.free = False           # may the user move?
        self.side = None            # only this color (None = both)
        self.speed, self.coords, self.dots, self.loud = 190, True, True, True
        self.last = None
        self.arrows = []            # (from, to, color); the same square twice marks the piece on it
        self.badge = None           # (square, kind)
        self.seen = lambda board: None      # told about every position
        self.sel = self.drag = self.press = None
        self.promo = None
        self.anim = self.pop = None
        self.t = self.pop_t = self.dot_t = self.arrow_t = 1.0
        self.shine, self.runs = None, {}    # (square, 0 to 1) of a brilliant move, running small animations
        self.slides, self.fades = {}, []    # square -> origin, [(symbol, square)]
        self.dropped = None                 # square a piece was just dropped on by hand
        self.cache = {}
        self.setMinimumSize(320, 320)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAccessibleName('Chessboard')

    def sizeHint(self):
        return QSize(620, 620)

    # --- state
    def show_board(self, board, last=None, animate=None):
        old = self.board
        if last is not None and self.loud and board.move_stack and old.fen() != board.fen():
            prev = board.copy()
            if prev.pop() == last and prev.board_fen() == old.board_fen():
                sound.play(sound.for_move(prev, last, board))
        if self.shine and board.piece_at(self.shine[0]) != old.piece_at(self.shine[0]):
            self._stop('shine'); self.shine = None
        self.board = board.copy()
        self.last = last
        self.sel = self.drag = self.press = self.promo = None
        self.badge = None
        if self.anim:
            self.anim.stop()
        self.slides, self.fades, self.t = {}, [], 1.0
        if self.speed and animate is not False and self.isVisible():
            self._diff(old, board)
        self.dropped = None
        self.seen(board)
        if self.slides or self.fades:
            self.t = 0.0
            self.anim = self._animation(self.speed, self._tick, QEasingCurve.Type.InOutCubic)
        self.update()

    def _diff(self, old, new):
        """Match vanished and appeared pieces so that any change of position can slide."""
        a, b = old.piece_map(), new.piece_map()
        gone = [s for s, p in a.items() if b.get(s) != p]
        came = [s for s, p in b.items() if a.get(s) != p]
        if len(came) > 4:                   # a different position altogether
            return
        for s in sorted(came, key=lambda s: s != getattr(self.last, 'to_square', None)):
            p = b[s]
            src = [g for g in gone if a[g] == p]
            if not src and self.last and self.last.promotion and s == self.last.to_square and self.last.from_square in gone:
                src = [self.last.from_square]
            if src:
                g = min(src, key=lambda g: (self.last is not None and g != self.last.from_square, chess.square_distance(g, s)))
                gone.remove(g)
                if s != self.dropped:
                    self.slides[s] = g
        self.fades = [(a[g].symbol(), g) for g in gone]

    def _animation(self, ms, fn, curve):
        an = QVariantAnimation(self)
        an.setDuration(ms)
        an.setEasingCurve(curve)
        an.setStartValue(0.0); an.setEndValue(1.0)
        an.valueChanged.connect(fn)
        an.start()
        return an

    def _tick(self, v):
        self.t = v
        self.update()

    def _pop(self, v):
        self.pop_t = v
        self.update()

    def _stop(self, name):
        if name in self.runs:
            self.runs.pop(name).stop()

    def _run(self, name, ms, fn, curve=QEasingCurve.Type.OutCubic):
        """A small animation of its own; without animations it is at its end at once."""
        self._stop(name)
        if MOTION and self.speed and self.isVisible():
            fn(0.0)
            self.runs[name] = self._animation(ms, fn, curve)
        else:
            fn(1.0)

    def _dots(self, v):
        self.dot_t = v
        self.update()

    def _arrows(self, v):
        self.arrow_t = v
        self.update()

    def _shine(self, v):
        self.shine = (self.shine[0], v) if self.shine and v < 1 else None
        self.update()

    def _brilliant(self, sq):
        """The only good move that gets a show; it waits until the piece has arrived."""
        def start():
            if self.badge == (sq, 'brilliant'):
                self.shine = (sq, 0.0)
                self._run('pop', 460, self._pop, QEasingCurve.Type.OutBack)
                self._run('shine', SHINE, self._shine, QEasingCurve.Type.Linear)
        if MOTION and self.speed and self.isVisible():
            self.pop_t = 0.0
            later(self, self.speed if self.t < 1 else 0, start)

    def set_arrows(self, arrows):
        if arrows and arrows != self.arrows:
            self._run('arrows', 200, self._arrows)
        self.arrows = arrows
        self.update()

    def set_badge(self, sq, kind):
        new = (sq, kind) if kind else None
        if new != self.badge:
            self._stop('pop')
            self.badge, self.pop_t = new, 1.0
            if kind == 'brilliant':
                self._brilliant(sq)
            elif new and self.speed and kind in ('inaccuracy', 'miss', 'mistake', 'blunder'):
                self.pop = self._animation(260, self._pop, QEasingCurve.Type.OutBack)
        self.update()

    # --- geometry
    def geo(self):
        s = min(self.width(), self.height()) // 8
        return 0, 0, s

    def rect_of(self, sq):
        x0, y0, s = self.geo()
        f, r = chess.square_file(sq), chess.square_rank(sq)
        if self.flip:
            f, r = 7 - f, 7 - r
        return QRectF(x0 + f * s, y0 + (7 - r) * s, s, s)

    def square_at(self, pos):
        x0, y0, s = self.geo()
        f, r = int((pos.x() - x0) // s), 7 - int((pos.y() - y0) // s)
        if not (0 <= f < 8 and 0 <= r < 8):
            return None
        return chess.square(7 - f, 7 - r) if self.flip else chess.square(f, r)

    # --- painting
    def pix(self, sym, s):
        k = (sym, s, self.devicePixelRatioF(), _set)
        if k not in self.cache:
            if len(self.cache) > 60:
                self.cache.clear()
            pm = QPixmap(int(s * k[2]), int(s * k[2]))
            pm.fill(Qt.GlobalColor.transparent)
            q = QPainter(pm)
            piece_renderer(sym).render(q)
            q.end()
            pm.setDevicePixelRatio(k[2])
            self.cache[k] = pm
        return self.cache[k]

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        x0, y0, s = self.geo()
        light, dark, mark = QColor(T['sq_l']), QColor(T['sq_d']), QColor(T['mark'])
        for lt, c in ((1, light), (0, dark)):       # the empty board in few strokes
            if lt:
                p.fillRect(QRectF(x0, y0, 8 * s, 8 * s), c)
            else:
                p.setPen(Qt.PenStyle.NoPen); p.setBrush(c); p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
                p.drawRects([QRectF(x0 + (2 * i + 1 - j % 2) * s, y0 + j * s, s, s) for j in range(8) for i in range(4)])
                p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for sq in {self.sel, *((self.last.from_square, self.last.to_square) if self.last else ())} - {None}:
            m = QColor(mark); m.setAlpha(185 if sq != self.sel else 225)
            p.fillRect(self.rect_of(sq), m)
        for a, b, c in self.arrows:
            if a == b:                              # a marked piece: the whole square, with a frame
                r, e = self.rect_of(a), s * .06
                p.setOpacity(self.arrow_t); p.fillRect(r, QColor(c))
                p.setPen(QPen(QColor(c).darker(145), e)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawRect(r.adjusted(e / 2, e / 2, -e / 2, -e / 2)); p.setOpacity(1)
        if self.board.is_check():
            c = QColor(T['bad']); c.setAlpha(140)
            p.fillRect(self.rect_of(self.board.king(self.board.turn)), c)
        if self.shine:
            shine_under(p, self.rect_of(self.shine[0]), self.shine[1])
        if self.coords:
            f = QFont(self.font()); f.setPixelSize(max(9, s // 7)); f.setBold(True); p.setFont(f)
            for i in range(8):
                rank, file = (i if self.flip else 7 - i), (7 - i if self.flip else i)
                p.setPen(dark if (0 + i) % 2 == 0 else light)
                p.drawText(QRectF(x0 + 3, y0 + i * s + 1, s, s), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, str(rank + 1))
                p.setPen(light if i % 2 == 0 else dark)
                p.drawText(QRectF(x0 + i * s, y0 + 7 * s, s - 3, s - 1), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom, 'abcdefgh'[file])
        for sq, pc in self.board.piece_map().items():
            if (sq in self.slides and self.t < 1) or (self.drag is not None and sq == self.press):
                continue
            if self.shine and sq == self.shine[0]:
                self._scaled(p, self.rect_of(sq).center(), pc.symbol(), s, 1 + .16 * math.sin(math.pi * min(1, self.shine[1] / .4)))
                continue
            p.drawPixmap(self.rect_of(sq).topLeft(), self.pix(pc.symbol(), s))
        if self.t < 1:
            p.setOpacity(1 - self.t)
            for sym, sq in self.fades:
                self._scaled(p, self.rect_of(sq).center(), sym, s, 1 - .25 * self.t)
            p.setOpacity(1)
        if self.sel is not None and self.free and self.dots:
            k = .5 + .5 * self.dot_t
            p.setPen(Qt.PenStyle.NoPen)
            for m in self.board.legal_moves:
                if m.from_square == self.sel:
                    r = self.rect_of(m.to_square)
                    dot = QColor(20, 28, 30, round(70 * self.dot_t))
                    if self.board.piece_at(m.to_square):
                        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(dot, s * .08))
                        p.drawEllipse(r.adjusted(s * .07, s * .07, -s * .07, -s * .07)); p.setPen(Qt.PenStyle.NoPen)
                    else:
                        p.setBrush(dot); p.drawEllipse(r.center(), s * .14 * k, s * .14 * k)
        p.setOpacity(self.arrow_t)
        for a in self.arrows:
            if a[0] != a[1]:
                self._arrow(p, *a, s)
        p.setOpacity(1)
        if self.t < 1:
            for sq, src in self.slides.items():
                a, b = self.rect_of(src).topLeft(), self.rect_of(sq).topLeft()
                pc = self.board.piece_at(sq)
                if pc:
                    p.drawPixmap(a + (b - a) * self.t, self.pix(pc.symbol(), s))
        if self.shine:
            shine_over(p, self.rect_of(self.shine[0]), self.shine[1])
        if self.badge and self.t >= 1 and self.pop_t > 0:
            r = self.rect_of(self.badge[0])
            d = s * .4
            x = min(r.right() - d * .62, x0 + 8 * s - d)
            y = max(r.top() - d * .38, y0)
            z = d * max(.05, self.pop_t)
            draw_mark(p, self.badge[1], QRectF(x + (d - z) / 2, y + (d - z) / 2, z, z))
        if self.drag is not None and self.board.piece_at(self.press):
            self._scaled(p, self.drag, self.board.piece_at(self.press).symbol(), s, 1.1)
        if self.promo:
            p.fillRect(QRectF(x0, y0, 8 * s, 8 * s), QColor(0, 0, 0, 90))
            for r, pt in self.promo_rects():
                p.fillRect(r, QColor(T['pop']))
                p.setPen(QPen(QColor(T['line']), 1)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawRect(r)
                p.drawPixmap(r.topLeft(), self.pix(chess.Piece(pt, self.board.turn).symbol(), s))

    def _scaled(self, p, c, sym, s, k):
        """A piece around the point c, k times its size."""
        p.save()
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        p.translate(c); p.scale(k, k)
        p.drawPixmap(QPointF(-s / 2, -s / 2), self.pix(sym, s))
        p.restore()

    def _arrow(self, p, a, b, color, s):
        A, B = self.rect_of(a).center(), self.rect_of(b).center()
        c = QColor(color); c.setAlpha(200)
        d = B - A
        n = math.hypot(d.x(), d.y())
        u, v = d / n, QPointF(-d.y() / n, d.x() / n)
        w, h, st = s * .085, s * .32, A + u * s * .3
        nk = B - u * h
        path = QPainterPath()
        path.addPolygon(QPolygonF([st + v * w, nk + v * w, nk + v * h * .62, B, nk - v * h * .62, nk - v * w, st - v * w]))
        path.closeSubpath()
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(c); p.drawPath(path)

    # --- input
    def promo_rects(self):
        r = self.rect_of(self.promo[0].to_square)
        down = r.top() < self.height() / 2
        return [(r.translated(0, (i if down else -i) * r.height()), pt) for i, pt in enumerate((chess.QUEEN, chess.KNIGHT, chess.ROOK, chess.BISHOP))]

    def mine(self, sq):
        pc = self.board.piece_at(sq) if sq is not None else None
        return pc is not None and pc.color == self.board.turn and (self.side is None or self.side == pc.color)

    def attempt(self, a, b):
        ms = [m for m in self.board.legal_moves if m.from_square == a and m.to_square == b]
        if not ms:
            return False
        if len(ms) > 1:
            self.promo = ms
            self.update()
            return True
        self.sel = None
        self.moved.emit(ms[0])
        return True

    def mousePressEvent(self, e):
        if not self.free or e.button() != Qt.MouseButton.LeftButton:
            return
        if self.promo:
            for r, pt in self.promo_rects():
                if r.contains(e.position()):
                    m = next(m for m in self.promo if m.promotion == pt)
                    self.promo = self.sel = None
                    self.moved.emit(m)
                    return
            self.promo = self.sel = None
            self.update()
            return
        sq = self.square_at(e.position())
        if self.sel is not None and sq is not None and sq != self.sel and self.attempt(self.sel, sq):
            return
        self.was = self.sel == sq
        self.sel = self.press = sq if self.mine(sq) else None
        if self.sel is not None and not self.was:
            self._run('dots', 130, self._dots)
        self.update()

    def mouseMoveEvent(self, e):
        if self.press is not None and e.buttons() & Qt.MouseButton.LeftButton:
            self.drag = e.position()
            self.update()

    def mouseReleaseEvent(self, e):
        if self.press is None:
            return
        a, dragged, self.press, self.drag = self.press, self.drag is not None, None, None
        sq = self.square_at(e.position())
        if dragged and sq is not None and sq != a:
            self.dropped = sq
            if not self.attempt(a, sq):
                self.dropped = None
        elif not dragged and getattr(self, 'was', False):
            self.sel = None
        self.update()


class EvalBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cp, self.flip, self.ref, self.share, self.anim, self.smooth = None, False, None, .5, None, True
        self.setFixedWidth(22)

    def set(self, cp, flip=False):
        self.cp, self.flip = cp, flip
        self.setToolTip('Evaluation: ' + fmt(cp) if cp is not None else '')
        goal = expected(cp) if cp is not None else .5
        if self.anim:
            self.anim.stop()
        if self.smooth and self.isVisible():
            self.anim = QVariantAnimation(self)
            self.anim.setDuration(260)
            self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            self.anim.setStartValue(float(self.share)); self.anim.setEndValue(float(goal))
            self.anim.valueChanged.connect(self._tick)
            self.anim.start()
        else:
            self.share = goal
        self.update()

    def _tick(self, v):
        self.share = v
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        h = self.ref.geo()[2] * 8 if self.ref else self.height()
        wh = h * self.share
        p.fillRect(0, 0, self.width(), h, QColor('#3a4144'))
        p.fillRect(QRectF(0, 0 if self.flip else h - wh, self.width(), wh), QColor('#f3f3ee'))
        if self.cp is not None:
            f = QFont(self.font()); f.setPixelSize(9); f.setBold(True); p.setFont(f)
            white = expected(self.cp) >= .5
            p.setPen(QColor('#3a4144') if white else QColor('#f3f3ee'))
            p.drawText(QRectF(0, h - 16 if white != self.flip else 2, self.width(), 14), Qt.AlignmentFlag.AlignCenter, fmt(abs(self.cp)).lstrip('+'))
