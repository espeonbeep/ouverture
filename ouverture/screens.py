"""Screens with a board: lesson, puzzles, game, explorer, guess the move, principles."""
import html
import random

import chess
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import QTextBrowser, QTreeWidgetItem

from . import board, coach, levels, names, principles, rating, sound
from .book import SRC_USER, common, games, key
from .content import COURSES
from .engine import terminal
from .rating import KINDS, fmt
from .style import HINT, MARK, T
from .widgets import Mood, Tool, arrows, praise, Tree, BoardScreen, CoachPanel, Dots, MoveList, WdlDelegate, button, label, open_url, tick

BY_ID = {c['id']: c for c in COURSES}
MISSING = 'Stockfish was not found. Open Settings, Engine and data to download it, or install the package.'
SIDE = {True: 'White', False: 'Black'}


def short(n):
    return '–' if not n else str(n) if n < 10000 else f'{n // 1000}k'


def push_all(ucis):
    b = chess.Board()
    for u in ucis:
        b.push_uci(u)
    return b


# ---------------------------------------------------------------- lesson

class Step:
    __slots__ = ('before', 'uci', 'teach', 'line', 'retry', 'lead')

    def __init__(self, before, uci, teach, line, retry=False, lead=False):
        """lead: a move on the way to the opening. It belongs to every lesson, but not to the review: other courses may play something else there."""
        self.before, self.uci, self.teach, self.line, self.retry, self.lead = before, uci, teach, line, retry, lead


