"""Small building blocks for the interface."""
import html
import math
import os
import random
import time
from functools import reduce

from PyQt6.QtCore import QEasingCurve, QEvent, QPoint, QPointF, QRect, QRectF, QSize, Qt, QTimer, QUrl, QVariantAnimation, pyqtSignal
from PyQt6.QtGui import QColor, QDesktopServices, QFont, QFontMetrics, QIcon, QKeySequence, QPainter, QPainterPath, QPen, QPixmap, QRegion, QShortcut
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import (QFrame, QGraphicsOpacityEffect, QGridLayout, QHBoxLayout, QLabel, QLayout, QListWidget, QHeaderView, QListWidgetItem, QPushButton, QScrollArea, QSizePolicy,
                             QStyle, QStyledItemDelegate, QStyleOptionButton, QStylePainter, QTextBrowser, QTreeWidget, QVBoxLayout, QWidget)

from . import horse, names, sound, style
from .board import Board, EvalBar, later, mark_pixmap, mini, piece_renderer
from .rating import KINDS
from .coach import SORRY, THANKS, loosen
from .style import T

MOTION = {'on': True, 'light': False}       # interface animations, switched in the settings; light: spare a weak computer


class Text(QLabel):
    """Wrapped text that never gets less height than it needs."""
    def fit(self):
        if self.wordWrap():
            self.setMinimumHeight(0)            # the old minimum would count as needed height
            self.setMinimumHeight(max(0, self.heightForWidth(self.width())))

    def setText(self, t):
        super().setText(t)
        self.fit()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            self.fit()


class Soft(QPushButton):
    """Button whose colour under the pointer fades in and out."""
    heat, hot = 1.0, None

    def enterEvent(self, e):
        super().enterEvent(e)
        self.warm()

    def leaveEvent(self, e):
        super().leaveEvent(e)
        self.warm()

    def warm(self):
        if self.hot:
            self.hot.stop()
        self.hot = animate(self, 130, self.glow) if self.isEnabled() and not self.isDown() else None

    def glow(self, v):
        self.heat = v
        self.update()

    def paintEvent(self, e):
        if self.heat >= 1 or self.isDown() or not self.isEnabled():
            return super().paintEvent(e)
        p, o, over = QStylePainter(self), QStyleOptionButton(), QStyle.StateFlag.State_MouseOver
        self.initStyleOption(o)
        now = o.state
        p.setOpacity(1 - self.heat if T['base'] == 'transparent' else 1)        # translucent colours must not add up
        o.state = now ^ over
        p.drawControl(QStyle.ControlElement.CE_PushButton, o)
        p.setOpacity(self.heat)
        o.state = now
        p.drawControl(QStyle.ControlElement.CE_PushButton, o)


class Title(QLabel):
    """One line that is shortened with dots where there is no room."""
    def __init__(self):
        super().__init__()
        self.setProperty('role', 'h2')
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

    def paintEvent(self, _):
        p, m = QPainter(self), self.fontMetrics()
        p.setPen(QColor(T['ink']))
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignVCenter, m.elidedText(self.text(), Qt.TextElideMode.ElideRight, self.width()))
        self.setToolTip(self.text() if m.horizontalAdvance(self.text()) > self.width() else '')


class Link(Soft):
    """Text button that is shortened with dots where there is no room."""
    def __init__(self, text=''):
        super().__init__(text)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

    def minimumSizeHint(self):
        s = self.sizeHint()
        return QSize(min(60, s.width()), s.height())

    def initStyleOption(self, o):
        super().initStyleOption(o)
        if self.fontMetrics().horizontalAdvance(self.text()) > self.width() > 0 and self.isVisible():
            o.text = self.fontMetrics().elidedText(self.text(), Qt.TextElideMode.ElideRight, self.width())


class Tree(QTreeWidget):
    """List whose columns follow the text size; wide ones shrink in a narrow window."""
    def __init__(self, headers, widths, stretch=0):
        super().__init__()
        self.setHeaderLabels(headers)
        self.widths, self.free = widths, stretch
        h = self.header()
        h.setStretchLastSection(False)
        h.setMinimumSectionSize(30)
        for i in range(len(widths)):
            h.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch if i == stretch else QHeaderView.ResizeMode.Fixed)

    def fit(self):
        s, wide = style.SCALE, [w for i, w in enumerate(self.widths) if w >= 160 and i != self.free]
        room = self.viewport().width() - s * sum(w for i, w in enumerate(self.widths) if w < 160 and i != self.free)
        for i, w in enumerate(self.widths):
            if i != self.free:
                self.setColumnWidth(i, round(w * s if w < 160 else max(60, min(w * s, room * w / (sum(wide) + 250)))))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            self.fit()


class Tab(Soft):
    """Has room for its bold text from the start, so nothing is cut off or moves when it is chosen."""
    def sizeHint(self):
        s, f = super().sizeHint(), QFont(self.font())
        f.setWeight(QFont.Weight.DemiBold)
        bold = QFontMetrics(f).horizontalAdvance(self.text())
        f.setWeight(QFont.Weight.Normal)
        return QSize(s.width() + max(0, bold - QFontMetrics(f).horizontalAdvance(self.text())) + 2, s.height())


ICONS = {           # line drawings for the navigation, 24 units wide; the website has the same
    'first': 'M17 6l-6 6 6 6M7 6v12', 'prev': 'M15 6l-6 6 6 6', 'next': 'M9 6l6 6-6 6', 'last': 'M7 6l6 6-6 6M17 6v12', 'back': 'M15 5l-7 7 7 7',
    'undo': 'M9 6 4 11l5 5M4 11h10a5.500 5.500 0 0 1 0 8h-3', 'again': 'M19 12a7 7 0 1 1-2.200-5.100M19 3v4.500h-4.500', 'flip': 'M8 4v15M8 4 4.500 7.500M8 4l3.500 3.500M16 20V5M16 20l-3.500-3.500M16 20l3.500-3.500',
    'eye': 'M2.500 12C5 7.500 8.500 5.500 12 5.500s7 2 9.500 6.500c-2.500 4.500-6 6.500-9.500 6.500S5 16.500 2.500 12zM12 9.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5', 'star': 'M12 4l2.400 5.100 5.600.700-4.100 3.800 1.100 5.500-5-2.800-5 2.800 1.100-5.500L4 9.800l5.600-.700z',
    'review': 'M4 7.500h11v12H4zM8 7.500v-3h12v12h-5M7 13.500l2 2 3.500-4',
    'Dashboard': 'M4 11 12 4l8 7v9h-5v-6H9v6H4z',
    'Openings': 'M12 6C9 4 6 4 3 5v13c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1zM12 6v13',
    'Principles': 'M9 18h6M10 21h4M8.500 15C6 13 5.500 11 5.500 9.500a6.500 6.500 0 0 1 13 0C18.500 11 18 13 15.500 15z',
    'Puzzles': 'M4 8h4.500a2.500 2.500 0 1 1 5 0H18v4.500a2.500 2.500 0 1 1 0 5V20H4z',
    'Middlegame': 'M5 5l10 10M19 5 9 15M4.500 14.500l5 5M19.500 14.500l-5 5M6 18l-2 2M18 18l2 2',
    'Endgame': 'M12 3v5M9.500 5.500h5M8 20h8M9 20l-1-4C5 14 4.500 9.500 8 9c2-.300 3.500 1 4 2.500C12.500 10 14 8.700 16 9c3.500.500 3 5 0 7l-1 4',
    'Play': 'M7 4.500v15L19.500 12z',
    'Games': 'M4 5h16v14H4zM4 9.700h16M4 14.300h16M9 5v14',
    'Settings': 'M4 7h9M17 7h3M4 17h3M11 17h9M15 5a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM9 15a2 2 0 1 0 0 4 2 2 0 0 0 0-4z',
}


def nav_icon(name, ratio=1.0):
    """In its own colour; quiet in the themes that have one colour only."""
    out, plain = QIcon(), style.THEME in ('linux', 'terminal')
    for state, c in ((QIcon.State.Off, T['muted']), (QIcon.State.On, T['accent'])):
        own = None if plain else COLOURS.get(name)
        out.addPixmap(drawing(ICONS[name], own or c, 22, ratio, fill=.26 if own else 0), QIcon.Mode.Normal, state)
    return out


COLOURS = {         # every kind of training has a colour of its own
    'Openings': '#4d86c6', 'Principles': '#c98f1e', 'Puzzles': '#cf6a3f', 'Middlegame': '#b65578', 'Endgame': '#8468c2', 'Play': '#5f9440', 'Games': '#3f9690', 'review': '#4d86c6'}


