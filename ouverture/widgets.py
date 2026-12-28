"""Small building blocks for the interface."""
import html
import math
import os
import random
import time
from functools import reduce

from PyQt6.QtCore import QEasingCurve, QEvent, QPoint, QPointF, QRect, QRectF, QSize, Qt, QTimer, QUrl, QVariantAnimation, pyqtSignal
from PyQt6.QtGui import QColor, QDesktopServices, QFont, QFontMetrics, QIcon, QKeySequence, QPainter, QPainterPath, QPen, QPixmap, QShortcut
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import (QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QLayout, QListWidget, QHeaderView, QListWidgetItem, QPushButton, QScrollArea, QSizePolicy,
                             QStyle, QStyledItemDelegate, QStyleOptionButton, QStylePainter, QTextBrowser, QTreeWidget, QVBoxLayout, QWidget)

from . import horse, names, sound, style
from .board import Board, EvalBar, later, mark_pixmap, mini
from .rating import KINDS
from .coach import SORRY, THANKS
from .style import T

MOTION = {'on': True}       # interface animations, switched in the settings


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
    if not MOTION['on']:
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

    def __init__(self):
        super().__init__()
        self.setOpenLinks(False)
        self.anchorClicked.connect(lambda u: self.jump.emit(int(u.fragment())))
        self.setAccessibleName('Moves')

    def show_moves(self, sans, marks=None, cur=0, start=0):
        """cur = number of moves played, start = ply of the first move."""
        marks = marks or {}
        out = []
        for i, s in enumerate(sans):
            ply = start + i
            if ply % 2 == 0:
                out.append(f"<span style='color:{T['muted']}'>{ply // 2 + 1}.</span>")
            elif i == 0:
                out.append(f"<span style='color:{T['muted']}'>{ply // 2 + 1}…</span>")
            st = f"color:{T['ink']};text-decoration:none;"
            if i + 1 == cur:
                st += f"background-color:{T['soft']};font-weight:600;"
            k = marks.get(i)
            g = ''
            if k and k not in ('book', 'forced', 'good', 'excellent'):
                g = f"<span style='color:{KINDS[k][2]};font-weight:600'>{KINDS[k][1]}</span>"
            out.append(f"<a href='#{i + 1}' style='{st}'>{names.san(s)}</a>{g}")
        self.setHtml("<div style='line-height:150%'>" + ' '.join(out) + '</div>')
        if cur:
            self.scrollToAnchor(str(cur))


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

    def __init__(self, size=92):
        super().__init__()
        self.mood, self.act_, self.since, self.words, self.rage, self.seen = Mood.face(), '', 0, 0, 0, False
        self.blink = self.twitch = self.look = time.monotonic() + 2       # when each of them happens next
        self.k = size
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
        t = min(1, (now - self.since) * 1000 / horse.LAST[self.act_]) if self.act_ else 0
        w = now - getattr(self, 'since_words', 0)
        talk = abs(math.sin(w * 9.5) * math.sin(w * 3.7 + .8)) if w < self.words else 0
        after = lambda at, long: 0 < now - at < long
        return horse.pose(now, self.act_, t, talk, after(self.blink, .14), math.sin((now - self.twitch) * 25) if after(self.twitch, .5) else 0,
                          min(1, (now - self.look) * 6, (self.look + 1.3 - now) * 6) if after(self.look, 1.3) else 0, self.rage)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        horse.paint(p, self.mood, self.pose(), 6, 11, self.k)


class Bubble(QFrame):
    """The speech bubble; its tip points at the horse's mouth."""
    TIP = 11

    def __init__(self):
        super().__init__()
        self.setObjectName('bubble')

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width(), 0); p.scale(-1, 1)        # the tip is on the right
        r = min(16.0, float(T['r']) + 6)
        body, tip = QPainterPath(), QPainterPath()
        body.addRoundedRect(QRectF(self.TIP + .5, .5, self.width() - self.TIP - 1, self.height() - 1), r, r)
        y = min(62.0, self.height() / 2 + 4)
        tip.moveTo(self.TIP + 2, y - 9)
        tip.quadTo(self.TIP - 3, y - 1, .8, y + 3)
        tip.quadTo(self.TIP - 2, y + 6, self.TIP + 2, y + 6)
        tip.closeSubpath()
        p.setPen(QPen(QColor(T.get('rim', T['line'])), 1))
        p.setBrush(QColor(T['surface']))
        p.drawPath(body.united(tip))