class LessonScreen(BoardScreen):
    def __init__(self, app):
        super().__init__(app)
        self.opening = label('', 'muted')
        self.verdict = CoachPanel(app)
        self.list = MoveList()
        self.next = button('Continue', self.go, 'primary')
        self.adopt = button('', self.take_over, 'link')
        self.hint = Tool('Show the move', 'eye', self.give_up)
        self.info, self.dots = label('', 'h3'), Dots()
        for w in (self.verdict, self.adopt, self.info, self.dots, self.opening):
            self.side.addWidget(w)
        self.side.addWidget(self.list, 1)
        self.side.addStretch()
        self.quit = button('Done', self.leave)
        self.buttons(self.next, [self.quit, self.hint])
        QShortcut(QKeySequence('Space'), self, activated=lambda: self.next.isEnabled() and self.next.isVisible() and self.go())
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self.advance)
        self.on_go = None
        self.walk()

    # --- set-up
    def start_lesson(self, course, side, line, title, back, chapters):
        """course: id, line: book.Line. Known moves are skipped up to shortly before the first new one."""
        me = 0 if side == 'w' else 1
        store, steps, done = self.app.store, [], self.app.store.lessons(course)
        begun = bool(done)                          # the first moves are explained once per course, later only asked
        b = chess.Board()
        for i, u in enumerate(line.uci):
            if i % 2 == me:
                lead = i < line.start
                c = store.card(key(b), side)
                known = begun if lead else bool(c and c[0] == u and c[4] > 0)
                steps.append(Step(line.uci[:i], u, not known, line.id, lead=lead))
            b.push_uci(u)
        new = [i for i, s in enumerate(steps) if s.teach]
        if new:                                     # first shown, then asked
            steps = steps[max(0, new[0] - 2):] + [Step(s.before, s.uci, False, s.line, lead=s.lead) for s in steps if s.teach]
        self.course, self.line, self.chapters = course, line, chapters
        self.chapter = c = next(c for c in chapters if line in c.lines)
        self.info.setText(c.title if len(chapters) > 1 else 'All variations')
        self.info.show()
        self.dots.show_states([1 if l.id in done else 2 if l is line else 0 for l in c.lines])
        if line.id in done:
            self.dots.show_states([2 if l is line else l.id in done for l in c.lines])
        # where the opponent leaves what is known already
        old = max((l for x in chapters for l in x.lines if l.id in done and l is not line), key=lambda l: common([l, line]), default=None)
        n = common([old, line]) if old else 0
        self.fork = (n, old.san[n]) if old and n % 2 != me and line.start <= n < len(old.san) else None
        self.begin(steps, side, title, back)
        if not any(l.id in done for l in c.lines) and any(s.teach for s in self.steps):
            self.introduce(begun)

    def introduce(self, begun):
        """The first lesson of a chapter begins with a look at it."""
        self.timer.stop()
        self.phase, c, side = 'intro', self.chapter, self.sides[0]
        text, info = coach.chapter(c, side), BY_ID.get(self.course) if not begun else None
        if info:
            text = coach.lines(names.moves_in(info['idea'])) + text
        n = self.chapters.index(c) + 1
        self.board = push_all(c.uci)
        self.view.show_board(self.board, self.board.peek() if self.board.move_stack else None)
        self.refresh()
        self.verdict.show_lesson(None, f'Variation {n} of {len(self.chapters)}: {c.title}' if len(self.chapters) > 1 else self.title.text(), text + coach.lines(f'There are {len(c.lines)} lines in it, and we take them one by one.' if len(c.lines) > 1 else ''))
        self.on_go = self.enter
        self.next.setText('Show me the moves'); self.next.show(); self.next.setFocus()


    def start_review(self, cards, back):
        steps = []
        for k, side, uci, line in cards:
            b, before = chess.Board(), []
            for u in line.split():
                if key(b) == k:
                    break
                b.push_uci(u)
                before.append(u)
            if key(b) == k:
                steps.append((side, Step(before, uci, False, line)))
        self.course = self.line = self.fork = None
        self.info.hide(); self.dots.hide()
        self.begin([s for _, s in steps], None, 'Review', back, [x for x, _ in steps])

    def begin(self, steps, side, title, back, sides=None):
        self.steps, self.i, self.back_to = steps, 0, back
        self.quit.hide()
        self.sides = sides or [side] * len(steps)
        self.right = self.wrong = 0
        self.set_title(title)
        self.board = None
        self.apply_settings()
        self.bar.hide()
        self.verdict.show_kind(None, 'Watch the moves', 'Then it is your turn!')
        self.enter()

    # --- flow
    def enter(self):
        self.timer.stop()
        self.engine.cancel(self)
        self.adopt.hide()
        self.progress.set(self.i / max(1, len(self.steps)))
        if self.i >= len(self.steps):
            return self.finish()
        st, side = self.steps[self.i], self.sides[self.i]
        self.step, self.me, self.failed = st, side, False
        self.set_flip(side == 'b')
        target = st.before
        cur = [m.uci() for m in self.board.move_stack] if self.board else None
        self.pending = []
        if cur is not None and target[:len(cur)] == cur:
            self.pending = target[len(cur):]
        else:
            cut = max(0, len(target) - 1)
            self.board = push_all(target[:cut])
            self.pending = target[cut:]
            self.view.show_board(self.board, self.board.peek() if self.board.move_stack else None)
        self.view.free = False
        self.view.set_arrows([])
        self.next.hide(); self.hint.hide()
        self.phase = 'feed'
        self.timer.start(350 if self.pending else 0)

    def advance(self):
        if self.phase == 'feed':
            if self.pending:
                m = chess.Move.from_uci(self.pending.pop(0))
                self.board.push(m)
                self.view.show_board(self.board, m)
                self.timer.start(self.view.speed + 230 if len(self.pending) < 3 else 160)
                self.refresh()
                return
            self.prompt()
        elif self.phase == 'right':
            self.i += 1
            self.enter()

    def refresh(self):
        self.trail(self.board)
        n = self.app.book.name_for(self.board)
        self.opening.setText(f'{n[0]}  {names.pretty(n[1])}' if n else 'Starting position')

    def prompt(self):
        self.phase = 'ask'
        self.refresh()
        self.view.side = self.me == 'w'
        self.view.free = True
        m = chess.Move.from_uci(self.step.uci)
        if self.step.teach:
            ms = self.app.book.moves(self.board)
            com = next((e.comment for e in ms if e.uci == self.step.uci and e.comment), '')
            alt = [e for e in ms if e.uci != self.step.uci and games(e) > 50][:3]
            after = self.board.copy()
            after.push(m)
            reply = max(self.app.book.moves(after), key=games, default=None)
            text, asks = coach.comment(self.board, m, detail=self.detail, side=self.me == 'w', reply=reply and chess.Move.from_uci(reply.uci), others=[chess.Move.from_uci(e.uci) for e in alt])
            if com:
                text.insert(1, ('', com, None))
            if self.fork and len(self.step.before) == self.fork[0] + 1:
                n, old = self.fork
                text.insert(0, ('', f'This is new: {SIDE[n % 2 == 0]} plays {names.san_line(self.line.san[n:n + 1], n)} instead of {names.san(old)}.', None))
            text += coach.lines(coach.pick(('Now you! Just follow the arrow.', 'Go on, play it.', 'Your turn, try it on the board.'), self.board, m))
            self.verdict.show_lesson(None, f'New move: {names.san(self.board.san(m))}', text, asks)
            self.view.set_arrows([(m.from_square, m.to_square, MARK)])
        else:
            self.verdict.show_kind(None, 'Your move', coach.pick(('What did I show you here?', 'What comes next?', 'You know this one. What do you play?', 'Do you remember?'), self.board, m) if not self.step.retry else 'We had this position before. Do you have it now?')
            self.hint.show()

    def on_move(self, move):
        if self.phase != 'ask':
            return
        st, book = self.step, self.app.book
        before = self.board.copy()
        e = next((x for x in book.moves(before) if x.uci == move.uci()), None)
        if move.uci() == st.uci:
            self.board.push(move)
            self.view.free = False
            self.view.set_arrows([])
            self.view.show_board(self.board, move)
            cp, best = book.pos(key(before))
            kind = 'book'
            if e and e.cp is not None and cp is not None:
                kind, _ = rating.classify(before, move, cp, e.cp, chess.Move.from_uci(best) if best else None, in_book=True)
            self.view.set_badge(move.to_square, kind)
            if not st.teach:
                Mood.judge(True)
                if not self.failed:
                    self.right += not st.retry
                    if not st.lead:
                        self.app.store.grade(key(before), self.me, st.uci, st.line, not st.retry)
                self.verdict.show_lesson(kind, praise(), coach.lines('You ' + coach.does(before, move)))
                sound.right(Mood.streak)
            self.progress.set((self.i + 1) / len(self.steps))
            self.phase = 'right'
            self.refresh()
            self.timer.start(900 if st.teach else 800)
            return
        # a different move
        cp, best = book.pos(key(before))
        if e and e.cp is not None and cp is not None:
            kind, loss = rating.classify(before, move, cp, e.cp, chess.Move.from_uci(best) if best else None, in_book=True)
            if loss < 0.06:
                self.view.show_board(before, before.peek() if before.move_stack else None)
                self.view.set_badge(move.from_square, 'book')
                self.verdict.show_kind('book', f'{names.san(e.san)} is book too',
                                       'I like it, but in this course we play something else here. Can you find it?')
                self.other = move.uci()
                self.adopt.setText(f'Use {names.san(e.san)} in my repertoire')
                self.adopt.setVisible(not st.lead)
                return
        self.miss(before, move, cp, best)

    def miss(self, before, move, cp, best):
        st = self.step
        want = chess.Move.from_uci(st.uci)
        if not self.failed:
            self.failed = True
            if not st.teach:
                self.wrong += not st.retry
                if not st.lead:
                    self.app.store.grade(key(before), self.me, st.uci, st.line, False)
                self.steps.append(Step(st.before, st.uci, False, st.line, True, st.lead))
                self.sides.append(self.me)
        self.phase = 'wrong'
        self.view.free = False
        self.adopt.hide(); self.hint.hide()
        head = f'The move was {names.san(before.san(want))}'
        why, asks = coach.comment(before, want, detail=self.detail, side=self.me == 'w')
        why = coach.lines('There you ' + coach.does(before, want)) + why[1:]
        sound.play('wrong')
        if move:                            # asking for the move is not a mistake
            Mood.judge(False)
            after = before.copy()
            after.push(move)
            self.view.show_board(after, move)
            if Mood.level >= 2:
                asks.insert(0, (coach.SORRY, coach.pick(coach.CALM, before, move), None))
            self.verdict.show_lesson(None, head, why, asks)
            pre = [cp, chess.Move.from_uci(best) if best else None]

            def rated(info):
                if self.phase != 'wrong' or self.step is not st or pre[0] is None:
                    return
                kind, _ = rating.classify(before, move, pre[0], info.cp, pre[1])
                self.stamp(move.to_square, kind)
                self.verdict.show_lesson(kind, head, coach.yours(before, move, kind, info) + why, asks)
            if cp is None:                  # position known only from an imported book
                self.engine.ask(before, lambda i: pre.__setitem__(slice(None), [i.cp, i.best]), 0.3, 1, self)
            self.engine.ask(after, rated, 0.3, 1, self)
        else:
            self.verdict.show_lesson(None, head, coach.lines('No problem, I will show you.') + why, asks)
        self.on_go = self.again
        self.next.setText('Play it')
        self.next.show()
        self.next.setFocus()

    def again(self):
        """Reset the position, show the right move and let the learner play it."""
        self.engine.cancel(self)
        self.next.hide()
        self.phase = 'ask'
        m = chess.Move.from_uci(self.step.uci)
        self.view.show_board(self.board, self.board.peek() if self.board.move_stack else None)
        self.view.set_arrows([(m.from_square, m.to_square, MARK)])
        self.view.free = True

    def give_up(self):
        if self.phase == 'ask':
            self.look(None)
            cp, best = self.app.book.pos(key(self.board))
            self.miss(self.board.copy(), None, cp, best)

    def take_over(self):
        self.app.store.set_override(key(self.board), self.me, self.other)
        self.app.forget_courses()
        self.verdict.show_kind('book', 'Done', 'Agreed. From the next lesson on I will ask you for your move here. This lesson still uses the old one.')
        self.adopt.hide()

    def go(self):
        if self.on_go:
            f, self.on_go = self.on_go, None
            f()

    def resume(self):
        if self.phase in ('feed', 'right'):
            self.timer.start(300)

    def finish(self):
        self.phase = 'end'
        n = self.right + self.wrong
        acc = 100 if not n else round(100 * self.right / n)
        xp = (10 if self.line else 0) + self.right
        self.app.store.add_xp(xp)
        if self.line:
            self.app.store.finish_lesson(self.course, self.line.id, acc)
        self.progress.set(1)
        self.hint.hide()
        self.verdict.show_kind(None, 'Lesson complete' if self.line else 'Review complete',
                               (f'You had {self.right} of {n} moves right at the first try. ' + ('Perfect. I have nothing to complain about!' if self.right == n else 'Well done, we will practise the others again.' if self.right * 2 >= n else 'Do not worry, we will see them again soon.') if n else 'You have seen the whole line now. Next time I will ask you.'))
        self.verdict.run.setText(f'+{xp} points')
        self.verdict.run.show()
        sound.play('finish')
        self.verdict.avatar.act('win')
        self.on_go, more, done = self.leave, None, None
        if self.line:
            cid, title, side, root = self.app.last_course
            lessons, c = self.app.store.lessons(cid), self.chapter
            more = self.app.next_line(self.chapters, lessons, self.line.id)
            course = lambda: self.app.open_course(cid, title, side, root)
            self.dots.show_states([int(l.id in lessons) for l in c.lines])
            if more:
                back = self.back_to
                self.on_go = go = lambda: self.app.lesson(cid, title, side, root, more, back)
                nxt = next(x for x in self.chapters if more in x.lines)
                if nxt is c:
                    self.verdict.add('', f'Next: {more.title}.' if ' plays ' not in more.title else f'Next: what if {more.title}?', None)
                else:
                    left = sum(l.id not in lessons for l in c.lines)
                    done = dict(head='Variation complete!', text=c.title, accuracy=acc if n else None, points=xp, buttons=(('Next variation', go), ('See the course', course)),
                                note=f'Next comes: {nxt.title}.' + (f' {left} harder line{"" if left == 1 else "s"} of this one can wait until later.' if left else ''))
            else:
                self.verdict.show_kind(None, 'Opening complete', f'You have learned every line of “{title}”. I am proud of you!')
                self.verdict.run.setText(f'+{xp} points')
                self.verdict.run.show()
                done = dict(head='Opening complete!', text=f'You have learned every line of “{title}”.', accuracy=acc if n else None, note='I am proud of you! I will ask you about it again from time to time.', points=xp, buttons=(('Done', self.leave), ('See the course', course)))
        self.next.setText('Done' if not more else 'Next variation' if done else 'Next line')
        self.quit.setVisible(bool(more))
        self.next.show()
        self.next.setFocus()
        if done:
            self.show_result(500, **done)

    def leave(self):
        self.timer.stop()
        super().leave()