def drawing(path, colour, size, ratio=1.0, width=1.8, fill=0.0, gap=0):
    """gap: room on the right, towards the text"""
    pm = QPixmap(QSize(size + gap, size) * ratio)
    pm.setDevicePixelRatio(ratio)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    c = QColor(colour).name()
    QSvgRenderer(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{path}" fill="{c if fill else "none"}" fill-opacity="{fill}" stroke="{c}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/></svg>'.encode()).render(p, QRectF(0, 0, size, size))
    p.end()
    return pm


class Tool(Soft):
    """Button with a small drawing in front of its text."""
    def __init__(self, text, ico, fn, tip=None):
        super().__init__(text)
        self.ico, self.ink = ico, None
        self.clicked.connect(lambda _=False: fn())
        if tip:
            self.setToolTip(tip); self.setAccessibleName(tip)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumWidth(30)

    def paintEvent(self, e):
        ink = T['ink' if self.isEnabled() else 'muted']
        if ink != self.ink:                 # the colours of the theme have changed
            self.ink, n = ink, 18 if self.text() else 20
            gap = 5 if self.text() else 0
            self.setIcon(QIcon(drawing(ICONS[self.ico], ink, n, self.devicePixelRatioF(), 2.2, gap=gap))); self.setIconSize(QSize(n + gap, n))
        super().paintEvent(e)


def arrows(go, now, last):
    """The four arrows that lead through a game."""
    return [Tool('', i, fn, tip) for i, tip, fn in (('first', 'Start', lambda: go(0)), ('prev', 'Previous move', lambda: now() and go(now() - 1)),
                                                   ('next', 'Next move', lambda: now() < last() and go(now() + 1)), ('last', 'End', lambda: go(last())))]


class Strip(QWidget):
    """A player over or under the board: name, what has been captured, and the lead in material."""
    HIGH = 40

    def __init__(self, parent, white, name, note):
        super().__init__(parent)
        self.white, self.name, self.note, self.loot, self.lead, self.turn = white, name, note, [], 0, False
        self.setAccessibleName(name)

    def look(self, board):
        first, foe, worth = board.root(), not self.white, (1, 3, 3, 5, 9)
        n = lambda b, k, c: len(b.pieces(k, c))
        lost = [n(first, k, foe) - n(board, k, foe) for k in range(1, 6)]
        lost[0] += sum(min(0, x) for x in lost[1:])         # a promoted pawn was not captured
        value = lambda c: sum(v * n(board, k, c) for k, v in enumerate(worth, 1))
        self.loot = [(k, x) for k, x in enumerate(lost, 1) if x > 0]
        self.lead, self.turn = value(self.white) - value(foe), board.turn == self.white and not board.is_game_over()
        self.update()

    def paintEvent(self, _):
        p, h = QPainter(self), self.height()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        box = QRectF(2, 4, h - 8, h - 8)
        p.setPen(QPen(QColor(T['accent']), 2) if self.turn else QPen(QColor(T['line']), 1))
        p.setBrush(QColor(T['sq_d' if self.white else 'sq_l']))
        p.drawRoundedRect(box, 5, 5)
        piece_renderer('K' if self.white else 'k').render(p, box.adjusted(1, 1, -1, -1))
        right, A = float(self.width()), Qt.AlignmentFlag
        small, bold = QFont(self.font()), QFont(self.font())
        small.setPixelSize(round(12 * style.SCALE)); bold.setPixelSize(round(15 * style.SCALE)); bold.setWeight(QFont.Weight.Bold)
        if self.lead > 0:
            f = QFont(small); f.setWeight(QFont.Weight.Bold)
            p.setFont(f); p.setPen(QColor(T['muted']))
            w = p.fontMetrics().horizontalAdvance(f'+{self.lead}') + 6
            p.drawText(QRectF(right - w, 0, w, h), A.AlignRight | A.AlignVCenter, f'+{self.lead}')
            right -= w
        size, step = 21, 10
        for k, n in reversed(self.loot):
            right -= size + (n - 1) * step
            for i in range(n):
                piece_renderer('.PNBRQ'[k] if not self.white else '.pnbrq'[k]).render(p, QRectF(right + i * step, (h - size) / 2, size, size))
            right -= 1
        x = box.right() + 9
        p.setFont(bold); p.setPen(QColor(T['ink']))
        name = p.fontMetrics().elidedText(self.name, Qt.TextElideMode.ElideRight, max(20, int(right - x - 8)))
        w = p.fontMetrics().horizontalAdvance(name)
        p.drawText(QRectF(x, 0, w + 4, h), A.AlignLeft | A.AlignVCenter, name)
        p.setFont(small); p.setPen(QColor(T['muted']))
        if x + w + 10 + p.fontMetrics().horizontalAdvance(self.note) < right:
            p.drawText(QRectF(x + w + 9, 1, right - x - w - 9, h), A.AlignLeft | A.AlignVCenter, self.note)


def label(text='', role=None, wrap=True):
    l = Text(text)
    l.setTextFormat(Qt.TextFormat.PlainText)
    l.setWordWrap(wrap)
    if wrap:
        sp = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        sp.setHeightForWidth(True)
        l.setSizePolicy(sp)
    if role:
        l.setProperty('role', role)
    return l


def button(text, fn=None, role=None, tip=None):
    b = {'link': Link, 'tab': Tab, 'chip': Tab}.get(role, Soft)(text)
    if role:
        b.setProperty('role', role)
    if fn:
        b.clicked.connect(lambda _=False: fn())
    if tip:
        b.setToolTip(tip)
    if role in ('link', 'tab'):
        b.setCursor(Qt.CursorShape.PointingHandCursor)
    return b


def rule():
    f = QFrame()
    f.setObjectName('rule')
    f.setFixedHeight(1)
    return f


def row(*items, spacing=8, stretch=True):
    h = QHBoxLayout()
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(spacing)
    for i in items:
        if isinstance(i, int):
            h.addStretch(i)
        elif isinstance(i, QWidget):
            h.addWidget(i)
        else:
            h.addLayout(i)
    if stretch:
        h.addStretch()
    return h


def clear(layout):
    while layout.count():
        it = layout.takeAt(0)
        if it.widget():
            it.widget().hide()
            it.widget().deleteLater()
        elif it.layout():
            clear(it.layout())


def open_url(url):
    QDesktopServices.openUrl(QUrl(url))


def scroll(widget):
    s = QScrollArea()
    s.setWidgetResizable(True)
    s.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    s.setWidget(widget)
    return s


def animate(owner, ms, fn, start=0.0, end=1.0, curve=QEasingCurve.Type.OutCubic, done=None):
    """Run fn(value) from start to end; jumps to the end when interface animations are off."""
    if not MOTION['on']:
        fn(end)
        if done:
            done()
        return None
    a = QVariantAnimation(owner)
    a.setDuration(ms)
    a.setEasingCurve(curve)
    a.setStartValue(float(start)); a.setEndValue(float(end))
    a.valueChanged.connect(fn)
    if done:
        a.finished.connect(done)
    a.start(QVariantAnimation.DeletionPolicy.KeepWhenStopped)
    return a


def rise(owner, layout, by=14):
    """The parts of a page come up one after the other."""
    if not MOTION['on'] or MOTION['light']:
        return

    def start():
        layout.activate()
        parts = [w for w in (layout.itemAt(i).widget() for i in range(layout.count())) if w and w.isVisible()]
        homes, total = [(w, w.pos()) for w in parts], 240 + 35 * len(parts)

        def tick(v):
            for i, (w, p) in enumerate(homes):
                t = max(0, min(1, (v * total - 35 * i) / 240))
                w.move(p.x(), p.y() + round(by * (1 - t) ** 3))

        def done():                 # wherever the window was resized meanwhile
            layout.invalidate(); layout.activate()
        owner.rising = animate(owner, total, tick, curve=QEasingCurve.Type.Linear, done=done)
    later(owner, 0, start)


class Marker(QWidget):
    """The line at the chosen button of a group; it glides to the next one."""
    def __init__(self, group, below=False):
        super().__init__()
        self.group, self.below, self.a, self.on = group, below, None, True
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.hide()
        for b in group.buttons():
            b.installEventFilter(self)
        group.buttonToggled.connect(lambda _, on: on and self.place(True))

    def goal(self):
        b = self.group.checkedButton()
        g = b.geometry()
        return QRect(g.x(), g.bottom() - 1, g.width() - 16, 2) if self.below else QRect(g.x(), g.y(), 3, g.height())      # tabs have a margin of 16

    def show_on(self, on):
        self.on = on
        self.place()

    def place(self, glide=False):
        b = self.group.checkedButton()
        if not b or not b.parentWidget() or not self.on:
            return self.hide()
        if self.parent() is not b.parentWidget():
            self.setParent(b.parentWidget())
            glide = False
        if self.a:
            self.a.stop()
            self.a = None
        old, new = self.geometry(), self.goal()
        glide = glide and self.isVisible()
        self.show(); self.raise_()
        if glide:
            mix = lambda x, y, v: round(x + (y - x) * v)
            self.a = animate(self, 200, lambda v: self.setGeometry(*(mix(x, y, v) for x, y in zip(old.getRect(), new.getRect()))))
        else:
            self.setGeometry(new)

    def eventFilter(self, b, e):
        if e.type() in (QEvent.Type.Show, QEvent.Type.Move, QEvent.Type.Resize) and b.isChecked():
            later(self, 0, self.settle)
        return False

    def settle(self):
        """The buttons have been laid out anew."""
        if not self.a or self.a.state() != QVariantAnimation.State.Running:
            self.place()

    def paintEvent(self, _):
        QPainter(self).fillRect(self.rect(), QColor(T['accent']))


class Veil(QWidget):
    """Picture of the previous page that fades out above the new one."""
    def __init__(self, parent, pixmap, ms=170, slide=14):
        super().__init__(parent)
        self.pm, self.v, self.slide = pixmap, 0.0, slide
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setGeometry(parent.rect())
        self.show(); self.raise_()
        self.a = animate(self, ms, self.tick, done=self.deleteLater)

    def tick(self, v):
        self.v = v
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setOpacity(1 - self.v)
        p.drawPixmap(QPointF(-self.slide * self.v, 0), self.pm)


class Progress(QWidget):
    """Plain progress bar."""
    def __init__(self, height=6):
        super().__init__()
        self.v, self.shown, self.a = 0.0, 0.0, None
        self.setFixedHeight(height)

    def set(self, v):
        self.v = max(0.0, min(1.0, v))
        if self.a:
            self.a.stop()
            self.a = None
        if self.isVisible() and self.v > self.shown:
            self.a = animate(self, 420, self.tick, self.shown, self.v)
        else:
            self.tick(self.v)

    def tick(self, v):
        self.shown = v
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        h, w = self.height(), self.width() * self.shown
        p.setBrush(QColor(T['line'])); p.drawRoundedRect(QRectF(self.rect()), h / 2, h / 2)
        if w > 0:
            p.setBrush(QColor(T['accent'])); p.drawRoundedRect(QRectF(0, 0, max(w, h), h), h / 2, h / 2)


def tick(done=1, total=1):
    """Check mark: green when all is learned, grey when a part is. An empty icon keeps the names in line."""
    pm = QPixmap(48, 48)
    pm.fill(Qt.GlobalColor.transparent)
    if done:
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor(T['good' if done >= total else 'muted']), 7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.drawPolyline([QPointF(9, 26), QPointF(20, 37), QPointF(39, 12)])
        p.end()
    return QIcon(pm)


def logo(size, ratio=1.0):
    """The knight of Ouverture in the accent of the theme."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons', 'logo.svg')) as f:
        svg = f.read().replace('#ffffff', '#fffffe').replace('#26507f', T['fill']).replace('#fffffe', T['on'])
    pm = QPixmap(round(size * ratio), round(size * ratio))
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(svg.encode()).render(p, QRectF(pm.rect()))
    p.end()
    pm.setDevicePixelRatio(ratio)
    return pm


class Week(QWidget):
    """Points of the last seven days as columns."""
    def __init__(self):
        super().__init__()
        self.data, self.goal, self.grow = [], 40, 1.0
        self.setFixedHeight(112)
        self.setMinimumWidth(230)

    def showEvent(self, e):
        super().showEvent(e)
        self.a = animate(self, 380, self.tick)

    def tick(self, v):
        self.grow = v
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        n = len(self.data) or 1
        w, h = min(52, self.width() / n), self.height() - 36
        top = max([self.goal] + [v for _, v in self.data]) or 1
        y = 16 + h - h * self.goal / top
        f = QFont(self.font()); f.setPixelSize(11); p.setFont(f)
        for i, (d, v) in enumerate(self.data):
            bh = h * v / top * self.grow
            c = QColor(T['accent']); c.setAlpha(255 if v >= self.goal else 130)
            p.fillRect(QRectF(i * w + 6, 16 + h - bh, w - 12, bh), c)
            p.fillRect(QRectF(i * w + 6, 16 + h, w - 12, 1), QColor(T['line']))
            p.setPen(QColor(T['muted']))
            p.drawText(QRectF(i * w, 18 + h, w, 16), Qt.AlignmentFlag.AlignCenter, d)
            if v:
                p.drawText(QRectF(i * w, h - bh, w, 15), Qt.AlignmentFlag.AlignCenter, str(v))
        p.setPen(QColor(T['muted']))
        p.drawLine(0, int(y), int(w * n), int(y))


class WdlDelegate(QStyledItemDelegate):
    """Bar with White wins / draws / Black wins."""
    def paint(self, p, opt, idx):
        super().paint(p, opt, idx)
        d = idx.data(Qt.ItemDataRole.UserRole)
        if not d or not sum(d):
            return
        r = QRectF(opt.rect).adjusted(4, opt.rect.height() / 2 - 8, -8, -(opt.rect.height() / 2 - 8))
        x, tot = r.left(), sum(d)
        f = QFont(opt.font); f.setPixelSize(10); p.save(); p.setFont(f)
        for v, bg, fg in zip(d, ('#f3f3ee', '#a3aaa8', '#3a4144'), ('#3a4144', '#1c2120', '#f3f3ee')):
            w = r.width() * v / tot
            q = QRectF(x, r.top(), w, r.height())
            p.fillRect(q, QColor(bg))
            if w > 26:
                p.setPen(QColor(fg))
                p.drawText(q, Qt.AlignmentFlag.AlignCenter, f'{100 * v / tot:.0f}')
            x += w
        p.setPen(QColor(T['line'])); p.setBrush(Qt.BrushStyle.NoBrush); p.drawRect(r)
        p.restore()

    def sizeHint(self, opt, idx):
        return QSize(120, 28)


class MoveList(QTextBrowser):
    """Moves with rating marks; a click jumps to the position."""
    jump = pyqtSignal(int)
    cur = 0

    def __init__(self):
        super().__init__()
        self.setOpenLinks(False)
        self.count = self.odd = 0
        self.viewport().setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName('Moves')
        self.document().documentLayout().documentSizeChanged.connect(lambda _: self.hug())

    def hug(self):
        """No taller than its moves, and away while there are none."""
        self.setMaximumHeight(max(44, round(self.document().size().height()) + 16))
        self.setVisible(not self.document().isEmpty())

    def show_moves(self, sans, marks=None, cur=0, start=0):
        """cur = number of moves played, start = ply of the first move."""
        marks = marks or {}
        self.count, self.odd = len(sans), start % 2
        rows, no = [], f"width='34' style='color:{T['muted']}'"
        for i, s in enumerate(sans):
            ply, k, g, on = start + i, marks.get(i), '', i + 1 == cur
            if k and k not in ('book', 'forced', 'good', 'excellent'):
                g = f"&nbsp;<span style='color:{KINDS[k][2]};font-weight:700'>{KINDS[k][1]}</span>"
            if ply % 2 == 0 or not i:
                rows.append([f"<td {no}>{ply // 2 + 1}.</td>"] + ["<td width='45%'>…</td>"] * (ply % 2))
            ground = f" bgcolor='{style.solid(T['soft'])}'" if on else ''
            rows[-1].append(f"<td width='45%'{ground}><a name='m{i + 1}' href='#{i + 1}' style='color:{T['ink']};text-decoration:none;font-weight:{700 if on else 600}'>{names.san(s)}{g}</a></td>")
        band = f" bgcolor='{style.solid(T['well'])}'"
        body = ''.join(f"<tr{band if n % 2 else ''}>{''.join(r)}{'<td></td>' if len(r) < 3 else ''}</tr>" for n, r in enumerate(rows))
        self.setHtml(f"<table width='100%' cellspacing='0' cellpadding='4'>{body}</table>" if rows else '')
        self.hug()
        self.cur = cur
        self.follow()

    def mouseReleaseEvent(self, e):
        """The whole cell counts, not only its letters."""
        c = self.cursorForPosition(e.position().toPoint())
        t = c.currentTable()
        if t and e.button() == Qt.MouseButton.LeftButton:
            cell = t.cellAt(c)
            i = 2 * cell.row() + cell.column() - self.odd
            if cell.column() and 0 < i <= self.count:
                self.jump.emit(i)

    def mouseMoveEvent(self, _):
        pass                    # keeps the hand, selects nothing

    def follow(self):
        """Keep the move that is on the board in sight."""
        if self.cur:
            self.scrollToAnchor(f'm{self.cur}')

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.follow()


class Mood:
    """How angry the coach is, 0 to 5. Every mistake makes it worse, three right moves calm it by one step.
    Each course, puzzle theme and kind of game has a mood of its own."""
    level = calm = streak = 0
    news = ''                   # what the coach has not reacted to yet: a movement of the horse
    place, others = None, {}

    @classmethod
    def enter(cls, place):
        if place != cls.place:
            cls.others[cls.place] = cls.level, cls.calm, cls.streak
            cls.level, cls.calm, cls.streak = cls.others.get(place, (0, 0, 0))
            cls.place, cls.news = place, ''

    @classmethod
    def judge(cls, ok):
        cls.streak = cls.streak + 1 if ok else 0
        if ok:
            cls.calm += 1
            cls.news = 'proud' if cls.streak % 5 == 0 else 'nod'
            if cls.calm >= 3:
                cls.calm, cls.level = 0, max(0, cls.level - 1)
        else:
            cls.calm, cls.level, cls.news = 0, min(5, cls.level + 1), 'angry'

    @classmethod
    def face(cls):
        return 6 if cls.streak >= 5 and not cls.level else cls.level        # 6: proud

    @classmethod
    def rate(cls, kind):
        """The same for a rated move; an inaccuracy changes nothing."""
        if kind != 'inaccuracy':
            cls.judge(kind not in ('miss', 'mistake', 'blunder'))


PRAISE = ('Right', 'Nice', 'Well played', 'Strong', 'Superb', 'Unstoppable')


def praise():
    return PRAISE[max(0, min(len(PRAISE), Mood.streak) - 1)]


class Avatar(QWidget):
    """The coach: a chess knight that breathes, blinks, speaks and reacts to the moves."""
    MOODS = 'Friendly', 'Sceptical', 'Annoyed', 'Angry', 'Furious', 'On fire', 'Proud'

    def __init__(self, size=112, stage=True):
        super().__init__()
        self.mood, self.act_, self.since, self.words, self.rage, self.seen = Mood.face(), '', 0, 0, 0, False
        self.blink = self.twitch = self.look = time.monotonic() + 2       # when each of them happens next
        self.k, self.stage = size, stage
        self.setFixedSize(size + 8, round(size * horse.BOX[3] / horse.BOX[2]) + 12)
        self.setAccessibleName('Coach')
        self.setToolTip(self.MOODS[self.mood])
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.tick)

    def react(self, thinking=False, letters=0):
        """Put on the face for the mood, answer the last move and speak."""
        self.mood = Mood.face()
        self.setToolTip(self.MOODS[self.mood])
        now = time.monotonic()
        news, Mood.news = Mood.news, ''
        if news == 'angry':
            self.rage = Mood.level
            if self.isVisible():
                sound.snort(Mood.level)
        if news or thinking:
            self.act(news or 'think')
        self.since_words, self.words = now, min(2.6, letters * .013)
        self.wake()

    def act(self, name):
        self.act_, self.since = name, time.monotonic()
        if name == 'win':
            self.mood = 6
        self.wake()

    def wake(self):
        """Fluent while something happens, slower while the horse only breathes, still when nobody can see it."""
        if not MOTION['on'] or not self.isVisible():
            self.clock.stop()
        else:
            now = time.monotonic()
            busy = self.act_ or now - getattr(self, 'since_words', 0) < self.words or self.mood >= 4 or now < self.twitch < now + .25
            if MOTION['light']:         # nothing moves without a reason; a blink now and then
                self.clock.start(40 if busy and (self.act_ or self.mood < 4) else 150)
            else:
                self.clock.start(16 if busy else 50)
        self.update()

    def showEvent(self, e):
        super().showEvent(e)
        if not self.seen:
            self.seen = True
            if not self.act_:
                self.act('hello')
        self.wake()

    def hideEvent(self, e):
        super().hideEvent(e)
        self.clock.stop()
        self.act_ = ''

    def mousePressEvent(self, _):
        self.act('poke')

    def tick(self):
        now = time.monotonic()
        if self.act_ and (now - self.since) * 1000 > horse.LAST[self.act_]:
            self.act_ = ''
        if now > self.blink + .14:
            self.blink = now + random.uniform(1.8, 5.5)
        if now > self.twitch + .5:
            self.twitch = now + random.uniform(4, 9)
        if now > self.look + 1.3:
            self.look = now + random.uniform(5, 11)
        if not self.isActiveWindow() and not self.act_ and self.clock.interval() != 200:
            self.clock.start(200)               # in the background the breath may be coarse
        elif self.isActiveWindow():
            return self.wake()
        self.update()

    def pose(self):
        if not MOTION['on']:
            return horse.pose(0)
        now = time.monotonic()
        if MOTION['light'] and not self.act_ and self.mood < 4 and now - getattr(self, 'since_words', 0) > self.words:
            return horse.pose(0, blink=0 < now - self.blink < .16)
        t = min(1, (now - self.since) * 1000 / horse.LAST[self.act_]) if self.act_ else 0
        w = now - getattr(self, 'since_words', 0)
        talk = abs(math.sin(w * 9.5) * math.sin(w * 3.7 + .8)) if w < self.words else 0
        after = lambda at, long: 0 < now - at < long
        return horse.pose(now, self.act_, t, talk, after(self.blink, .14), math.sin((now - self.twitch) * 25) if after(self.twitch, .5) else 0,
                          min(1, (now - self.look) * 6, (self.look + 1.3 - now) * 6) if after(self.look, 1.3) else 0, self.rage)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.stage:                  # a soft disc behind the horse
            d = self.k * .9
            c = QColor(T['hover' if T['base'] == 'transparent' else 'soft'])
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(c)
            p.drawEllipse(QRectF((self.width() - d) / 2, self.height() - d - 3, d, d))
        horse.paint(p, self.mood, self.pose(), 6, 11, self.k, QColor(T['accent']).name())


class Bubble(QFrame):
    """The speech bubble; its tip points at the horse's mouth."""
    TIP = 11

    def __init__(self):
        super().__init__()
        self.setObjectName('bubble')
        self.kind = None            # rating of the move, colours the edge

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width(), 0); p.scale(-1, 1)        # the tip is on the right
        r = min(16.0, float(T['r']) + 6)
        body, tip = QPainterPath(), QPainterPath()
        body.addRoundedRect(QRectF(self.TIP + .5, .5, self.width() - self.TIP - 1, self.height() - 1), r, r)
        y = min(74.0, self.height() / 2 + 6)
        tip.moveTo(self.TIP + 2, y - 9)
        tip.quadTo(self.TIP - 3, y - 1, .8, y + 3)
        tip.quadTo(self.TIP - 2, y + 6, self.TIP + 2, y + 6)
        tip.closeSubpath()
        shape = body.united(tip)
        edge = QColor(T.get('rim', T['line']))
        p.setPen(QPen(QColor(KINDS[self.kind][2]) if self.kind else edge, 1.4 if self.kind else 1))
        p.setBrush(QColor(T['well']))
        p.drawPath(shape)
        if self.kind:                   # a stripe in the colour of the rating on the side away from the horse
            p.setClipPath(shape)
            p.fillRect(QRectF(self.width() - 5, 0, 5, self.height()), QColor(KINDS[self.kind][2]))