class CoachPanel(QWidget):
    """What the coach says: rating badge, headline and text in a speech bubble. Principles are links."""
    principle = pyqtSignal(str)

    def __init__(self, app=None, limit=330):
        super().__init__()
        self.app, self.limit = app, limit
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        self.avatar = Avatar()
        self.bubble = Bubble()
        v = QVBoxLayout(self.bubble)
        v.setContentsMargins(14, 11, Bubble.TIP + 10, 11)
        v.setSpacing(3)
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
        self.said = QWidget()
        self.answers = Flow(gap=6)
        self.answers.setContentsMargins(0, 5, 0, 2)
        self.said.setLayout(self.answers)
        self.said.hide()
        self.asks = []
        v.addWidget(self.said)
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
        if not MOTION['on'] or not self.isVisible():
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

    def __init__(self, app, bar, view, column):
        super().__init__()
        self.app, self.bar, self.view, self.column, self.size = app, bar, view, column, app.store.get('boardsize')
        for w in (bar, view, column):
            w.setParent(self)
        self.grip = Grip(self)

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
        most = max(self.LEAST, min(self.height(), room - (392 if room - 392 >= self.LEAST else self.LEAST)))
        s = max(self.LEAST, round(most * size / 100)) // 8 * 8
        c = min(520, room - s)
        return (room - s - c) // 2, e, s, c

    def place(self):
        x, e, s, c = self.measure(self.size)
        self.bar.setGeometry(x, 0, self.bar.width(), s)
        self.view.setGeometry(x + e, 0, s, s)
        self.grip.setGeometry(x + e + s, 0, self.STRIP, s)
        self.column.setGeometry(x + e + s + self.STRIP, 0, c, self.height())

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
        v.setContentsMargins(24, 16, 24, 20)
        v.setSpacing(12)
        self.title = label('', 'h2', wrap=False)
        self.head = row(button('Back', self.leave, 'link'), self.title, spacing=16)
        v.addLayout(self.head)
        self.progress = Progress(8)
        v.addWidget(self.progress)
        self.bar, self.view, self.column = EvalBar(), Board(), QWidget()
        self.bar.ref = self.view
        self.side = QVBoxLayout(self.column)
        self.side.setContentsMargins(0, 0, 0, 0)
        self.side.setSpacing(10)
        self.desk = Table(app, self.bar, self.view, self.column)
        v.addWidget(self.desk, 1)
        for text, step, tip in (('−', -10, 'Smaller board (Ctrl and −)'), ('+', 10, 'Larger board (Ctrl and +)')):
            b = button(text, lambda d=step: self.desk.grow(d), 'step', tip)
            b.setFixedSize(30, 28); b.setAccessibleName(tip.split(' (')[0]); b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.head.addWidget(b)
        for keys, d in (('Ctrl++', 10), ('Ctrl+=', 10), ('Ctrl+-', -10)):
            QShortcut(QKeySequence(keys), self, activated=lambda d=d: self.desk.grow(d))
        self.view.moved.connect(self.on_move)
        for keys, fn in (('F', self.turn_board), ('Escape', self.leave)):
            QShortcut(QKeySequence(keys), self, activated=fn)

    @property
    def engine(self):
        return self.app.engine

    @property
    def detail(self):
        return self.app.store.get('coach')

    def leave(self):
        self.engine.cancel(self)
        self.app.back(self.back_to)

    def set_title(self, title):
        """The title also says where the learner is: the coach keeps a mood for each place."""
        self.title.setText(title)
        self.place = type(self).__name__, title
        Mood.enter(self.place)

    def give_hint(self, at, board, move):
        """Help in three steps: in words, the piece, the move. at: tells one position from the next"""
        from . import coach
        step = self.hinted[1] + 1 if self.hinted and self.hinted[0] == at else 1
        self.hinted = at, step
        sound.play('hint')
        if step == 1:
            self.verdict.show_kind(None, 'Hint', coach.hint(board, move))
        self.view.set_arrows([] if step == 1 else [(move.from_square, move.from_square if step == 2 else move.to_square, '#3b73b5')])
        self.hint.setText('Show the piece' if step == 1 else 'Show the move')
        self.hint.setEnabled(step < 3)

    def no_hint(self):
        self.hinted = None
        self.hint.setText('Hint'); self.hint.setEnabled(True)

    def turn_board(self):
        self.view.flip = not self.view.flip
        self.bar.flip = self.view.flip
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
    GAP = 14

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
        s, w = style.SCALE, max(200, self.width() - 12)
        self.pic = round(112 * s)
        self.cols = max(1, int((w + self.GAP) // (290 * s + self.GAP)))
        cw, ch = (w - self.GAP * (self.cols - 1)) / self.cols, self.pic + 20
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
            self.setToolTip(self.cards[i][1]['moves'] if i >= 0 else '')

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
        self.setAccessibleDescription(f"{c['title']}, {c['side']}, {c['done']} of {c['total']} lines")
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
                p.drawText(r.adjusted(x, 2, 0, 0), Qt.AlignmentFlag.AlignVCenter, str(n))
        for i, (r, c) in enumerate(self.cards):
            if r.intersects(seen):
                self.paint_card(p, r, c, i)

    def paint_card(self, p, r, c, i):
        s, A, name, small = style.SCALE, Qt.AlignmentFlag, self.size_of(15, QFont.Weight.DemiBold), self.size_of(12.5)
        round_, focus = float(T['r']) + 2, i == self.cur and self.hasFocus()
        h = self.heat if i == self.hot else 1 - self.heat if i == self.was else 0
        r = r.translated(0, -2 * h)
        p.setPen(QPen(QColor(T['accent']) if focus else style.blend(T['line'], T['accent'], h), 2 if focus else 1))
        p.setBrush(style.blend(T['surface'], T['hover'], h))
        p.drawRoundedRect(r.adjusted(.5, .5, -.5, -.5), round_, round_)
        pic = QRectF(r.x() + 10, r.y() + 10, self.pic, self.pic)
        clip = QPainterPath()
        clip.addRoundedRect(pic, min(round_, 5), min(round_, 5))
        p.save(); p.setClipPath(clip, Qt.ClipOperation.IntersectClip)
        p.drawPixmap(pic.topLeft(), mini(c['position'], self.pic, c['flip'], self.devicePixelRatioF(), c['last']))
        p.restore()
        x = pic.right() + 12
        t = QRectF(x, pic.y(), r.right() - 10 - x, pic.height())
        # name: three lines at most
        p.setFont(name); p.setPen(QColor(T['ink']))
        def write(text, y, most):
            """Text in several lines; returns where it ends and how many lines it took."""
            fm, rest, n = p.fontMetrics(), text.replace('-', '- ').split(), 0       # a line may end after a hyphen
            join = lambda a, b: a + ('' if a.endswith('-') else ' ') + b
            while rest and n < most:
                line = rest.pop(0)
                while rest and fm.horizontalAdvance(join(line, rest[0])) <= t.width():
                    line = join(line, rest.pop(0))
                n += 1
                if n == most and rest:
                    line, rest = reduce(join, [line, *rest]), []
                p.drawText(QRectF(t.x(), y, t.width(), fm.height()), A.AlignVCenter, fm.elidedText(line, Qt.TextElideMode.ElideRight, int(t.width())))
                y += fm.height()
            return y, n
        y, n = write(c['title'], t.y() - 1, 3)
        p.setFont(small); p.setPen(QColor(T['muted']))
        fm = QFontMetrics(small)
        write(c['moves'], y + 3, 2 if n < 2 else 1)
        # below: level, side and what is learned
        started, h = c['done'] > 0, fm.height() + 4
        y = t.bottom() - h - (9 * s if started else 0)
        x = t.x()
        if c['level']:
            w = fm.horizontalAdvance(c['level']) + 10
            p.setPen(QPen(QColor(T['line']), 1) if not c['near'] else Qt.PenStyle.NoPen)
            p.setBrush(QColor(T['soft']) if c['near'] else Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(x, y, w, h), min(h / 2, float(T['r']) + 2), min(h / 2, float(T['r']) + 2))
            p.setPen(QColor(T['ink' if c['near'] else 'muted']))
            p.drawText(QRectF(x, y, w, h), A.AlignCenter, c['level'])
            x += w + 5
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
            m = 22 * s
            q = QRectF(pic.right() - m - 4, pic.y() + 4, m, m)
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor('#47793a')); p.drawEllipse(q)
            p.setPen(QPen(QColor('white'), 2.4 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPolyline([q.topLeft() + QPointF(a * m, b * m) for a, b in ((.28, .53), (.44, .68), (.73, .34))])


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