# ---------------------------------------------------------------- tour

class TourScreen(BoardScreen):
    """A walk through the variations of a course: the coach plays the first moves of each and says what it is about."""
    def __init__(self, app):
        super().__init__(app)
        self.verdict = CoachPanel(app)
        self.list = Tree(['', 'Variation', 'Lines'], (34, 0, 48), stretch=1)
        self.list.setHeaderHidden(True); self.list.setRootIsDecorated(False)
        self.list.itemClicked.connect(lambda it: self.show_chapter(self.list.indexOfTopLevelItem(it)))
        self.prev, self.next = Tool('Back one', 'prev', lambda: self.show_chapter(self.at - 1)), button('Next variation', self.go, 'primary')
        self.learn = Tool('Learn this one', 'Openings', self.start_line)
        self.side.addWidget(self.verdict)
        self.buttons(self.next, [self.prev, self.learn])
        self.side.addWidget(self.list, 1)
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self.play)
        for k, fn in (('Space', self.go), ('Right', self.go), ('Left', lambda: self.show_chapter(self.at - 1))):
            QShortcut(QKeySequence(k), self, activated=fn)

    def start(self, course, side, title, chapters, at=0):
        self.course, self.white, self.chapters, self.back_to, self.board = course, side == 'w', chapters, 'Course', None
        self.set_title(title)
        self.apply_settings()
        self.bar.hide()
        self.set_flip(side == 'b')
        self.view.free = False
        self.view.set_arrows([])
        done = self.app.store.lessons(course)
        self.list.clear()
        for i, c in enumerate(chapters, 1):
            it = QTreeWidgetItem([str(i), c.title, str(len(c.lines))])
            it.setToolTip(1, names.san_line(c.san))
            it.setIcon(1, tick(sum(l.id in done for l in c.lines), len(c.lines)))
            it.setTextAlignment(2, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.list.addTopLevelItem(it)
        self.show_chapter(at)

    def show_chapter(self, i):
        if not 0 <= i < len(self.chapters):
            return
        self.at, c = i, self.chapters[i]
        self.progress.set((i + 1) / len(self.chapters))
        self.list.setCurrentItem(self.list.topLevelItem(i))
        text, info = coach.chapter(c, 'w' if self.white else 'b'), BY_ID.get(self.course)
        if i == 0 and info:
            text = coach.lines(names.moves_in(info['idea'])) + text
        self.verdict.show_lesson(None, c.title, text)
        self.prev.setEnabled(i > 0)
        self.next.setText('Next variation' if i + 1 < len(self.chapters) else 'Start learning')
        # from the position that this one shares with what is on the board, then on with the first moves of its main line
        goal = c.uci if c.rest else c.lines[0].uci[:len(c.uci) + 3]
        now = [m.uci() for m in self.board.move_stack] if self.board else goal[:c.lines[0].start]
        n = 0
        while n < min(len(now), len(goal), max(0, len(c.uci) - 1)) and now[n] == goal[n]:
            n += 1
        self.board, self.pending = push_all(goal[:n]), goal[n:]
        self.view.show_board(self.board, self.board.peek() if self.board.move_stack else None)
        self.timer.start(450)

    def play(self):
        if self.pending:
            m = chess.Move.from_uci(self.pending.pop(0))
            self.board.push(m)
            self.view.show_board(self.board, m)
            k = len(self.board.move_stack)
            self.timer.start(self.view.speed + (1100 if k >= len(self.chapters[self.at].uci) else 260))

    def go(self):
        self.show_chapter(self.at + 1) if self.at + 1 < len(self.chapters) else self.start_line(0)

    def start_line(self, i=None):
        cid, title, side, root = self.app.last_course
        c, done = self.chapters[self.at if i is None or i is False else i], self.app.store.lessons(cid)
        self.timer.stop()
        self.app.lesson(cid, title, side, root, self.app.next_line([c], done) or c.lines[0])

    def leave(self):
        self.timer.stop()
        super().leave()


# ---------------------------------------------------------------- puzzles

class PuzzleScreen(BoardScreen):
    def __init__(self, app):
        super().__init__(app)
        self.info = label('', 'muted')
        self.verdict = CoachPanel(app)
        self.hint = Tool('Hint', 'Principles', self.show_hint)
        self.solve = Tool('Solution', 'eye', self.show_solution)
        self.next = button('Next puzzle', self.load, 'primary')
        self.stats = label('', 'muted')
        self.list = MoveList()
        for w in (self.verdict, self.info, self.stats):
            self.side.addWidget(w)
        self.side.addWidget(self.list, 1)
        self.side.addStretch()
        self.walk()
        self.buttons(self.next, [self.hint, self.solve])
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self.reply)
        QShortcut(QKeySequence('Space'), self, activated=lambda: self.next.isVisible() and self.load())

    def start(self, theme, title, back):
        self.theme, self.back_to = theme, back
        self.set_title(title)
        self.apply_settings()
        self.bar.hide(); self.progress.hide()
        self.load()

    def load(self):
        self.timer.stop()
        r = self.app.store.get('puzzle_rating')
        self.p = self.app.puzzles.pick(self.theme, r, self.app.store.puzzles_seen())
        if not self.p:
            self.view.free = False
            self.verdict.show_kind(None, 'No puzzles left', 'You have solved everything on this theme.')
            return
        self.board = chess.Board(self.p['fen'])
        self.moves = [chess.Move.from_uci(u) for u in self.p['moves'].split()]
        self.i, self.failed, self.hinted, self.over = 0, False, False, False
        self.me = not self.board.turn
        self.set_flip(not self.me)
        self.view.set_arrows([])
        self.view.show_board(self.board)
        self.view.free = False
        self.view.side = self.me
        self.trail(self.board)
        self.next.hide(); self.hint.show(); self.solve.show()
        self.info.setText(f"Puzzle: {levels.show(self.p['rating'])}  ·  you: {levels.show(r)}")
        self.verdict.show_kind(None, f'{SIDE[self.me]} to move', coach.pick(('Something is hiding here. Can you find it?', 'One move is much better than all the others. Which one?', 'Look at checks and captures first. What do you see?'), self.board, self.moves[self.i]))
        ok, n = self.app.store.puzzle_stats()[::-1]
        self.stats.setText(f'{ok} of {n} puzzles solved' if n else '')
        self.timer.start(500)

    def resume(self):
        if not self.over and self.board.turn != self.me:
            self.timer.start(300)

    def reply(self):
        m = self.moves[self.i]
        self.board.push(m)
        self.i += 1
        self.view.show_board(self.board, m)
        self.view.free = not self.over
        self.trail(self.board)

    def on_move(self, move):
        want = self.moves[self.i]
        before = self.board.copy()
        t = before.copy()
        t.push(move)
        if move != want and not t.is_checkmate():
            self.score(False)
            self.view.show_board(t, move)
            self.view.set_badge(move.to_square, 'mistake')
            Mood.judge(False)
            self.verdict.show_kind('mistake', 'That is not it', coach.pick(coach.GRUMBLE[max(1, Mood.level)], before, move) + ' Try again, or let me show you the solution.')
            sound.play('wrong')
            self.view.free = False
            QTimer.singleShot(800, lambda b=before, p=self.p: p is self.p and not self.over and (self.view.show_board(b, b.peek()), setattr(self.view, 'free', True)))
            return
        self.board.push(move)
        self.i += 1
        self.view.set_arrows([])
        self.view.show_board(self.board, move)
        self.trail(self.board)
        kind = 'brilliant' if rating.is_sacrifice(before, move) else 'best'
        self.view.set_badge(move.to_square, kind)
        Mood.judge(True)
        text, asks = coach.comment(before, move, kind, detail=self.detail)
        self.verdict.show_lesson(kind, KINDS[kind][0], coach.lines(('You ' + coach.does(before, move)) if not self.board.is_checkmate() else text[0][1]) + text[1:], asks if self.i >= len(self.moves) else [])
        self.view.free = False
        if self.i >= len(self.moves) or self.board.is_game_over():
            self.score(not self.failed and not self.hinted)
            self.end()
            sound.right(Mood.streak)
        else:
            self.timer.start(1400 if kind == 'brilliant' and board.MOTION and self.view.speed else 550)      # let it shine

    def score(self, ok):
        """Only the first result counts for the puzzle level."""
        if self.failed or self.over:
            return
        self.failed = not ok
        s = self.app.store
        mine = s.get('puzzle_rating')
        n = s.puzzle_stats()[0]
        k = 40 if n < 30 else 20
        s.set('puzzle_rating', max(400, round(mine + k * (int(ok) - 1 / (1 + 10 ** ((self.p['rating'] - mine) / 400))))))
        s.puzzle_done(self.p['id'], ok)
        if ok:
            s.add_xp(5)
        self.info.setText(f"Puzzle: {levels.show(self.p['rating'])}  ·  you: {levels.show(s.get('puzzle_rating'))}")

    def end(self):
        self.over = True
        self.view.free = False
        self.hint.hide(); self.solve.hide(); self.next.show()

    def show_hint(self):
        if not self.view.free:
            return
        m = self.moves[self.i]
        self.hinted = True                  # the move itself is behind “Solution”
        self.score(False)
        sound.play('hint')
        self.verdict.show_kind(None, 'Hint', coach.hint(self.board, m))
        self.view.set_arrows([(m.from_square, m.from_square, HINT)])

    def show_solution(self):
        if self.over or not self.view.free:
            return
        self.score(False)
        b, sans = self.board.copy(), []
        for m in self.moves[self.i:]:
            sans.append(b.san(m))
            b.push(m)
        m = self.moves[self.i]
        self.view.set_arrows([(m.from_square, m.to_square, MARK)])
        self.verdict.show_lesson(None, 'Solution', coach.lines(f'It goes {names.san_line(sans, self.board.ply())}.', coach.own(coach.that(self.board, m))), coach.comment(self.board, m, detail=self.detail)[1])
        self.end()

    def leave(self):
        self.timer.stop()
        self.over = True
        super().leave()