class CoachPanel(QWidget):
    """What the coach says: rating badge, headline and text in a speech bubble. Principles are links."""
    principle = pyqtSignal(str)

    def __init__(self, app=None, limit=330):
        super().__init__()
        self.app, self.limit = app, limit
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(2)
        h = QHBoxLayout()
        h.setSpacing(2)
        outer.addLayout(h)
        self.avatar = Avatar()
        self.bubble = Bubble()
        v = QVBoxLayout(self.bubble)
        v.setContentsMargins(17, 11, Bubble.TIP + 11, 11)
        v.setSpacing(4)
        v.addStretch()
        self.icon, self.head = QLabel(), label('', 'h2')
        t = QHBoxLayout()
        t.setSpacing(8)
        self.run = label('', 'run', False)
        self.run.hide()
        t.addWidget(self.icon); t.addWidget(self.head, 1); t.addWidget(self.run, 0, Qt.AlignmentFlag.AlignTop)
        v.addLayout(t)
        self.body = QTextBrowser()
        self.body.setOpenLinks(False)
        self.body.setFrameShape(QFrame.Shape.NoFrame)
        self.body.setStyleSheet('QTextBrowser { border: none; padding: 0; background: transparent; }')
        self.body.document().setDocumentMargin(0)
        self.body.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.body.setAccessibleName('Coach')
        self.body.anchorClicked.connect(lambda u: self.principle.emit(u.toString()))
        self.body.installEventFilter(self)
        v.addWidget(self.body)
        v.addStretch()
        self.said = QWidget(objectName='said')      # below the bubble, where there is room for them side by side
        self.answers = Flow(gap=6)
        self.answers.setContentsMargins(0, 4, 0, 2)
        self.said.setLayout(self.answers)
        self.said.hide()
        self.asks = []
        outer.addWidget(self.said)
        h.addWidget(self.bubble, 1)
        h.addWidget(self.avatar, 0, Qt.AlignmentFlag.AlignTop)
        if app:
            self.principle.connect(app.show_principle)
        self.kind, self.sections, self.fade = None, [], None

    def eventFilter(self, o, e):
        if e.type() == QEvent.Type.Resize:
            self.fit()
        return False

    def fit(self):
        d = self.body.document()
        d.setTextWidth(self.body.viewport().width())
        want = min(self.limit, int(d.size().height()) + 2)
        if self.body.height() != want:
            self.body.setFixedHeight(want)

    def text(self):
        return self.body.toPlainText()

    def show_kind(self, kind, head, text=''):
        self.show_lesson(kind, head, [('', text, None)] if text else [])

    def show_lesson(self, kind, head, sections, asks=()):
        """asks: what the learner can say, as (question, answer, principle key)"""
        self.kind, self.sections = kind, list(sections)
        self.bubble.kind = kind
        self.bubble.update()
        self.offer(asks)
        self.icon.setVisible(bool(kind))
        if kind:
            self.icon.setPixmap(mark_pixmap(kind, 22))
        self.head.setText(head)
        self.head.setVisible(bool(head))
        self.run.setText(f'{Mood.streak} in a row')
        self.run.setVisible(Mood.streak >= 3)
        self.fill()
        self.avatar.react(head == 'Hint', sum(len(x[1] or '') for x in self.sections) + len(head or ''))
        self.pop()

    def pop(self):
        """New words appear softly."""
        if not MOTION['on'] or MOTION['light'] or not self.isVisible():
            return
        if self.fade:
            self.fade.stop()
        e = QGraphicsOpacityEffect(self.bubble)
        self.bubble.setGraphicsEffect(e)
        self.fade = animate(self, 200, lambda v: self.bubble.graphicsEffect() is e and e.setOpacity(v), .25, done=lambda: self.bubble.graphicsEffect() is e and self.bubble.setGraphicsEffect(None))

    def offer(self, asks):
        """Buttons with the learner's side of the conversation."""
        self.asks = list(asks)
        while self.answers.count():
            w = self.answers.takeAt(0).widget()
            w.hide(); w.deleteLater()
        for a in self.asks:
            b = button(a[0], lambda a=a: self.reply(a))
            b.setProperty('role', 'ask')
            b.setFocusPolicy(Qt.FocusPolicy.TabFocus)
            self.answers.addWidget(b)
        self.said.setVisible(bool(self.asks))

    def reply(self, ask):
        """The learner says something, the horse answers."""
        if ask not in self.asks:
            return
        self.offer([a for a in self.asks if a is not ask])
        self.sections.append(('you', ask[0], None))
        self.fill()
        self.down()
        turn = self.sections

        def answer():
            if self.sections is not turn:       # the lesson has gone on
                return
            if ask[0] == SORRY:
                Mood.level = max(0, Mood.level - 1)
            self.add('', *ask[1:])
            if ask[0] in (SORRY, THANKS):
                self.avatar.act('nod')
            self.down()
        QTimer.singleShot(420 if MOTION['on'] else 0, answer)

    def down(self):
        self.body.verticalScrollBar().setValue(self.body.verticalScrollBar().maximum())

    def add(self, *section, asks=()):
        self.sections.append(section)
        if asks:
            new = [a[0] for a in asks]
            self.offer([a for a in self.asks if a[0] not in new and not a[0].startswith(('What will ', 'How do I repair'))] + list(asks))
        self.fill()
        self.avatar.react(letters=len(section[1] or ''))

    def fill(self):
        from .principles import BY_KEY
        out = []
        for h, t, k in self.sections:
            if not t:
                continue
            t = loosen(t)
            t = html.escape(t).replace('\n', '<br>').replace('…', '…\u2060')
            if k in BY_KEY:
                t += f" <a href='{k}' style='color:{T['accent']};text-decoration:none'>{html.escape(BY_KEY[k][3])}&nbsp;›</a>"
            if h == 'you':
                out.append(f"<p align='right' style='margin:4px 0 6px 40px;color:{T['accent']};font-weight:600'>{t}</p>")
                continue
            out.append("<p style='margin:0 0 6px 0'>" + (f"<b>{html.escape(h)}:</b> " if h else '') + t + '</p>')
        self.body.setHtml(''.join(out))
        self.body.setVisible(bool(out))
        self.fit()