# ---------------------------------------------------------------- game

class PlayScreen(BoardScreen):
    """A game against Stockfish in which each of your moves is rated."""
    def __init__(self, app):
        super().__init__(app)
        self.task = label('', 'muted')
        self.verdict = CoachPanel(app)
        self.list = MoveList()
        self.list.jump.connect(self.peek)
        self.hint = Tool('Hint', 'Principles', self.show_hint)
        self.undo = Tool('Take back', 'undo', self.take_back)
        self.again = Tool('Restart', 'again', self.restart)
        self.review = button('Review game', self.to_review, 'primary')
        for w in (self.task, self.verdict):
            self.side.addWidget(w)
        self.side.addWidget(self.list, 1)
        self.side.addStretch()
        self.at = 0                 # the position on the board, counted in moves
        self.buttons(self.review, arrows(self.peek, lambda: self.at, self.n), [self.hint, self.undo, self.again])
        for k, fn in (('Left', lambda: self.peek(self.at - 1)), ('Right', lambda: self.peek(self.at + 1)), ('Home', lambda: self.peek(0)), ('End', lambda: self.peek(self.n()))):
            QShortcut(QKeySequence(k), self, activated=fn)

    def start(self, board, side, title, text='', goal=None, elo=3200, tag=None, back=None):
        self.args = (board.copy(), side, title, text, goal, elo, tag, back)
        self.origin, self.me, self.goal, self.elo, self.tag, self.back_to = board.copy(), side == 'w', goal, elo, tag, back
        self.set_title(title)
        self.task.setText(text)
        self.task.setVisible(bool(text))
        self.apply_settings()
        self.progress.hide()
        self.set_flip(not self.me)
        self.view.side = self.me
        you, foe = ('You', levels.show(self.app.elo())), ('Stockfish', 'Full strength' if elo >= 3000 else levels.show(elo))
        self.desk.players(*((you, foe) if self.me else (foe, you)))
        self.restart()
        sound.play('start')

    def restart(self):
        self.engine.cancel(self)
        self.board = self.origin.copy()
        self.marks, self.losses, self.infos, self.over = {}, {}, {}, False
        self.review.hide()
        self.close_result()
        self.again.setText('Restart')
        self.hint.setEnabled(True); self.undo.setEnabled(True)
        goal = {'win': 'Goal: win', 'draw': 'Goal: hold the draw'}.get(self.goal, 'Good luck')
        self.verdict.show_kind(None, goal, '' if self.engine.ok else MISSING)
        self.show_pos()
        self.turn()

    def n(self):
        return len(self.board.move_stack) - len(self.origin.move_stack)

    def show_pos(self):
        if not self.over:
            self.no_hint()
        last = self.board.peek() if self.board.move_stack else None
        self.view.show_board(self.board, last)
        b, sans = self.origin.copy(), []
        for m in self.board.move_stack[len(self.origin.move_stack):]:
            sans.append(b.san(m))
            b.push(m)
        self.sans, self.at = sans, len(sans)
        self.list.show_moves(sans, self.marks, len(sans), self.origin.ply())

    def turn(self):
        """Next side to move."""
        self.view.set_arrows([])
        if self.check_end():
            return
        n = self.n()
        if self.board.turn == self.me:
            self.view.free = True

            def got(info):
                self.infos[n] = info
                self.bar.set(info.cp, self.view.flip)
                s, was = 1 if self.me else -1, self.infos.get(n - 1)
                if new and was and self.detail != 'off' and rating.expected(s * info.cp) - rating.expected(s * was.cp) >= .1:
                    self.verdict.add('', 'Psst, that reply was weak. This is your chance, punish it!', None)
                self.check_goal(info)
            new = n not in self.infos
            if n in self.infos:
                got(self.infos[n])
            else:
                self.engine.ask(self.board, got, self.app.store.get('think'), 2, self)
        else:
            self.view.free = False
            self.engine.play(self.board, self.elo, self.reply, self)

    def reply(self, move):
        before = self.board.copy()
        self.board.push(move)
        self.show_pos()
        if self.detail != 'off':
            self.verdict.add('', coach.answered(before, move, 'Stockfish'), None, asks=coach.next_step(self.board, self.me))
        self.turn()

    def on_move(self, move):
        before, n = self.board.copy(), self.n()
        self.board.push(move)
        self.view.free = False
        self.show_pos()
        if not self.engine.ok:
            self.verdict.show_kind(None, 'No engine', MISSING)
            self.view.free = True
            self.view.side = None
            return

        def after(info):
            self.infos[n + 1] = info
            self.bar.set(info.cp, self.view.flip)
            pre = self.infos.get(n)
            if pre:
                self.judge(before, move, pre, info, n)
            self.turn()

        def pre_ready(info):
            self.infos[n] = info
            self.engine.ask(self.board, after, self.app.store.get('think'), 1, self)
        if n in self.infos:
            pre_ready(self.infos[n])
        else:
            self.engine.cancel(self)
            self.engine.ask(before, pre_ready, self.app.store.get('think'), 2, self)

    def judge(self, before, move, pre, info, n):
        prev = 0.0
        if n - 1 in self.infos:
            s = 1 if self.me else -1
            prev = max(0, rating.expected(s * pre.cp) - rating.expected(s * self.infos[n - 1].cp))
        kind, loss = rating.classify(before, move, pre.cp, info.cp, pre.best, pre.second, self.app.book.in_book(before, move), prev)
        self.marks[n], self.losses[n] = kind, loss
        self.show_pos()
        self.view.set_badge(move.to_square, kind)
        Mood.rate(kind)
        self.verdict.show_lesson(kind, f'{names.san(before.san(move))}: {KINDS[kind][0]}', *coach.comment(before, move, kind, pre, info, self.detail, level=Mood.level))

    def check_goal(self, info):
        if self.over or not self.goal or self.n() < 2:
            return
        s = 1 if self.me else -1
        if self.goal == 'draw' and self.n() >= 40 and s * info.cp > -120:
            self.end(True, 'Draw held', 'The position is still level. Task solved.')
        elif self.goal == 'win' and 'Basic mates' not in (self.tag or '') and s * info.cp > 900 \
                and self.board.pieces(chess.QUEEN, self.me) and not self.board.pieces(chess.QUEEN, not self.me) \
                and not self.origin.pieces(chess.QUEEN, self.me):
            self.end(True, 'Won', 'You have a new queen. The rest is technique.')

    def check_end(self):
        t = terminal(self.board)
        if not t and not self.board.is_game_over():
            return False
        if self.board.is_checkmate():
            won = self.board.turn != self.me
            self.end(won, 'Checkmate. You win!' if won else 'Checkmate. You lose.', '')
        else:
            why = ('Stalemate' if self.board.is_stalemate() else 'Threefold repetition' if self.board.is_repetition(3) else
                   'Insufficient material' if self.board.is_insufficient_material() else 'Fifty-move rule')
            self.end(self.goal != 'win', 'Draw', why + '.')
        return True

    def end(self, ok, head, text):
        if self.over:
            return
        self.over = True
        self.view.free = False
        self.engine.cancel(self)
        acc = rating.accuracy(list(self.losses.values()))
        mate, draw, xp, remark = self.board.is_checkmate(), head == 'Draw', 0, ''
        kinds = list(self.marks.values())
        counts = [(k, kinds.count(k)) for k in rating.ORDER if k in kinds]
        if self.tag and ok:
            self.app.store.endgame_done(self.tag.split('|')[-1], ok)
        if len(self.losses) >= 3 or (self.goal and ok):
            xp = 15 if ok else 5
            self.app.store.add_xp(xp)
        if acc is not None and self.detail != 'off':
            remark = coach.summary(self.marks, self.losses, self.sans, self.me)
        said = 'What a game! I would jump over two pawns for you.' if ok and mate else 'Good work.' if ok else 'Chin up. Every loss teaches you more than a win.'
        self.verdict.show_kind(None, head, '\n'.join(x for x in (said, text, remark) if x))
        sound.play('draw' if draw else 'finish' if ok else 'end', 350)
        self.verdict.avatar.act('win' if ok else 'sad')
        self.again.setText('Play again')
        n, whole = sum(self.origin.turn == self.me if i % 2 == 0 else self.origin.turn != self.me for i in range(self.n())), self.origin.root() == chess.Board()
        by = f'Checkmate in {n} move{"" if n == 1 else "s"}' if mate else text.rstrip('.') if draw else f'{head}. {text}'.rstrip('.')
        gem = next((i for k in ('brilliant', 'great') for i, m in self.marks.items() if m == k), None)
        notes = [said, f'Your finest move: {names.san(self.sans[gem])}.' if gem is not None else '', remark]
        self.show_result(1500 if kinds and list(self.marks.values())[-1] == 'brilliant' else 900, head='You win!' if ok and not draw else 'Draw' if draw else 'Not this time',
                         text=by + (f'  ·  {self.title.text()}' if self.goal or self.title.text() != 'Game against Stockfish' else ''), mood='win' if ok and (not draw or self.goal) else 'draw' if draw else 'loss',
                         accuracy=acc, counts=counts, note=' '.join(x for x in notes if x), points=xp,
                         buttons=((('Review game', self.to_review),) if whole else ()) + (('Play again', self.restart), ('See the board', None)))
        self.hint.setEnabled(False); self.undo.setEnabled(False)
        self.review.setVisible(self.origin.root() == chess.Board())

    def show_hint(self, waited=0):
        n, i = self.n(), self.infos.get(self.n())
        if not self.view.free:
            return
        if i and i.best:
            self.give_hint(n, self.board, i.best)
        elif not self.engine.ok:
            self.verdict.show_kind(None, 'No hint', MISSING)
        elif waited < 40:                   # the engine is still looking
            if not waited:
                self.verdict.show_kind(None, 'Hint', 'Let me think …')
            QTimer.singleShot(250, lambda: self.n() == n and self.isVisible() and self.show_hint(waited + 1))

    def take_back(self):
        if self.over or self.n() < 1:
            return
        self.engine.cancel(self)
        while self.n():
            self.board.pop()
            if self.board.turn == self.me:
                break
        n = self.n()
        for d in (self.marks, self.losses, self.infos):
            for k in [k for k in d if k >= n and not (d is self.infos and k == n)]:
                del d[k]
        self.show_pos()
        sound.play('undo')
        self.verdict.show_kind(None, 'Taken back', '')
        self.turn()

    def peek(self, i):
        """Look at an earlier position; a click on the last move leads back."""
        if not 0 <= i <= self.n() or i == self.at:
            return
        self.at, b = i, self.origin.copy()
        self.view.set_arrows([])
        if not self.over:
            self.no_hint()
        for m in self.board.move_stack[len(self.origin.move_stack):][:i]:
            b.push(m)
        live = i == self.n()
        self.view.show_board(b, b.peek() if b.move_stack else None)
        self.view.free = live and not self.over and self.board.turn == self.me
        if i - 1 in self.marks:
            self.view.set_badge(b.peek().to_square, self.marks[i - 1])
        self.list.show_moves(self.sans, self.marks, i, self.origin.ply())

    def resume(self):
        if not self.over:
            self.turn()

    def to_review(self):
        self.app.explore([m.uci() for m in self.board.move_stack], self.title.text(), not self.me, self.back_to, rate=True)