class Grip(QWidget):
    """The strip between board and column: drag it to resize the board, double click for the full size."""
    def __init__(self, table):
        super().__init__(table)
        self.table, self.hot = table, False
        self.setCursor(Qt.CursorShape.SplitHCursor)
        self.setToolTip('Drag to resize the board, double click for full size')

    def enterEvent(self, _):
        self.hot = True; self.update()

    def leaveEvent(self, _):
        self.hot = False; self.update()

    def mousePressEvent(self, e):
        e.accept()

    def mouseMoveEvent(self, e):
        self.table.drag(self.mapTo(self.table, e.position().toPoint()).x())

    def mouseReleaseEvent(self, _):
        self.table.keep()

    def mouseDoubleClickEvent(self, _):
        self.table.size = 100
        self.table.place(); self.table.keep()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(T['accent' if self.hot else 'muted']))
        p.setOpacity(1 if self.hot else .45)
        h = min(56, self.height() // 4)
        p.drawRoundedRect(QRectF(self.width() / 2 - 2, (self.height() - h) / 2, 4, h), 2, 2)


class Table(QWidget):
    """Evaluation bar, board and column side by side in the middle of the window. The learner sets the size of the board."""
    STRIP, LEAST = 24, 320
    full = False            # the panel takes the whole height of the window, not that of the board

    def __init__(self, app, bar, view, column):
        super().__init__()
        self.app, self.bar, self.view, self.column, self.size = app, bar, view, column, app.store.get('boardsize')
        for w in (bar, view, column):
            w.setParent(self)
        self.grip, self.strips = Grip(self), []

    def minimumSizeHint(self):
        return QSize(self.LEAST * 2 + 60, max(self.LEAST, self.column.minimumSizeHint().height()))

    def sizeHint(self):
        return QSize(1000, max(620, self.column.minimumSizeHint().height()))

    def event(self, e):
        if e.type() == QEvent.Type.LayoutRequest:
            self.updateGeometry()
            self.place()
        return super().event(e)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.place()

    def measure(self, size):
        """Left edge, width of the bar, side of the board, width of the column."""
        W, e = self.width(), 0 if self.bar.isHidden() else self.bar.width() + 8
        room = W - e - self.STRIP
        most = max(self.LEAST, min(self.height() - self.extra(), room - max(self.LEAST, min(round(392 * max(1, style.SCALE)), room - self.LEAST))))
        s = max(self.LEAST, round(most * size / 100)) // 8 * 8
        c = min(520, room - s)
        return (room - s - c) // 2, e, s, c

    def extra(self):
        return round(Strip.HIGH * max(1, style.SCALE)) * 2 if self.strips else 0

    def players(self, white, black):
        """A strip for each player, over and under the board. white, black: (name, small text)"""
        for s in self.strips:
            s.hide(); s.deleteLater()
        low = not self.view.flip            # who sits at the lower edge: White unless the board is turned
        self.strips = [Strip(self, w, *(white if w else black)) for w in (not low, low)]
        for s in self.strips:
            s.show()
        self.view.seen = lambda b: [s.look(b) for s in self.strips]
        self.place()

    def turned(self):
        self.strips.reverse()
        self.place()

    def place(self):
        x, e, s, c = self.measure(self.size)
        d = self.extra() // 2
        for w, y in zip(self.strips, (0, d + s)):
            w.setGeometry(x, y, e + s, d)
        self.bar.setGeometry(x, d, self.bar.width(), s)
        self.view.setGeometry(x + e, d, s, s)
        self.grip.setGeometry(x + e + s, d, self.STRIP, s)
        self.column.setGeometry(x + e + s + self.STRIP, 0, c, self.height() if self.full else min(self.height(), max(s + 2 * d, 620)))

    def drag(self, at):
        """The size with which the grip comes closest to the pointer."""
        def off(size):
            x, e, s, _ = self.measure(size)
            return abs(x + e + s + self.STRIP / 2 - at)
        self.size = min(range(40, 101), key=lambda n: (off(n), -n))
        self.place()

    def grow(self, step):
        self.size = max(40, min(100, round(self.size / 10) * 10 + step))
        self.place(); self.keep()

    def keep(self):
        self.app.store.set('boardsize', self.size)


class BoardScreen(QWidget):
    """Frame of all board screens: header, board on the left, column on the right."""
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.back_to = None
        v = QVBoxLayout(self)
        v.setContentsMargins(20, 16, 20, 16)
        v.setSpacing(0)
        self.title = Title()
        out = Tool('', 'back', self.leave, 'Back')
        out.setProperty('role', 'step'); out.setFixedSize(34, 30)
        self.head = row(out, spacing=8, stretch=False)
        self.head.addWidget(self.title, 1)
        self.progress = Progress(8)
        self.bar, self.view, self.column = EvalBar(), Board(), QFrame(objectName='pane')
        self.bar.ref = self.view
        c = QVBoxLayout(self.column)        # the panel: title, what the coach says and the moves, buttons
        c.setContentsMargins(1, 1, 1, 1); c.setSpacing(0)
        top, body, self.deck = QVBoxLayout(), QWidget(objectName='plain'), QFrame(objectName='deck')
        top.setContentsMargins(12, 10, 12, 8); top.setSpacing(10)
        top.addLayout(self.head); top.addWidget(self.progress)
        area = scroll(body)              # scrolls only where the window is too low for everything
        area.setObjectName('plain'); area.viewport().setObjectName('plain'); area.setMinimumHeight(150); area.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        c.addLayout(top); c.addWidget(area, 1); c.addWidget(self.deck)
        self.side = QVBoxLayout(body)
        self.side.setContentsMargins(12, 4, 12, 12)
        self.side.setSpacing(9)
        self.keys = QVBoxLayout(self.deck)
        self.keys.setContentsMargins(12, 11, 12, 12); self.keys.setSpacing(8)
        self.desk = Table(app, self.bar, self.view, self.column)
        v.addWidget(self.desk, 1)
        for text, step, tip in (('−', -10, 'Smaller board (Ctrl and −)'), ('+', 10, 'Larger board (Ctrl and +)')):
            b = button(text, lambda d=step: self.desk.grow(d), 'step', tip)
            b.setFixedSize(30, 28); b.setAccessibleName(tip.split(' (')[0]); b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.head.addWidget(b)
        for keys, d in (('Ctrl++', 10), ('Ctrl+=', 10), ('Ctrl+-', -10)):
            QShortcut(QKeySequence(keys), self, activated=lambda d=d: self.desk.grow(d))
        self.view.moved.connect(self.on_move)
        self.result = self.past = None
        self.ret = button('Back to your move', lambda: self.look(None), 'primary')
        self.ret.hide()
        for keys, fn in (('F', self.turn_board), ('Escape', self.escape)):
            QShortcut(QKeySequence(keys), self, activated=fn)

    def buttons(self, main, *rows):
        """The buttons at the foot of the panel: the next step, and under it rows of tools."""
        for r in ([[main, self.ret]] if main else []) + list(rows):
            for b in r:
                b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                b.installEventFilter(self)
            self.keys.addLayout(row(*r, stretch=False))

    def eventFilter(self, o, e):
        if e.type() in (QEvent.Type.ShowToParent, QEvent.Type.HideToParent):        # no foot without buttons
            self.deck.setHidden(all(b.isHidden() for b in self.deck.findChildren(QPushButton)))
        return False

    # --- the moves so far
    def trail(self, board):
        """List the moves of a board. A click on one shows the position after it, the last one leads back."""
        self.past, self.now, b = None, board.copy(), board.root()
        self.ret.hide()
        self.sans, self.first = [], b.ply()
        for m in self.now.move_stack:
            self.sans.append(b.san(m))
            b.push(m)
        self.cur = len(self.sans)
        self.list.show_moves(self.sans, cur=self.cur, start=self.first)

    def look(self, i):
        """Show the position after i moves; None: back to where the learner is."""
        v, n = self.view, len(self.sans)
        i = n if i is None else i
        if not 0 <= i <= n or i == self.cur or not (self.past or v.free or not self.next.isHidden()):       # not while the pieces are moving
            return
        self.cur = i
        if i == n:
            (b, last, badge, arrows, free, more), self.past = self.past, None
            v.show_board(b, last)
            v.set_badge(*badge or (0, None)); v.set_arrows(arrows)
            v.free = free
            self.ret.hide(); self.next.setVisible(more)
        else:
            self.past = self.past or (v.board, v.last, v.badge, v.arrows, v.free, not self.next.isHidden())
            b = self.now.root()
            for m in self.now.move_stack[:i]:
                b.push(m)
            v.free = False
            v.set_arrows([])
            v.show_board(b, b.peek() if i else None)
            self.next.hide(); self.ret.show()
        self.list.show_moves(self.sans, cur=i, start=self.first)

    def stamp(self, sq, kind):
        """A rating that arrives while the learner looks at an earlier position waits for their return."""
        if self.past:
            self.past = (*self.past[:2], (sq, kind), *self.past[3:])
        else:
            self.view.set_badge(sq, kind)

    def walk(self):
        """The list of moves and the arrow keys lead through the moves so far."""
        self.list.jump.connect(self.look)
        for k, d in (('Left', -1), ('Right', 1)):
            QShortcut(QKeySequence(k), self, activated=lambda d=d: self.look(self.cur + d))

    @property
    def engine(self):
        return self.app.engine

    @property
    def detail(self):
        return self.app.store.get('coach')

    def leave(self):
        self.engine.cancel(self)
        self.close_result()
        self.app.back(self.back_to)

    def escape(self):
        self.close_result() if self.result else self.leave()

    def show_result(self, wait=0, **what):
        """The closing screen of a game or an opening, see Result. wait: milliseconds in which the last position can be seen"""
        self.close_result()
        self.due = turn = object()

        def go():
            if self.due is turn and self.isVisible():
                self.result = Result(self, **what)
        later(self, wait, go) if wait and MOTION['on'] else go()

    def close_result(self):
        self.due = None
        if self.result:
            r, self.result = self.result, None
            r.hide(); r.deleteLater()
            self.setFocus()

    def hideEvent(self, e):
        super().hideEvent(e)
        self.close_result()

    def set_title(self, title):
        """The title also says where the learner is: the coach keeps a mood for each place."""
        self.title.setText(title)
        self.place = type(self).__name__, title
        Mood.enter(self.place)

    def give_hint(self, at, board, move):
        """Help in two steps: words and the piece, then the move. at: tells one position from the next"""
        from . import coach
        step = self.hinted[1] + 1 if self.hinted and self.hinted[0] == at else 1
        self.hinted = at, step
        sound.play('hint')
        if step == 1:
            self.verdict.show_kind(None, 'Hint', coach.hint(board, move))
        self.view.set_arrows([(move.from_square, move.from_square if step == 1 else move.to_square, style.HINT)])
        self.hint.setText('Show the move')
        self.hint.setEnabled(step < 2)

    def no_hint(self):
        self.hinted = None
        self.hint.setText('Hint'); self.hint.setEnabled(True)

    def turn_board(self):
        self.view.flip = not self.view.flip
        self.bar.flip = self.view.flip
        self.desk.turned()
        self.view.update()
        self.bar.update()

    def set_flip(self, flip):
        self.view.flip = self.bar.flip = flip
        self.bar.update()

    def on_move(self, move):
        pass

    def resume(self):
        """Back from a detour to the principles: restart what was waiting."""

    def apply_settings(self):
        g = self.app.store.get
        self.view.speed, self.view.coords, self.view.dots = g('speed'), g('coords'), g('dots')
        self.bar.smooth = bool(g('speed'))
        self.bar.setVisible(bool(g('evalbar')))
        self.desk.size = g('boardsize')
        self.desk.place()
        self.view.update()


class Ring(QWidget):
    """A share as a ring that fills up, with the number inside."""
    def __init__(self, percent, word, size=104):
        super().__init__()
        self.percent, self.word, self.v = percent, word, 0.0
        self.setFixedSize(round(size * style.SCALE), round(size * style.SCALE))
        self.setAccessibleName(f'{word} {percent} %')
        self.a = animate(self, 900, self.tick)

    def tick(self, v):
        self.v = v
        self.update()

    def paintEvent(self, _):
        p, A = QPainter(self), Qt.AlignmentFlag
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(6, 6, -6, -6)
        p.setPen(QPen(QColor(T['line']), 9)); p.drawEllipse(r)
        x = self.percent * self.v
        p.setPen(QPen(QColor(T['good'] if self.percent >= 75 else '#d9a531' if self.percent >= 50 else T['bad']), 9, cap=Qt.PenCapStyle.RoundCap))
        p.drawArc(r, 90 * 16, -round(x * 3.6 * 16))
        f = QFont(self.font()); f.setPixelSize(round(24 * style.SCALE)); f.setBold(True); p.setFont(f)
        p.setPen(QColor(T['ink'])); p.drawText(r.adjusted(0, -10 * style.SCALE, 0, -10 * style.SCALE), A.AlignCenter, f'{x:.0f} %')
        f.setPixelSize(round(12 * style.SCALE)); f.setBold(False); p.setFont(f)
        p.setPen(QColor(T['muted'])); p.drawText(r.adjusted(0, 26 * style.SCALE, 0, 26 * style.SCALE), A.AlignCenter, self.word)


class Sheet(QFrame):
    """The box in the middle of the closing screen."""
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = min(22.0, float(T['r']) + 8)
        p.setPen(QPen(QColor(T['line']), 1)); p.setBrush(QColor(T['pop']))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(.5, .5, -.5, -.5), r, r)