# ---------------------------------------------------------------- explorer and analysis

class ExplorerScreen(BoardScreen):
    def __init__(self, app):
        super().__init__(app)
        self.name = label('', 'h2')
        self.sub = label('', 'muted')
        self.table = Tree(['Move', 'Masters', 'Lichess', 'W / D / L %', 'Eval'], (52, 62, 58, 0, 48), 3)
        self.table.setRootIsDecorated(False)
        self.table.setMinimumHeight(130)
        self.table.setItemDelegateForColumn(3, WdlDelegate(self.table))
        self.table.itemClicked.connect(lambda it: self.on_move(chess.Move.from_uci(it.data(0, Qt.ItemDataRole.UserRole))))
        self.verdict = CoachPanel(app, 200)
        self.list = MoveList()
        self.list.jump.connect(self.goto)
        self.list.setMinimumHeight(96)
        self.engine_line = label('', 'muted')
        self.note = QTextBrowser()
        self.note.setMaximumHeight(104); self.note.setMinimumHeight(46)
        self.note.setAccessibleName('Explanation from Wikibooks')
        self.note.setOpenLinks(False)
        self.note.anchorClicked.connect(lambda u: open_url(u.toString()))
        self.vars = button('', self.show_variations, 'link')
        for w in (self.name, self.sub, self.vars, self.verdict, self.list):
            self.side.addWidget(w)
        self.side.addWidget(self.table, 1)
        for w in (self.engine_line, self.note):
            self.side.addWidget(w)
        self.rate_btn = Tool('Rate the game', 'star', self.rate_all)
        self.buttons(None, arrows(self.goto, lambda: self.cur, lambda: len(self.moves)), [Tool('Flip', 'flip', self.turn_board), self.rate_btn],
                     [button('Train White', lambda: self.train('w')), button('Train Black', lambda: self.train('b')), button('Play here', self.spar)])
        self.desk.full = True
        for k, fn in (('Left', lambda: self.goto(self.cur - 1)), ('Right', lambda: self.goto(self.cur + 1)),
                      ('Home', lambda: self.goto(0)), ('End', lambda: self.goto(len(self.moves)))):
            QShortcut(QKeySequence(k), self, activated=fn)
        self.view.free = True

    def start(self, ucis, title, flip, back, at=None, rate=False):
        self.engine.cancel(self)
        self.back_to = back
        self.set_title(title)
        self.apply_settings()
        self.progress.hide()
        self.moves = [chess.Move.from_uci(u) for u in ucis]
        self.infos, self.marks, self.rating_all = {}, {}, False
        self.set_flip(flip)
        self.view.side = None
        self.cur = len(self.moves) if at is None else at
        self.show_pos()
        if rate:
            self.rate_all()

    def board_at(self, n):
        b = chess.Board()
        for m in self.moves[:n]:
            b.push(m)
        return b

    def show_variations(self):
        self.app.show_directory(' '.join(m.uci() for m in self.moves[:self.cur]), self.name.text())

    def goto(self, n):
        n = max(0, min(len(self.moves), n))
        if n == self.cur:
            return
        self.cur = n
        self.show_pos()

    def on_move(self, move):
        if move not in self.board.legal_moves:
            return
        if self.cur < len(self.moves) and self.moves[self.cur] == move:
            return self.goto(self.cur + 1)
        self.moves = self.moves[:self.cur] + [move]
        for d in (self.infos, self.marks):
            for k in [k for k in d if k > self.cur or (d is self.marks and k >= self.cur)]:
                del d[k]
        self.cur += 1
        self.rating_all = False
        self.show_pos()

    def show_pos(self):
        b = self.board = self.board_at(self.cur)
        self.view.show_board(b, b.peek() if self.cur else None)
        self.view.set_arrows([])
        nm = self.app.book.name_for(b)
        self.name.setText(names.pretty(nm[1]) if nm else 'Starting position' if not self.cur else 'No name')
        lv = self.app.book.level_for(b)
        self.sub.setText('  ·  '.join(([nm[0]] if nm else []) + ([levels.show(lv[0])] if lv else [])))
        self.sub.setToolTip(f'Seen in {lv[1]:,} of {int(self.app.book.meta("elo_games")):,} Lichess games.' if lv else '')
        nv = self.app.book.below([m.uci() for m in self.moves[:self.cur]]) if self.cur else 0
        self.vars.setText(f'{nv:,} named variation{"s" if nv != 1 else ""} from here')
        self.vars.setVisible(bool(nv))
        note = self.app.book.note(b)
        self.note.setVisible(bool(note))
        self.has_note = bool(note)
        if note:
            url = 'https://en.wikibooks.org/wiki/' + note[0].replace(' ', '_')
            self.note.setHtml('<p>' + '</p><p>'.join(html.escape(note[1]).split('\n\n')) + f'</p><p><a href="{html.escape(url)}" style="color:{T["accent"]}">Wikibooks</a>, CC BY-SA 4.0</p>')
        self.table.clear()
        ms = self.app.book.moves_old(b)
        side = 'w' if b.turn else 'b'
        own = self.app.store.override(key(b), side)
        for e, old in ms:
            rare = not games(e) and not e.li and sum(old)
            it = QTreeWidgetItem([names.san(e.san), f'{sum(old)} old' if rare else short(games(e)), short(e.li), '', fmt(e.cp)])
            it.setData(0, Qt.ItemDataRole.UserRole, e.uci)
            it.setData(3, Qt.ItemDataRole.UserRole, old if rare else (e.w, e.d, e.l))
            c = b.copy(stack=False)
            c.push_uci(e.uci)
            n = self.app.book.name(key(c))
            tip = (names.pretty(n[1]) if n else '') + ('\nMy repertoire move' if own == e.uci else '') + ('\nImported book' if e.src & SRC_USER else '') + (f'\nPlayed in {sum(old)} historical game{"s" if sum(old) > 1 else ""}' if sum(old) else '') + ('\n' + e.comment if e.comment else '')
            for col in range(5):
                it.setToolTip(col, tip.strip())
            if own == e.uci:
                f = it.font(0); f.setBold(True); it.setFont(0, f)
            self.table.addTopLevelItem(it)
        if not ms:
            it = QTreeWidgetItem(['The book ends here.'])
            it.setFlags(Qt.ItemFlag.NoItemFlags)
            self.table.addTopLevelItem(it)
            it.setFirstColumnSpanned(True)
        self.paint_line()
        self.engine_line.setText('' if self.engine.ok else MISSING)
        if self.rating_all:
            if self.cur in self.infos:
                self.show_info(self.infos[self.cur])
            self.show_mark()
            return
        self.engine.cancel(self)
        n = self.cur
        if n in self.infos:
            self.got(n, self.infos[n])
            return
        cp, best = self.app.book.pos(key(b))
        if cp is not None:
            self.bar.set(cp, self.view.flip)
        if n and n - 1 not in self.infos:
            self.engine.ask(self.board_at(n - 1), lambda i: self.infos.__setitem__(n - 1, i), self.app.store.get('think'), 2, self)
        self.engine.ask(b, lambda i: self.got(n, i), self.app.store.get('think') * 1.5, 2, self)
        self.show_mark()

    def resume(self):
        self.show_pos()

    def paint_line(self):
        b, sans = chess.Board(), []
        for m in self.moves:
            sans.append(b.san(m))
            b.push(m)
        self.sans = sans
        self.list.show_moves(sans, self.marks, self.cur)

    def show_info(self, info):
        self.bar.set(info.cp, self.view.flip)
        if info.pv:
            b, s = self.board.copy(), []
            for m in info.pv[:7]:
                s.append(b.san(m))
                b.push(m)
            self.engine_line.setText(f'{fmt(info.cp)}  {names.san_line(s, self.board.ply())}')

    def got(self, n, info):
        self.infos[n] = info
        if n == self.cur:
            self.show_info(info)
        self.mark(n)
        self.show_mark()

    def mark(self, n):
        """Rate move n (counted from 1) once the scores before and after it are known."""
        if n < 1 or n - 1 in self.marks or n not in self.infos or n - 1 not in self.infos:
            return
        b, m = self.board_at(n - 1), self.moves[n - 1]
        pre, post = self.infos[n - 1], self.infos[n]
        s = 1 if b.turn else -1
        prev = max(0, rating.expected(s * pre.cp) - rating.expected(s * self.infos[n - 2].cp)) if n - 2 in self.infos else 0
        self.marks[n - 1] = rating.classify(b, m, pre.cp, post.cp, pre.best, pre.second, self.app.book.in_book(b, m), prev)[0]
        self.paint_line()

    def show_mark(self):
        k = self.marks.get(self.cur - 1) if self.cur else None
        if not k:
            self.verdict.show_kind(None, '', '')
            self.verdict.hide()
            return
        m, b = self.moves[self.cur - 1], self.board_at(self.cur - 1)
        self.view.set_badge(m.to_square, k)
        pre, post = self.infos.get(self.cur - 1), self.infos.get(self.cur)
        if k in coach.BAD and pre and pre.best:
            self.view.set_arrows([(pre.best.from_square, pre.best.to_square, MARK)])
        text, asks = coach.comment(b, m, k, pre, post, self.detail, mine=False)
        self.verdict.show_lesson(k, f'{names.san(b.san(m))}: {KINDS[k][0]}', text, asks)
        self.verdict.show()
        self.note.setVisible(self.has_note and k == 'book')     # a real game comment matters more than the reference text

    def rate_all(self):
        if not self.engine.ok or not self.moves:
            return
        self.engine.cancel(self)
        self.rating_all = True
        todo = [n for n in range(len(self.moves) + 1) if n not in self.infos]
        self.left = len(todo)
        self.progress.set(0); self.progress.show()
        total = len(todo)

        def one(n, info):
            self.infos[n] = info
            self.left -= 1
            self.mark(n); self.mark(n + 1)
            self.progress.set(1 - self.left / max(1, total))
            if n == self.cur:
                self.show_info(info)
            if self.left == 0:
                self.summary()
        for n in todo:
            self.engine.ask(self.board_at(n), lambda i, n=n: one(n, i), max(0.1, self.app.store.get('think') / 2), 2, self)
        if not todo:
            self.summary()

    def summary(self):
        self.progress.hide()
        self.rating_all = False
        acc = {True: [], False: []}
        for n in range(1, len(self.moves) + 1):
            w = n % 2 == 1
            s = 1 if w else -1
            acc[w].append(max(0, rating.expected(s * self.infos[n - 1].cp) - rating.expected(s * self.infos[n].cp)))
        f = lambda v: rating.accuracy(v) or '–'
        self.sub.setText(f'Accuracy: White {f(acc[True])} %, Black {f(acc[False])} %')
        self.show_mark()

    def train(self, side):
        self.app.open_line([m.uci() for m in self.moves[:self.cur]], side)

    def spar(self):
        self.app.play(self.board, 'w' if self.board.turn else 'b', 'From here: ' + self.name.text(), back=self.back_to, elo=self.app.store.get('level'))


# ---------------------------------------------------------------- guess the move

class GuessScreen(BoardScreen):
    ROUNDS = 8

    def __init__(self, app):
        super().__init__(app)
        self.info = label('', 'muted')
        self.verdict = CoachPanel(app)
        self.next = button('Continue', self.advance, 'primary')
        self.list = MoveList()
        for w in (self.verdict, self.info):
            self.side.addWidget(w)
        self.side.addWidget(self.list, 1)
        self.walk()
        self.hint = Tool('Hint', 'Principles', lambda: self.view.free and self.give_hint(self.round, self.board, self.moves[self.at]))
        self.buttons(self.next, [self.hint])
        self.side.addStretch()
        QShortcut(QKeySequence('Space'), self, activated=lambda: self.next.isVisible() and self.advance())

    def start(self, back):
        self.back_to = back
        self.set_title('Guess the move')
        self.next.setText('Continue')
        self.apply_settings()
        for _ in range(60):
            g = self.app.book.random_game()
            mv = self.app.book.game_moves(g[0]).split()
            if g[5] != 1 and len(mv) >= 24 + self.ROUNDS * 2:
                break
        self.moves = [chess.Move.from_uci(u) for u in mv]
        self.me = g[5] == 0
        self.at = 20 + random.randrange(0, max(1, min(20, len(mv) - 22 - self.ROUNDS * 2)))
        if (self.at % 2 == 0) != self.me:
            self.at += 1
        self.round, self.losses, self.hits = 0, [], 0
        self.info.setText(f'{g[1]} – {g[2]}, {g[7]} {g[6]}')
        self.board = push_all(mv[:self.at])
        self.set_flip(not self.me)
        self.view.side = self.me
        self.desk.players((g[1], 'White'), (g[2], 'Black'))
        self.ask()

    def ask(self):
        self.pre = None
        self.progress.set(self.round / self.ROUNDS)
        self.next.hide(); self.hint.show(); self.no_hint()
        self.view.set_arrows([])
        self.view.show_board(self.board, self.board.peek())
        self.view.free = True
        self.trail(self.board)
        self.verdict.show_kind(None, 'Which move was played?', f'{SIDE[self.me]} won this game, so put yourself in the winner’s place. What would you play? This is position {self.round + 1} of {self.ROUNDS}.')
        cur = self.round
        self.engine.ask(self.board, lambda i: cur == self.round and (setattr(self, 'pre', i), self.bar.set(i.cp, self.view.flip)), self.app.store.get('think'), 2, self)

    def on_move(self, move):
        self.view.free = False
        real = self.moves[self.at]
        before = self.board.copy()
        after = before.copy()
        after.push(move)
        self.view.show_board(after, move)
        hit = move == real
        self.hint.hide()
        self.hits += hit and not (self.hinted and self.hinted[1] == 2)      # a move that was shown does not count
        if hit:
            sound.right(Mood.streak + 1)
        head = 'Exactly what was played' if hit else f'The game went {names.san(before.san(real))}'
        text, asks = coach.comment(before, real, detail=self.detail)
        why = coach.lines(('You think like a master! You ' + coach.does(before, real)) if hit else f'The master chose {names.san(before.san(real))}. {coach.that(before, real)}') + text[1:]
        self.verdict.show_lesson(None, head, why, asks)
        self.next.show()
        if not hit:
            self.view.set_arrows([(real.from_square, real.to_square, MARK)])

        def rate(post):
            if not self.pre:
                return
            k, loss = rating.classify(before, move, self.pre.cp, post.cp, self.pre.best, self.pre.second)
            self.losses.append(loss)
            self.stamp(move.to_square, k)
            Mood.rate(k)
            self.verdict.show_lesson(k, head, why + ([] if hit else coach.yours(before, move, k, post)), asks)
        self.engine.ask(after, rate, self.app.store.get('think'), 1, self)

    def advance(self):
        if self.round >= self.ROUNDS:
            return self.leave()
        self.engine.cancel(self)
        self.round += 1
        for m in self.moves[self.at:self.at + 2]:
            self.board.push(m)
        self.at += 2
        if self.round < self.ROUNDS and self.at < len(self.moves):
            return self.ask()
        self.round = self.ROUNDS
        self.progress.set(1)
        acc = rating.accuracy(self.losses)
        xp = 10 + self.hits
        self.app.store.add_xp(xp)
        self.view.set_arrows([])
        self.view.show_board(self.board, self.board.peek())
        self.trail(self.board)
        self.verdict.show_kind(None, 'Finished', f'You found {self.hits} of {self.ROUNDS} master moves.' + (f'\nAccuracy {acc} %' if acc else '') + f'\n+{xp} points')
        sound.play('finish')
        self.verdict.avatar.act('win')
        self.next.setText('Done')
        self.next.show()