class Result(QWidget):
    """The closing screen: the coach, what was reached, and what comes next. It lies over the board screen; what is below it stands still."""
    LONG = 2.9              # seconds of confetti
    SHADE = QColor(8, 12, 16, 130)

    def __init__(self, screen, head, text='', mood='win', accuracy=None, counts=(), note='', points=0, buttons=()):
        """mood: win, draw or loss. counts: [(kind, number)]. buttons: [(text, function)], the first one is the main one"""
        super().__init__(screen, objectName='plain')
        self.screen, self.mood = screen, mood
        self.setGeometry(screen.rect())
        root = screen.app.root          # a picture of the screen, a little darker: so the board need not be painted again for each frame
        self.pm = root.grab(QRect(screen.mapTo(root, QPoint(0, 0)), screen.size()))
        q = QPainter(self.pm)
        q.fillRect(self.rect(), self.SHADE)
        q.end()
        self.setAccessibleName(head)
        v = QVBoxLayout(self)
        v.setContentsMargins(16, 12, 16, 12)
        self.sheet = Sheet(objectName='sheet')
        v.addWidget(self.sheet, 0, Qt.AlignmentFlag.AlignCenter)
        w = QVBoxLayout(self.sheet)
        w.setContentsMargins(34, 18, 34, 24); w.setSpacing(8)
        mid = Qt.AlignmentFlag.AlignHCenter
        self.avatar = Avatar(150 if screen.height() > 640 * style.SCALE else 104)
        self.avatar.mood = {'win': 6, 'draw': 0, 'loss': 1}[mood]
        w.addWidget(self.avatar, 0, mid)

        def line(t, role):
            l = label(t, role)
            l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            w.addWidget(l)
        line(head, 'win')
        if text:
            line(text, 'muted')
        if accuracy is not None or counts:
            h = QHBoxLayout()
            h.setSpacing(26); h.addStretch()
            if accuracy is not None:
                h.addWidget(Ring(accuracy, 'accuracy'))
            g = QGridLayout()
            g.setHorizontalSpacing(8); g.setVerticalSpacing(5)
            rows = 4 if len(counts) > 4 else 5
            for i, (k, n) in enumerate(counts):
                pic = QLabel(); pic.setPixmap(mark_pixmap(k, 18))
                for j, x in enumerate((pic, label(str(n), 'h3', False), label(KINDS[k][0], 'muted', False))):
                    g.addWidget(x, i % rows, i // rows * 4 + j)
            if len(counts) > rows:
                g.setColumnMinimumWidth(3, 12)
            g.setRowStretch(rows, 1)
            box = QVBoxLayout()
            box.addStretch(); box.addLayout(g); box.addStretch()
            h.addLayout(box); h.addStretch()
            w.addSpacing(4); w.addLayout(h); w.addSpacing(4)
        if note:
            line(note, None)
        if points:
            l = label(f'+{points} points', 'run', False)
            w.addWidget(l, 0, mid)
        w.addSpacing(8)
        h = QHBoxLayout()
        h.setSpacing(8); h.addStretch()
        self.buttons = [button(t, lambda fn=fn: self.choose(fn), 'primary' if i == 0 else None) for i, (t, fn) in enumerate(buttons)]
        for b in self.buttons:
            h.addWidget(b)
        h.addStretch()
        w.addLayout(h)
        self.sheet.setFixedWidth(min(round(480 * max(1, style.SCALE)), screen.width() - 40))
        self.bits, self.t0 = [], time.monotonic()
        if mood == 'win' and MOTION['on']:
            colours = ['#e0a92e', '#4f9a94', '#c8553d', '#5b7fc7', '#8c6bb1', '#7fa650']
            R = random.Random()
            for i in range(28 if MOTION['light'] else 90):         # from both lower corners up and then down
                left = i % 2 == 0
                self.bits.append((left, R.uniform(.12, .62), R.uniform(.75, 1.35), R.uniform(0, .45), R.uniform(5, 10), R.uniform(-9, 9), colours[i % 6], R.random() < .3))
            self.clock = QTimer(self, interval=40 if MOTION['light'] else 16, timeout=self.fall)
            self.clock.start()
        self.show(); self.raise_()
        self.avatar.act({'win': 'win', 'draw': 'nod', 'loss': 'sad'}[mood])
        if self.buttons:
            self.buttons[0].setFocus()
        if MOTION['on']:
            home = self.sheet.pos
            later(self, 0, lambda: self.come(home()))

    def come(self, at):
        self.a = animate(self, 260, lambda v: self.sheet.move(at.x(), at.y() + round(26 * (1 - v))))

    def choose(self, fn):
        self.screen.close_result()
        if fn:
            fn()

    def fall(self):
        if time.monotonic() - self.t0 > self.LONG:
            self.clock.stop()
            self.bits = []
        self.update(QRegion(self.rect()) - QRegion(self.sheet.geometry()))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if e.oldSize().isValid() and e.oldSize() != e.size():
            self.pm = None

    def mousePressEvent(self, e):
        if not self.sheet.geometry().contains(e.position().toPoint()):
            self.screen.close_result()

    def paintEvent(self, _):
        p = QPainter(self)
        if self.pm:
            p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
            p.drawPixmap(0, 0, self.pm)
            p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        else:
            p.fillRect(self.rect(), QColor(T['bg']))
            p.fillRect(self.rect(), self.SHADE)
        if not self.bits:
            return
        p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setPen(Qt.PenStyle.NoPen)
        W, H, now = self.width(), self.height(), time.monotonic() - self.t0
        for left, side, up, wait, size, spin, colour, disc in self.bits:
            t = now - wait
            if t < 0:
                continue
            x = side * W * (1 - math.exp(-1.6 * t))
            y = H - up * H * 1.55 * t + H * .95 * t * t
            if y > H + 20:
                continue
            p.save()
            p.translate(x if left else W - x, y); p.rotate(t * spin * 40); p.scale(1, abs(math.cos(t * spin)) * .85 + .15)
            p.setOpacity(max(0, min(1, (self.LONG - now) * 2)))
            p.setBrush(QColor(colour))
            p.drawEllipse(QRectF(-size / 2, -size / 2, size, size)) if disc else p.drawRect(QRectF(-size / 2, -size / 3, size, size * .66))
            p.restore()


class Flow(QLayout):
    """Widgets side by side that go on in the next line when the window is narrow."""
    def __init__(self, *widgets, gap=8):
        super().__init__()
        self.items, self.gap = [], gap
        self.setContentsMargins(0, 0, 0, 0)
        for w in widgets:
            self.addWidget(w)

    def addItem(self, it):
        self.items.append(it)

    def count(self):
        return len(self.items)

    def itemAt(self, i):
        return self.items[i] if 0 <= i < len(self.items) else None

    def takeAt(self, i):
        return self.items.pop(i) if 0 <= i < len(self.items) else None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self.place(QRect(0, 0, w, 0), False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        return QSize(max((i.sizeHint().width() for i in self.items), default=0), max((i.sizeHint().height() for i in self.items), default=0))

    def setGeometry(self, r):
        super().setGeometry(r)
        self.place(r, True)

    def place(self, r, move):
        x, y, line = r.x(), r.y(), 0
        for it in self.items:
            s = it.sizeHint()
            if x > r.x() and x + s.width() > r.right() + 1:
                x, y, line = r.x(), y + line + self.gap, 0
            if move:
                it.setGeometry(QRect(QPoint(x, y), s))
            x += s.width() + self.gap
            line = max(line, s.height())
        return y + line - r.y()


class Gallery(QWidget):
    """Cards with the position of an opening, in groups. Only what is on the screen is drawn."""
    opened = pyqtSignal(object)
    GAP, WIDE, PIC = 14, 290, 112        # between the cards, their least width, side of the picture
    edge, counted = 12, True            # room for the scroll bar, number of cards beside the headings

    def __init__(self):
        super().__init__(objectName='plain')
        self.groups, self.heads, self.cards, self.hot, self.cur = [], [], [], -1, -1
        self.was, self.heat, self.a = -1, 1.0, None      # card the pointer has left, and how far the change is
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName('Courses')

    def show_groups(self, groups):
        """groups: [(title, [card])], a card is a dict with data, title, moves, position, last, flip, side, level, near, done, total"""
        self.groups, self.hot, self.cur, self.was = groups, -1, -1, -1
        self.arrange()

    def size_of(self, px, weight=None):
        f = QFont(self.font())
        f.setPixelSize(max(9, round(px * style.SCALE)))
        if weight:
            f.setWeight(weight)
        return f

    def arrange(self):
        s, w = style.SCALE, max(200, self.width() - self.edge)
        self.pic = round(self.PIC * s)
        self.cols = max(1, int((w + self.GAP) // (self.WIDE * s + self.GAP)))
        cw, ch = (w - self.GAP * (self.cols - 1)) / self.cols, self.high()
        self.heads, self.cards, y = [], [], 0
        for title, items in self.groups:
            head = round(34 * s) if title else 0
            if title:
                self.heads.append((QRectF(0, y, w, head), title, len(items)))
            y += head
            for i, c in enumerate(items):
                self.cards.append((QRectF(i % self.cols * (cw + self.GAP), y + i // self.cols * (ch + self.GAP), cw, ch), c))
            y += -(-len(items) // self.cols) * (ch + self.GAP) + round(12 * s)
        self.setMinimumHeight(int(y))
        self.update()

    def high(self):
        return self.pic + 20

    def say(self, c):
        """A card in words, for screen readers."""
        return f"{c['title']}, {c['side']}, {c['done']} of {c['total']} lines"

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if e.size().width() != e.oldSize().width():
            self.arrange()

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange):
            self.arrange()

    def at(self, pos):
        return next((i for i, (r, _) in enumerate(self.cards) if r.contains(QPointF(pos))), -1)

    def mouseMoveEvent(self, e):
        i = self.at(e.position())
        if i != self.hot:
            self.point(i)
            self.setCursor(Qt.CursorShape.PointingHandCursor if i >= 0 else Qt.CursorShape.ArrowCursor)
            self.setToolTip(self.cards[i][1].get('moves', '') if i >= 0 else '')

    def leaveEvent(self, _):
        self.point(-1)

    def point(self, i):
        """The card under the pointer rises a little, the one before it sinks back."""
        if i == self.hot:
            return
        if self.a:
            self.a.stop()
        self.was, self.hot = self.hot, i
        self.a = animate(self, 140, self.tick)

    def tick(self, v):
        self.heat = v
        for i in (self.was, self.hot):
            if 0 <= i < len(self.cards):
                self.update(self.cards[i][0].toAlignedRect().adjusted(-3, -5, 3, 3))

    def mousePressEvent(self, e):
        self.down = self.at(e.position()) if e.button() == Qt.MouseButton.LeftButton else -1

    def mouseReleaseEvent(self, e):
        i = self.at(e.position())
        if i >= 0 and i == getattr(self, 'down', -1):
            self.opened.emit(self.cards[i][1]['data'])
        self.down = -1

    def focusInEvent(self, e):
        super().focusInEvent(e)
        if e.reason() in (Qt.FocusReason.TabFocusReason, Qt.FocusReason.BacktabFocusReason) and self.cards:
            self.go(max(0, self.cur))

    def go(self, i):
        self.cur = max(0, min(len(self.cards) - 1, i))
        r, c = self.cards[self.cur]
        self.setAccessibleDescription(self.say(c))
        area = self.parent() and self.parent().parent()
        if hasattr(area, 'ensureVisible'):
            area.ensureVisible(int(r.center().x()), int(r.center().y()), 0, int(r.height() / 2) + 40)
        self.update()

    def keyPressEvent(self, e):
        K, k = Qt.Key, e.key()
        if not self.cards or k not in (K.Key_Left, K.Key_Right, K.Key_Up, K.Key_Down, K.Key_Return, K.Key_Enter, K.Key_Space, K.Key_Home, K.Key_End):
            return super().keyPressEvent(e)
        if k in (K.Key_Return, K.Key_Enter, K.Key_Space):
            if self.cur >= 0:
                self.opened.emit(self.cards[self.cur][1]['data'])
        elif self.cur < 0 or k == K.Key_Home:
            self.go(0)
        elif k == K.Key_End:
            self.go(len(self.cards) - 1)
        elif k in (K.Key_Left, K.Key_Right):
            self.go(self.cur + (1 if k == K.Key_Right else -1))
        else:                               # the nearest card in the row above or below
            here, d = self.cards[self.cur][0], 1 if k == K.Key_Down else -1
            far = [(abs(r.y() - here.y()), abs(r.x() - here.x()), i) for i, (r, _) in enumerate(self.cards) if (r.y() - here.y()) * d > 1]
            if far:
                self.go(min(far)[2])

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        seen, big, small = QRectF(e.rect()), self.size_of(17, QFont.Weight.DemiBold), self.size_of(13)
        for r, title, n in self.heads:
            if r.intersects(seen):
                p.setFont(big); p.setPen(QColor(T['ink']))
                p.drawText(r, Qt.AlignmentFlag.AlignVCenter, title)
                x = QFontMetrics(big).horizontalAdvance(title) + 10
                p.setFont(small); p.setPen(QColor(T['muted']))
                if self.counted:
                    p.drawText(r.adjusted(x, 2, 0, 0), Qt.AlignmentFlag.AlignVCenter, str(n))
        for i, (r, c) in enumerate(self.cards):
            if r.intersects(seen):
                self.paint_card(p, r, c, i)

    def paint_box(self, p, r, i):
        """The empty card, a little higher under the pointer. Returns where it is now."""
        round_, focus = float(T['r']) + 2, i == self.cur and self.hasFocus()
        h = self.heat if i == self.hot else 1 - self.heat if i == self.was else 0
        r = r.translated(0, -2 * h)
        p.setPen(QPen(QColor(T['accent']) if focus else style.blend(T['line'], T['accent'], h), 2 if focus else 1))
        p.setBrush(style.blend(T['surface'], T['hover'], h))
        p.drawRoundedRect(r.adjusted(.5, .5, -.5, -.5), round_, round_)
        return r

    def paint_picture(self, p, r, c):
        """The board on the left of a card. Returns its place."""
        pic, round_ = QRectF(r.x() + 10, r.y() + 10, self.pic, self.pic), min(float(T['r']) + 2, 5)
        clip = QPainterPath()
        clip.addRoundedRect(pic, round_, round_)
        p.save(); p.setClipPath(clip, Qt.ClipOperation.IntersectClip)
        p.drawPixmap(pic.topLeft(), mini(c['position'], self.pic, c['flip'], self.devicePixelRatioF(), c.get('last')))
        p.restore()
        return pic

    def paint_done(self, p, right, top, m=None):
        """The tick of something that is learned."""
        m = m or 22 * style.SCALE
        q = QRectF(right - m, top, m, m)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor('#47793a')); p.drawEllipse(q)
        p.setPen(QPen(QColor('white'), 2.4 * m / 22, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.drawPolyline([q.topLeft() + QPointF(a * m, b * m) for a, b in ((.28, .53), (.44, .68), (.73, .34))])

    def paint_level(self, p, x, y, h, text, near):
        """A level in its pill. Returns the end of it."""
        w = p.fontMetrics().horizontalAdvance(text) + 10
        p.setPen(QPen(QColor(T['line']), 1) if not near else Qt.PenStyle.NoPen)
        p.setBrush(QColor(T['soft']) if near else Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(QRectF(x, y, w, h), min(h / 2, float(T['r']) + 2), min(h / 2, float(T['r']) + 2))
        p.setPen(QColor(T['ink' if near else 'muted']))
        p.drawText(QRectF(x, y, w, h), Qt.AlignmentFlag.AlignCenter, text)
        return x + w

    def paint_card(self, p, r, c, i):
        s, A, name, small = style.SCALE, Qt.AlignmentFlag, self.size_of(15, QFont.Weight.DemiBold), self.size_of(12.5)
        r = self.paint_box(p, r, i)
        pic = self.paint_picture(p, r, c)
        x = pic.right() + 12
        t = QRectF(x, pic.y(), r.right() - 10 - x, pic.height())
        # name: three lines at most
        p.setFont(name); p.setPen(QColor(T['ink']))
        y, n = write(p, c['title'], t, t.y() - 1, 3)
        p.setFont(small); p.setPen(QColor(T['muted']))
        fm = QFontMetrics(small)
        write(p, c['moves'], t, y + 3, 2 if n < 2 else 1)
        # below: level, side and what is learned
        started, h = c['done'] > 0, fm.height() + 4
        y = t.bottom() - h - (9 * s if started else 0)
        x = t.x()
        if c['level']:
            x = self.paint_level(p, x, y, h, c['level'], c['near']) + 5
        p.setPen(QColor(T['muted']))
        count = f"{c['done']} / {c['total']}" if started else f"{c['total']} line{'' if c['total'] == 1 else 's'}"
        d = fm.ascent() * .8                # a disc in the color of the side
        if d + fm.horizontalAdvance(count) + 4 <= t.right() - x:
            p.setPen(QPen(QColor(T['muted']), 1.2)); p.setBrush(QColor('#202020' if c['flip'] else '#ffffff'))
            p.drawEllipse(QRectF(x, y + (h - d) / 2, d, d))
            p.setPen(QColor(T['muted']))
        p.drawText(QRectF(x, y, t.right() - x, h), A.AlignVCenter | A.AlignRight, count)
        if started:
            b, part = QRectF(t.x(), t.bottom() - 5, t.width(), 5), c['done'] / max(1, c['total'])
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(T['line'])); p.drawRoundedRect(b, 2.5, 2.5)
            p.setBrush(QColor(T['good' if part >= 1 else 'accent'])); p.drawRoundedRect(QRectF(b.x(), b.y(), max(5, b.width() * part), 5), 2.5, 2.5)
        if started and c['done'] >= c['total']:
            self.paint_done(p, pic.right() - 4, pic.y() + 4)


class Shelf(Gallery):
    """Cards for exercises: title, a few words, level or count, a tick when done, and a position if there is one.
    A card is a dict with data, title, text, level, near, note, done, position, flip."""
    def __init__(self, picture=0, wide=250, lines=2):
        super().__init__()
        self.PIC, self.WIDE, self.lines, self.GAP = picture, wide, lines, 10
        self.setAccessibleName('Exercises')

    def high(self):
        if self.pic:
            return self.pic + 20
        f = lambda px, w=None: QFontMetrics(self.size_of(px, w)).height()
        return 22 + f(15, QFont.Weight.DemiBold) + (self.lines and self.lines * f(12.5) + 3)

    def say(self, c):
        return ', '.join(x for x in (c['title'], c.get('level'), c.get('note'), c.get('text'), 'done' if c.get('done') else '') if x)

    def paint_card(self, p, r, c, i):
        A, small = Qt.AlignmentFlag, self.size_of(12.5)
        r = self.paint_box(p, r, i)
        x, right = r.x() + 14, r.right() - 12
        if c.get('icon'):
            n = round(34 * style.SCALE)
            plain = style.THEME in ('linux', 'terminal')
            p.drawPixmap(QPointF(x, r.center().y() - n / 2), drawing(ICONS[c['icon']], T['muted'] if plain else COLOURS[c['icon']], n, self.devicePixelRatioF(), fill=0 if plain else .26))
            x += n + 12
        if self.pic:
            x = self.paint_picture(p, r, c).right() + 12
        t = QRectF(x, r.y() + 10, right - x, r.height() - 20)
        if c.get('done'):
            self.paint_done(p, right, t.y() - 1)
        note = '' if self.pic else c.get('note') or ''
        p.setFont(small)
        room = p.fontMetrics().horizontalAdvance(note) + 10 if note else 26 * style.SCALE if c.get('done') else 0
        fm = QFontMetrics(self.size_of(15, QFont.Weight.DemiBold))
        if note:
            p.setPen(QColor(T['muted'])); p.drawText(QRectF(t.x(), t.y(), t.width() - (26 * style.SCALE if c.get('done') else 0), fm.height()), A.AlignRight | A.AlignVCenter, note)
        p.setFont(self.size_of(15, QFont.Weight.DemiBold)); p.setPen(QColor(T['ink']))
        y, n = write(p, c['title'], QRectF(t.x(), t.y(), t.width() - room, t.height()), t.y(), 2 if self.pic else 1)
        p.setFont(small); p.setPen(QColor(T['muted']))
        h = p.fontMetrics().height() + 4
        if self.pic:
            foot = t.bottom() - h
            most = int((foot - y - 7) // p.fontMetrics().height())
            if most > 0 and c.get('text'):
                write(p, c['text'], t, y + 2, most)
            e = self.paint_level(p, t.x(), foot, h, c['level'], c.get('near')) if c.get('level') else t.x()
            p.setPen(QColor(T['muted']))
            p.drawText(QRectF(e, foot, t.right() - e, h), A.AlignRight | A.AlignVCenter, c.get('note') or '')
        elif self.lines and c.get('text'):
            write(p, c['text'], t, y + 3, self.lines)


class Dots(QWidget):
    """The lines of a chapter as dots: learned, the one on the board, still open."""
    def __init__(self):
        super().__init__()
        self.states = []
        self.setFixedHeight(round(12 * style.SCALE))

    def show_states(self, states):
        """states: for each line 0 open, 1 learned, 2 now"""
        self.states = states
        self.setVisible(len(states) > 1)
        self.setAccessibleName(f'{sum(x == 1 for x in states)} of {len(states)} lines learned')
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        paint_dots(p, QRectF(0, 0, self.width(), self.height()), self.states)


def paint_dots(p, r, states):
    d = min(9 * style.SCALE, r.height())
    step = min(d + 4 * style.SCALE, (r.width() - d) / max(1, len(states) - 1))
    for i, x in enumerate(states):
        q = QRectF(r.x() + i * step, r.center().y() - d / 2, d, d).adjusted(.7, .7, -.7, -.7)
        p.setPen(QPen(QColor(T['good' if x == 1 else 'accent' if x == 2 else 'muted']), 1.3))
        p.setBrush(QColor(T['good' if x == 1 else 'accent' if x == 2 else 'surface']))
        p.drawEllipse(q)


class Path(Gallery):
    """The way through a course: numbered chapters along a line, each with the position where it begins. An open chapter shows its lines below.
    A chapter is a dict with title, text, position, last, flip, level, near, states, open, now, lines; a line one with data, title, text, level, near, state, now.
    What is chosen is emitted: a line, or ('learn' or 'board' or 'open', number of the chapter)."""
    PIC, edge = 92, 4

    def __init__(self):
        super().__init__()
        self.chapters = []
        self.setAccessibleName('Variations')

    def show_chapters(self, chapters):
        self.chapters, self.hot, self.cur, self.was = chapters, -1, -1, -1
        self.arrange()

    def arrange(self):
        s, w = style.SCALE, max(260, self.width() - self.edge)
        self.pic, self.gut = round(self.PIC * s), round(50 * s)
        self.cards, self.spots, y = [], [], 4
        row, small = round(50 * s), self.size_of(13)
        for i, c in enumerate(self.chapters):
            r = QRectF(self.gut, y, w - self.gut, self.pic + 20)
            self.cards.append((r, dict(c, kind='chapter', n=i, data=('open', i), moves='')))
            self.spots.append(r.center().y())
            y += r.height()
            if c['open']:
                y += 8
                for l in c['lines']:
                    self.cards.append((QRectF(self.gut + 16 * s, y, w - self.gut - 16 * s, row), dict(l, kind='line', moves=l['all'])))
                    y += row
                y += 6
                x = self.gut + 16 * s
                for k, t in (('learn', 'Learn this variation'), ('board', 'Open on the board')):
                    b = QFontMetrics(small).horizontalAdvance(t) + 28 * s
                    self.cards.append((QRectF(x, y, b, 32 * s), dict(kind='button', title=t, data=(k, i), moves='')))
                    x += b + 8 * s
                y += 32 * s + 10
            y += 12
        self.setMinimumHeight(int(y))
        self.update()

    def say(self, c):
        return ', '.join(x for x in (c['title'], c.get('text'), c.get('level'), f"{sum(x == 1 for x in c['states'])} of {len(c['states'])} lines" if 'states' in c else '') if x)

    def mouseReleaseEvent(self, e):
        self.cur = self.at(e.position())
        super().mouseReleaseEvent(e)

    def paintEvent(self, e):
        p, s = QPainter(self), style.SCALE
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        x, seen = 19 * s, QRectF(e.rect())
        for (c, y), nxt in zip(zip(self.chapters, self.spots), self.spots[1:]):
            p.setPen(QPen(QColor(T['good' if all(k == 1 for k in c['states']) else 'line']), 3 * s))
            p.drawLine(QPointF(x, y), QPointF(x, nxt))
        for i, (c, y) in enumerate(zip(self.chapters, self.spots)):
            self.paint_stop(p, QPointF(x, y), 16 * s, i, c)
        for i, (r, c) in enumerate(self.cards):
            if r.intersects(seen):
                getattr(self, 'paint_' + c['kind'])(p, r, c, i)

    def paint_stop(self, p, at, rad, i, c):
        """The number of a chapter; the ring round it fills with what is learned."""
        n, full = sum(x == 1 for x in c['states']), len(c['states'])
        disc = QRectF(at.x() - rad, at.y() - rad, 2 * rad, 2 * rad)
        if n == full:
            return self.paint_done(p, disc.right(), disc.y(), 2 * rad)
        p.setPen(QPen(QColor(T['line']), 3 * style.SCALE)); p.setBrush(QColor(T['accent' if c['now'] else 'surface']))
        p.drawEllipse(disc)
        if n:
            p.setPen(QPen(QColor(T['good']), 3 * style.SCALE, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)); p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawArc(disc, 90 * 16, -round(360 * 16 * n / full))
        p.setFont(self.size_of(13, QFont.Weight.DemiBold)); p.setPen(QColor(T['on' if c['now'] else 'ink']))
        p.drawText(disc, Qt.AlignmentFlag.AlignCenter, str(i + 1))

    def paint_chapter(self, p, r, c, i):
        s, A = style.SCALE, Qt.AlignmentFlag
        r = self.paint_box(p, r, i)
        x = self.paint_picture(p, r, c).right() + 14
        t = QRectF(x, r.y() + 11, r.right() - 14 - x, r.height() - 22)
        y = t.y() + 8 * s                   # the arrow that opens it
        p.setPen(QPen(QColor(T['muted']), 1.8 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        d = (3 if not c['open'] else -3) * s
        p.drawPolyline([QPointF(t.right() - 11 * s, y - d), QPointF(t.right() - 5.5 * s, y + d), QPointF(t.right(), y - d)])
        p.setFont(self.size_of(15, QFont.Weight.DemiBold)); p.setPen(QColor(T['ink']))
        y, _ = write(p, c['title'], QRectF(t.x(), t.y(), t.width() - 22 * s, t.height()), t.y() - 2, 1)
        p.setFont(self.size_of(12.5)); p.setPen(QColor(T['muted']))
        h = p.fontMetrics().height() + 4
        write(p, c['text'], t, y + 3, max(1, int((t.bottom() - h - y - 6) // p.fontMetrics().height())))
        foot, full = t.bottom() - h, len(c['states'])
        e = self.paint_level(p, t.x(), foot, h, c['level'], c['near']) + 12 * s
        n = sum(x == 1 for x in c['states'])
        note = f'{n} / {full}' if n else f"{full} line{'' if full == 1 else 's'}"
        p.setPen(QColor(T['muted'])); p.drawText(QRectF(e, foot, t.right() - e, h), A.AlignRight | A.AlignVCenter, note)
        room = t.right() - e - p.fontMetrics().horizontalAdvance(note) - 12 * s
        if room > 40 * s:
            paint_dots(p, QRectF(e, foot, room, h), c['states'])

    def paint_line(self, p, r, c, i):
        s, A = style.SCALE, Qt.AlignmentFlag
        h = self.heat if i == self.hot else 1 - self.heat if i == self.was else 0
        focus = i == self.cur and self.hasFocus()
        if h or c['now'] or focus:
            p.setPen(QPen(QColor(T['accent']), 1.5) if focus else Qt.PenStyle.NoPen)
            k = QColor(T['soft'] if c['now'] else T['hover'])
            k.setAlphaF(k.alphaF() * (1 if c['now'] else h if not focus else 1)); p.setBrush(k)
            p.drawRoundedRect(r.adjusted(1, 1, -1, -1), float(T['r']) + 1, float(T['r']) + 1)
        d = 14 * s
        q = QRectF(r.x() + 10 * s, r.center().y() - d / 2, d, d)
        if c['state']:
            self.paint_done(p, q.right(), q.y(), d)
        else:
            p.setPen(QPen(QColor(T['accent' if c['now'] else 'muted']), 1.6)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawEllipse(q)
        small = self.size_of(12.5)
        p.setFont(small); fm = p.fontMetrics()
        note = c['note']
        side = max(fm.horizontalAdvance(note), 82 * s)
        t = QRectF(q.right() + 12 * s, r.y() + 5 * s, r.right() - q.right() - 32 * s - side, r.height() - 10 * s)
        p.setPen(QColor(T['muted'])); p.drawText(QRectF(r.right() - side - 10 * s, r.y(), side, r.height()), A.AlignRight | A.AlignVCenter, note)
        p.setFont(self.size_of(14, QFont.Weight.DemiBold if c['now'] else QFont.Weight.Medium)); p.setPen(QColor(T['ink' if c['near'] else 'muted']))
        y, _ = write(p, c['title'], t, t.y(), 1)
        p.setFont(small); p.setPen(QColor(T['muted']))
        write(p, c['text'], t, y, 1)

    def paint_button(self, p, r, c, i):
        h, main = self.heat if i == self.hot else 1 - self.heat if i == self.was else 0, c['data'][0] == 'learn'
        focus = i == self.cur and self.hasFocus()
        p.setPen(QPen(QColor(T['ink' if focus else 'accent' if main else 'muted']), 2 if focus else 1))
        p.setBrush(style.blend(T['accent'], T['ink'], .15 * h) if main else style.blend(T['surface'], T['hover'], h))
        rad = min(float(T['r']) + 2, r.height() / 2)
        p.drawRoundedRect(r.adjusted(.5, .5, -.5, -.5), rad, rad)
        p.setFont(self.size_of(13, QFont.Weight.DemiBold if main else None)); p.setPen(QColor(T['on' if main else 'ink']))
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, c['title'])


def write(p, text, t, y, most):
    """Text in several lines from y on inside t; returns where it ends and how many lines it took."""
    fm, rest, n = p.fontMetrics(), text.replace('-', '- ').split(), 0       # a line may end after a hyphen
    join = lambda a, b: a + ('' if a.endswith('-') else ' ') + b
    while rest and n < most:
        line = rest.pop(0)
        while rest and fm.horizontalAdvance(join(line, rest[0])) <= t.width():
            line = join(line, rest.pop(0))
        n += 1
        if n == most and rest:
            line, rest = reduce(join, [line, *rest]), []
        p.drawText(QRectF(t.x(), y, t.width(), fm.height()), Qt.AlignmentFlag.AlignVCenter, fm.elidedText(line, Qt.TextElideMode.ElideRight, int(t.width()) + 1))
        y += fm.height()
    return y, n


class Picker(QListWidget):
    """Row of pictures to choose from."""
    picked = pyqtSignal(object)

    def __init__(self, options, current, size, cell, height, draw):
        """options: [(name, value)], draw(painter, value, rect) paints a preview"""
        super().__init__()
        self.setObjectName('picker')
        self.setViewMode(QListWidget.ViewMode.IconMode)
        self.setMovement(QListWidget.Movement.Static)
        self.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.setIconSize(size)
        self.setGridSize(cell)
        self.setFixedHeight(height)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.draw, self.size_, self.cell = draw, size, cell
        for name, v in options:
            it = QListWidgetItem(name)
            it.setData(Qt.ItemDataRole.UserRole, v)
            it.setTextAlignment(Qt.AlignmentFlag.AlignHCenter)
            self.addItem(it)
            if v == current:
                self.setCurrentItem(it)
        self.paint_icons()
        self.fit()
        self.currentItemChanged.connect(lambda it, _: it and self.picked.emit(it.data(Qt.ItemDataRole.UserRole)))

    def choose(self, value):
        self.blockSignals(True)
        self.setCurrentItem(next((self.item(i) for i in range(self.count()) if self.item(i).data(Qt.ItemDataRole.UserRole) == value), None))
        self.blockSignals(False)

    def fit(self):
        """As many rows as the width needs, so nothing is cut off."""
        cols = max(1, (self.viewport().width() - 2) // self.gridSize().width())
        h = -(-self.count() // cols) * self.gridSize().height() + 8
        if h != self.height():
            self.setFixedHeight(h)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()

    def paint_icons(self):
        s, more = self.size_, max(0, style.SCALE - 1)
        self.setGridSize(QSize(round(self.cell.width() + 70 * more), round(self.cell.height() + 22 * more)))
        self.fit()
        for i in range(self.count()):
            it = self.item(i)
            pm = QPixmap(s.width() * 2, s.height() * 2)
            pm.setDevicePixelRatio(2)
            pm.fill(Qt.GlobalColor.transparent)
            p = QPainter(pm)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            self.draw(p, it.data(Qt.ItemDataRole.UserRole), QRectF(0, 0, s.width(), s.height()))
            p.end()
            ic = QIcon(pm)
            ic.addPixmap(pm, QIcon.Mode.Selected)
            it.setIcon(ic)