# ---------------------------------------------------------------- principles

class PrincipleScreen(BoardScreen):
    """One basic principle: the learner makes the moves of one side, the coach says why each one is played."""
    def __init__(self, app):
        super().__init__(app)
        self.info = label('', 'muted')
        self.verdict = CoachPanel(app, 420)
        self.list = MoveList()
        self.list.setMaximumHeight(110)
        self.list.jump.connect(self.goto)
        self.hint = Tool('Hint', 'Principles', self.show_hint)
        self.other = button('Next principle', self.following, 'primary')
        self.again = Tool('Start again', 'again', lambda: self.start(self.key, self.back_to))
        self.train = Tool('Practise this', 'Puzzles', self.practise)
        self.skip = button('Skip to the next principle', self.following, 'link')
        for w in (self.verdict, self.info):
            self.side.addWidget(w)
        self.buttons(self.other, [self.hint, self.train, self.again])
        self.side.addWidget(self.list)
        self.side.addWidget(self.skip)
        self.side.addStretch()
        self.timer = QTimer(self, singleShot=True)
        for k, fn in (('Left', lambda: self.goto(self.cur - 1)), ('Right', lambda: self.goto(self.cur + 1)), ('Space', lambda: self.ended and self.following())):
            QShortcut(QKeySequence(k), self, activated=fn)

    def after(self, ms, fn):
        self.timer.stop()
        try:
            self.timer.timeout.disconnect()
        except TypeError:
            pass
        self.timer.timeout.connect(fn)
        self.timer.start(ms)

    def start(self, k, back):
        self.timer.stop()
        self.key, self.back_to = k, back
        _, group, level, title, self.text, start, moves, self.caption, self.target, side, self.why = principles.BY_KEY[k]
        self.set_title(title)
        self.info.setText(f'{group}  ·  {levels.show(level)}')
        self.apply_settings()
        self.bar.hide(); self.progress.show()
        b = chess.Board(start) if '/' in start else chess.Board()
        if '/' not in start:
            for s in start.split():
                b.push_san(s)
        self.first, self.moves, self.sans = b.copy(), [], moves.split()
        self.path = [b.copy()]              # the position after each move
        for s in self.sans:
            self.moves.append(b.parse_san(s))
            b.push(self.moves[-1])
            self.path.append(b.copy())
        self.me = side == 'w'
        self.set_flip(not self.me)
        self.train.setVisible(bool(self.target))
        self.at = self.misses = 0           # moves made so far, wrong tries at this move
        self.cur = -1
        self.no_hint()
        self.goto(0)
        if not self.mine:
            self.after(1500, self.reply)

    @property
    def ended(self):
        return self.at == len(self.moves)

    @property
    def mine(self):
        """It is the learner's turn at the furthest point."""
        return not self.ended and self.path[self.at].turn == self.me

    def goto(self, n):
        """Show the position after n moves; only at the furthest one the learner can move."""
        n = max(0, min(self.at, n))
        if n == self.cur:
            return
        self.cur = n
        b = self.path[n]
        self.no_hint()
        self.view.set_arrows([])
        self.view.show_board(b, self.moves[n - 1] if n else None)
        if n and self.path[n - 1].turn == self.me:
            self.view.set_badge(self.moves[n - 1].to_square, 'best')
        self.view.free = n == self.at and self.mine
        self.list.show_moves(self.sans[:self.at], cur=n, start=self.first.ply())
        self.list.setVisible(self.at > 0)
        self.progress.set(self.at / len(self.moves))
        for w, on in ((self.hint, not self.ended), (self.other, self.ended), (self.again, self.at > 0), (self.train, self.ended and bool(self.target)), (self.skip, not self.ended)):
            w.setVisible(on)
        self.hint.setEnabled(self.view.free)
        self.tell()

    def because(self, i):
        b = self.path[i]
        san = names.san(self.sans[i])
        return '', (f'You played {san}. ' if b.turn == self.me else f'{SIDE[b.turn]} answers {san}. ') + names.moves_in(self.why[i]), None

    def tell(self):
        n, rows = self.cur, []
        if n:
            if n > 1 and self.path[n - 1].turn != self.me:
                rows.append(self.because(n - 2))
            rows.append(self.because(n - 1))
        else:
            rows.append(('', names.moves_in(self.text), None))
        head = self.title.text()
        if n == len(self.moves):
            rows.append(('', 'Now look at the board. ' + names.moves_in(self.caption), None))
        elif n == self.at and self.mine:
            rows.append(('', f'You have {"White" if self.me else "Black"}. Which move follows this rule?' if n < 2 else 'How do you go on?', None))
        if n and n == self.at and self.path[n - 1].turn == self.me:
            head = 'Well done' if self.ended else praise()
        self.verdict.show_lesson(None, head, rows)

    def on_move(self, move):
        before, want = self.path[self.at], self.moves[self.at]
        if move == want:
            Mood.judge(True)
            sound.right(Mood.streak)
            self.advance()
            return
        self.misses += 1
        Mood.judge(False)
        sound.play('wrong')
        after = before.copy()
        after.push(move)
        self.view.free = False
        self.view.show_board(after, move)
        self.view.set_badge(move.to_square, 'mistake' if coach.principle(before, move, False) else 'inaccuracy')
        broken = coach.principle(before, move, False)
        self.verdict.show_lesson(None, 'Not this one', [
            ('', coach.pick(coach.GRUMBLE[max(1, Mood.level)], before, move) + ' ' + (broken[1] if broken else f'With {names.san(before.san(move))} you {coach.does(before, move)} But I want to show you something else here.'), broken[0] if broken and broken[0] != self.key else None),
            ('', coach.hint(before, want) if self.misses < 2 else 'Look at the arrow. Play that move, then I will tell you why.', None)], [(coach.SORRY, coach.pick(coach.CALM, before, move), None)] if Mood.level >= 2 else [])
        self.after(1000, self.back_again)

    def back_again(self):
        b, m = self.path[self.at], self.moves[self.at]
        self.view.show_board(b, self.moves[self.at - 1] if self.at else None)
        self.view.set_arrows([(m.from_square, m.to_square, MARK)] if self.misses > 1 else [])
        self.view.free = True

    def advance(self):
        self.at += 1
        self.misses = 0
        self.no_hint()
        self.goto(self.at)
        if self.ended:
            self.finish()
        elif not self.mine:
            self.after(1300, self.reply)

    def reply(self):
        if not self.ended and not self.mine:
            self.advance()

    def finish(self):
        known = self.app.store.get('principles') or []
        xp = 2 if self.key in known else 10
        if self.key not in known:
            self.app.store.set('principles', known + [self.key])
        self.app.store.add_xp(xp)
        self.verdict.run.setText(f'+{xp} points')
        self.verdict.run.show()
        self.verdict.avatar.act('win')
        self.other.setFocus()

    def show_hint(self):
        if self.view.free:
            self.give_hint(self.at, self.path[self.at], self.moves[self.at])

    def resume(self):
        if not self.ended:
            self.after(500, self.back_again if self.mine else self.reply)

    def leave(self):
        self.timer.stop()
        super().leave()

    def practise(self):
        self.timer.stop()
        self.app.practise(self.target, self.title.text())

    def following(self):
        ks = [p[0] for p in principles.LIST]
        self.start(ks[(ks.index(self.key) + 1) % len(ks)], self.back_to)
