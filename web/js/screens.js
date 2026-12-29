// Screens with a board: lesson, puzzles, game, explorer, guess the move, principles.
import { Pos, play, playSan, fromUci, uci, same, QUEEN } from './rules.js';
import { KINDS, classify, expected, accuracy, fmt, isSacrifice } from './rating.js';
import { terminal } from './engine.js';
import { games, USER } from './book.js';
import { Board, HINT, MARK, conf, code } from './board.js';
import { h, button, link, out, tool, arrows, Coach, Moves, mood, praise, result } from './ui.js';
import * as names from './names.js';
import { dots, strength } from './pages.js';
import * as coach from './coach.js';
import * as sound from './sound.js';

const NOENGINE = 'The engine could not start in this browser. Moves are not rated.';
const VALUES = [1, 3, 3, 5, 9];      // pawn to queen
const short = n => !n ? '–' : n < 10000 ? String(n) : `${Math.floor(n / 1000)}k`;
const loss = (white, a, b) => { const s = white ? 1 : -1; return Math.max(0, expected(s * a.cp) - expected(s * b.cp)); };

export class Screen {
  constructor(app, title, back) {
    mood.enter(this.place = `${this.constructor.name} ${title}`);
    this.app = app; this.back = back; this.store = app.store; this.engine = app.engine; this.book = app.book; this.token = {};
    this.view = new Board(m => this.onMove(m)); this.coach = new Coach(app); this.detail = app.store.get('coach');
    this.side = h('div', { class: 'flow' }); this.deck = h('div', { class: 'deck' }); this.meter = h('div', { class: 'meter', hidden: true }, h('i'), h('span'));
    this.bar = h('div', { class: 'bar thin', hidden: true }, h('i')); this.ret = button('Back to your move', () => this.look(), 'primary'); this.ret.hidden = true;
    const out = tool('', 'back', () => this.leave()); out.title = 'Back'; out.setAttribute('aria-label', 'Back');
    this.stand = h('div', { class: 'stand' }, h('div', { class: 'boardbox' }, this.meter, this.view.el, this.grip()));
    this.el = h('section', { class: 'play table' }, this.stand, h('div', { class: 'side' }, h('header', null, out, h('h1', null, title), h('span', { class: 'steps' }, button('−', () => this.grow(-10), '', { 'aria-label': 'Smaller board', title: 'Smaller board' }), button('+', () => this.grow(10), '', { 'aria-label': 'Larger board', title: 'Larger board' }))), this.bar, this.side, this.deck));
  }
  /** The buttons at the foot of the panel: the next step, and under it a row for each list of tools. */
  buttons(main, ...rows) { this.deck.append(...(main ? [h('div', { class: 'main' }, main, this.ret)] : []), ...rows.map(r => Array.isArray(r) ? h('div', { class: 'tools' }, r) : r)); }
  /** A strip for each player, over and under the board: name, what has been captured, and the lead in material. people: [name, small text] for White and Black */
  players(people) {
    this.el.classList.add('duel'); this.strips?.forEach(s => s.remove());
    const make = w => { const s = h('div', { class: 'strip' }, h('i', { class: w ? 'who w' : 'who b' }, h('img', { src: conf.url(w ? 'wK' : 'bK'), alt: '' })), h('b', null, people[w ? 0 : 1][0]), h('small', null, people[w ? 0 : 1][1]), h('span', { class: 'loot' })); s.white = w; return s; };
    const low = !this.view.flip; this.strips = [make(!low), make(low)]; this.stand.prepend(this.strips[0]); this.stand.append(this.strips[1]);
    this.view.seen = pos => {
      const first = pos.path()[0], n = (p, k, w) => p.pieces(k, w).length, sum = w => VALUES.reduce((a, v, k) => a + v * n(pos, k + 1, w), 0), lead = sum(true) - sum(false);
      for (const s of this.strips) {
        const foe = !s.white, lost = VALUES.map((_, k) => n(first, k + 1, foe) - n(pos, k + 1, foe)); lost[0] += lost.slice(1).reduce((a, x) => a + Math.min(0, x), 0);     // a promoted pawn was not captured
        const more = s.white ? lead : -lead;
        s.lastChild.replaceChildren(...lost.flatMap((x, k) => x > 0 ? [h('span', null, [...Array(x)].map(() => h('img', { src: conf.url(code(k + 1 + (foe ? 0 : 8))), alt: '' })))] : []), more > 0 ? h('em', null, `+${more}`) : '');
        s.classList.toggle('turn', pos.white === s.white && !pos.over());
      }
    };
  }
  // --- size of the board
  grow(step) { this.resize(Math.round(this.store.get('boardsize') / 10) * 10 + step); }
  resize(n, keep = true) {
    n = Math.max(40, Math.min(100, Math.round(n))); document.documentElement.style.setProperty('--size', n / 100);
    this.handle.setAttribute('aria-valuenow', n); this.size = n;
    if (keep) this.store.set('boardsize', n);
  }
  /** The strip between board and column: drag it, use the arrow keys, or double click for the full size. */
  grip() {
    const g = this.handle = h('div', { class: 'grip', role: 'separator', tabIndex: 0, title: 'Drag to resize the board, double click for full size', 'aria-label': 'Board size', 'aria-orientation': 'vertical', 'aria-valuemin': 40, 'aria-valuemax': 100, 'aria-valuenow': this.store.get('boardsize') });
    g.onpointerdown = e => { e.preventDefault(); g.setPointerCapture(e.pointerId); this.size = this.store.get('boardsize'); this.pulling = true; };
    g.onpointermove = e => {
      if (!this.pulling) return;
      for (let i = 0; i < 6; i++) { const r = g.getBoundingClientRect(), full = r.height / (this.size / 100), off = e.clientX - (r.left + r.width / 2); if (Math.abs(off) < 3) break; const was = this.size; this.resize(this.size + 100 * off / full, false); if (was === this.size) break; }
    };
    g.onpointerup = g.onpointercancel = () => { if (this.pulling) { this.pulling = false; this.resize(this.size); } };
    g.ondblclick = () => this.resize(100);
    g.onkeydown = e => { const d = { ArrowLeft: -5, ArrowRight: 5 }[e.key]; if (d) { e.preventDefault(); e.stopPropagation(); this.resize(this.store.get('boardsize') + d); } };
    return g;
  }
  onMove() {}
  resume() {}
  key() {}
  progress(v) { this.bar.hidden = v == null; this.bar.firstChild.style.width = `${100 * v}%`; }
  score(cp) {
    if (!this.store.get('evalbar')) return;
    const [fill, text] = this.meter.children, e = expected(cp);
    this.meter.hidden = false; fill.style.height = `${100 * e}%`; text.textContent = Math.abs(cp) > 9000 ? fmt(cp).replace('-', '') || '#' : (Math.abs(cp) / 100).toFixed(1);
    this.meter.classList.toggle('flip', this.view.flip); text.className = cp >= 0 ? 'w' : 'b';
  }
  stop() { clearTimeout(this.timer); this.unclose(); this.engine.cancel(this); }
  after(ms, fn) { clearTimeout(this.timer); this.timer = setTimeout(fn, ms); }
  leave() { this.stop(); this.app.back(this.back); }
  /** The closing screen, after a moment in which the last position can be seen. */
  close(ms, o) { this.unclose(); this.closing = setTimeout(() => { this.closed = result(o, conf); }, conf.motion ? ms : 0); }
  unclose() { clearTimeout(this.closing); this.closed?.close(); this.closed = null; }
  ask(pos, sec, multi, fn) { return this.engine.ask(pos, sec, multi, this).then(r => r && fn(r)); }
  get think() { return this.store.get('think'); }
  /** Help in two steps: words and the piece, then the move. at: tells one position from the next */
  giveHint(at, pos, m) {
    const step = this.hinted?.[0] === at ? this.hinted[1] + 1 : 1; this.hinted = [at, step];
    sound.play('hint');
    if (step === 1) this.coach.say(null, 'Hint', coach.hint(pos, m));
    this.view.arrows([[m.from, step === 1 ? m.from : m.to, HINT]]);
    this.hint.textContent = 'Show the move'; this.hint.disabled = step > 1;
  }
  /** List the moves of a position. A click on one shows the board after it, the last one leads back. */
  trail(pos) {
    this.past = null; this.ret.hidden = true; this.now = pos.path(); this.sans = pos.sans(); this.cur = this.sans.length;
    this.list.show(this.sans, {}, this.cur, this.now[0].ply);
  }
  look(i = this.sans?.length) {
    const v = this.view, n = this.sans?.length;
    if (!(i >= 0 && i <= n) || i === this.cur || !(this.past || v.free || !this.next.hidden)) return;      // not while the pieces are moving
    this.cur = i;
    if (i === n) {
      const p = this.past; this.past = null;
      v.show(p.pos, p.last); v.badge(...p.mark); v.arrows(p.arr); v.free = p.free; this.ret.hidden = true; this.next.hidden = !p.more;
    } else {
      this.past ||= { pos: v.pos, last: v.last, mark: v.mark, arr: v.arr || [], free: v.free, more: !this.next.hidden };
      v.free = false; v.arrows([]); v.show(this.now[i], i ? this.now[i].last : null); this.next.hidden = true; this.ret.hidden = false;
    }
    this.list.show(this.sans, {}, i, this.now[0].ply);
  }
  /** A rating that arrives while the learner looks at an earlier position waits for their return. */
  stamp(s, kind) { if (this.past) this.past.mark = [s, kind]; else this.view.badge(s, kind); }
  /** The arrow keys lead through the moves so far. */
  walk(k) { const d = { ArrowLeft: -1, ArrowRight: 1 }[k]; if (d) this.look(this.cur + d); return !!d; }
  noHint() { this.hinted = null; this.hint.textContent = 'Hint'; this.hint.disabled = false; }
}

// ---------------------------------------------------------------- lesson

export class Lesson extends Screen {
  /** steps: [{before, uci, side, line, teach, retry}] */
  constructor(app, title, steps, back, course = null, line = null) {
    super(app, title, back);
    Object.assign(this, { steps, course, line, i: 0, right: 0, wrong: 0, pos: null });
    this.name = h('p', { class: 'muted' }); this.list = new Moves(i => this.look(i));
    this.next = button('Continue', () => this.go(), 'primary'); this.hint = tool('Show the move', 'eye', () => this.giveUp()); this.adopt = h('p');
    this.top = h('div', { class: 'chapter' }); this.side.append(this.coach.el, this.adopt, this.top, this.name, this.list.el); this.buttons(this.next, [this.hint]);
    if (line) this.map(); this.enter();
    if (line && !this.chapter.lines.some(l => this.known[l.id]) && steps.some(s => s.teach)) this.introduce();
  }
  static forLine(app, course, title, side, line, back) {
    const me = side === 'w' ? 0 : 1, all = [], begun = Object.keys(app.store.lessons(course.id)).length > 0;
    line.uci.forEach((u, i) => {
      if (i % 2 !== me) return;
      const lead = i < line.start;      // on the way to the opening: explained once per course and never part of the review
      const key = i ? line.keys[i - 1] : new Pos().key, c = app.store.card(key, side);
      all.push({ before: line.uci.slice(0, i), uci: u, side, line: line.id, lead, teach: !(lead ? begun : !!c && c.uci === u && c.reps > 0) });
    });
    const at = all.findIndex(s => s.teach);         // known moves are skipped up to shortly before the first new one; what is new is first shown, then asked
    return new Lesson(app, title, at < 0 ? all : [...all.slice(Math.max(0, at - 2)), ...all.filter(s => s.teach).map(s => ({ ...s, teach: false }))], back, course, line);
  }
  /** Where the learner is in the course, and where the opponent leaves what is known already. */
  map() {
    const { chapters } = this.app.course(this.course), done = this.known = { ...this.store.lessons(this.course.id) }, l = this.line;
    this.chapters = chapters; this.chapter = chapters.find(c => c.lines.some(x => x.id === l.id));
    this.states();
    const share = x => { let n = 0; while (n < x.uci.length && x.uci[n] === l.uci[n]) n++; return n; }, old = chapters.flatMap(c => c.lines).filter(x => done[x.id] && x.id !== l.id).reduce((a, x) => !a || share(x) > share(a) ? x : a, null), n = old ? share(old) : 0;
    this.fork = old && n % 2 !== (this.course.side === 'w' ? 0 : 1) && n >= l.start && n < old.san.length && n < l.san.length ? [n, old.san[n]] : null;
  }
  states() { const c = this.chapter, done = this.store.lessons(this.course.id); this.top.replaceChildren(h('b', null, this.chapters.length > 1 ? c.title : 'All variations'), ...(c.lines.length > 1 ? [dots(c.lines.map(x => x.id === this.line.id && this.phase !== 'end' ? 2 : done[x.id] ? 1 : 0))] : [])); }
  /** The first lesson of a chapter begins with a look at it. */
  introduce() {
    clearTimeout(this.timer); this.phase = 'intro';
    const c = this.chapter, info = !Object.keys(this.known).length && this.app.byId[this.course.id], k = c.lines.length;
    this.pos = play(c.uci); this.view.show(this.pos); this.refresh();
    this.coach.lesson(null, this.chapters.length > 1 ? `Variation ${this.chapters.indexOf(c) + 1} of ${this.chapters.length}: ${c.title}` : this.course.title, [...(info ? coach.lines(names.movesIn(info.idea)) : []), ...coach.chapter(c, this.course.side), ...coach.lines(k > 1 && `There are ${k} lines in it, and we take them one by one.`)], []);
    this.setNext('Show me the moves', () => this.enter());
  }
  static review(app, cards, back) {
    const steps = [];
    for (const c of cards) {
      let p = new Pos(); const before = [];
      for (const u of c.line.split(' ')) { if (p.key === c.key) break; p = p.push(u); before.push(u); }
      if (p.key === c.key) steps.push({ before, uci: c.uci, side: c.side, line: c.line });
    }
    return new Lesson(app, 'Review', steps, back);
  }
  enter() {
    this.stop(); this.adopt.replaceChildren(); this.next.hidden = this.hint.hidden = true;
    this.progress(this.i / Math.max(1, this.steps.length));
    if (this.i >= this.steps.length) return this.finish();
    const st = this.step = this.steps[this.i], cur = this.pos?.line().map(uci);
    this.failed = false; this.white = st.side === 'w';
    if (this.view.flip === this.white) this.view.setFlip(!this.white);
    if (cur && cur.length <= st.before.length && cur.every((u, k) => u === st.before[k])) this.pending = st.before.slice(cur.length);
    else { const cut = Math.max(0, st.before.length - 1); this.pos = play(st.before.slice(0, cut)); this.pending = st.before.slice(cut); this.view.show(this.pos); }
    this.view.free = false; this.view.arrows([]); this.phase = 'feed';
    this.after(this.pending.length ? 350 : 0, () => this.advance());
  }
  advance() {
    if (this.phase === 'right') { this.i++; return this.enter(); }
    if (this.phase !== 'feed') return;
    if (!this.pending.length) return this.prompt();
    this.pos = this.pos.push(this.pending.shift()); this.view.show(this.pos); this.refresh();
    this.after(this.pending.length < 3 ? this.store.get('speed') + 230 : 160, () => this.advance());
  }
  refresh() { this.trail(this.pos); const n = this.book.nameFor(this.pos); this.name.textContent = n ? `${n.eco}  ${names.pretty(n.name)}` : 'Starting position'; }
  prompt() {
    this.phase = 'ask'; this.refresh(); this.view.side = this.white; this.view.free = true;
    const m = fromUci(this.step.uci), ms = this.book.moves(this.pos.key);
    if (this.step.teach) {
      const com = ms.find(e => e.uci === this.step.uci)?.comment, alt = ms.filter(e => e.uci !== this.step.uci && games(e) > 50).slice(0, 3);
      const reply = this.book.moves(this.pos.push(m).key).reduce((a, e) => !a || games(e) > games(a) ? e : a, null);
      const [rows, asks] = coach.comment(this.pos, m, null, null, null, this.detail, { learner: this.white, reply: reply && fromUci(reply.uci), others: alt.map(e => fromUci(e.uci)) });
      if (com) rows.splice(1, 0, ['', com, null]);
      if (this.fork && this.step.before.length === this.fork[0] + 1) { const [n, old] = this.fork; rows.unshift(['', `This is new: ${coach.side(n % 2 === 0)} plays ${names.sanLine(this.line.san.slice(n, n + 1), n)} instead of ${names.san(old)}.`, null]); }
      rows.push(...coach.lines(coach.pick(['Now you! Just follow the arrow.', 'Go on, play it.', 'Your turn, try it on the board.'], this.pos, m)));
      this.coach.lesson(null, `New move: ${names.san(this.pos.san(m))}`, rows, asks); this.view.arrows([[m.from, m.to, MARK]]);
    } else { this.coach.say(null, 'Your move', this.step.retry ? 'We had this position before. Do you have it now?' : coach.pick(['What did I show you here?', 'What comes next?', 'You know this one. What do you play?', 'Do you remember?'], this.pos, m)); this.hint.hidden = false; }
  }
  onMove(m) {
    if (this.phase !== 'ask') return;
    const st = this.step, before = this.pos, u = uci(m), e = this.book.moves(before.key).find(x => x.uci === u), [cp, best] = this.book.pos(before.key), b = best && fromUci(best);
    this.adopt.replaceChildren();
    if (u === st.uci) {
      this.pos = before.push(m); this.view.free = false; this.view.arrows([]); this.hint.hidden = true; this.view.show(this.pos);
      const kind = e && e.cp != null && cp != null ? classify(before, m, cp, e.cp, b, null, true)[0] : 'book';
      this.view.badge(m.to, kind);
      if (!st.teach) {
        mood.judge(true);
        if (!this.failed) { if (!st.retry) this.right++; if (!st.lead) this.store.grade(before.key, st.side, st.uci, st.line, !st.retry); }
        this.coach.lesson(kind, praise(), coach.lines('You ' + coach.does(before, m))); sound.right(mood.streak);
      }
      this.progress((this.i + 1) / this.steps.length);
      this.phase = 'right'; this.refresh();
      return this.after(st.teach ? 900 : 1000, () => this.advance());
    }
    if (e && e.cp != null && cp != null && classify(before, m, cp, e.cp, b, null, true)[1] < .06) {
      this.view.show(before); this.view.badge(m.from, 'book');
      this.coach.say('book', `${names.san(e.san)} is book too`, 'I like it, but in this course we play something else here. Can you find it?');
      return st.lead || this.adopt.replaceChildren(link(`Use ${names.san(e.san)} in my repertoire`, () => {
        this.store.setOverride(before.key, st.side, u); this.app.courses.clear(); this.adopt.replaceChildren();
        this.coach.say('book', 'Done', 'Agreed. From the next lesson on I will ask you for your move here. This lesson still uses the old one.');
      }));
    }
    this.miss(before, m, cp, b);
  }
  async miss(before, m, cp, best) {
    const st = this.step, want = fromUci(st.uci), head = `The move was ${names.san(before.san(want))}`, [text, asks] = coach.comment(before, want, null, null, null, this.detail, { learner: this.white }), why = [...coach.lines((m ? '' : 'No problem, I will show you. ') + 'There you ' + coach.does(before, want)), ...text.slice(1)];
    if (!this.failed) {
      this.failed = true;
      if (!st.teach) { if (!st.retry) this.wrong++; if (!st.lead) this.store.grade(before.key, st.side, st.uci, st.line, false); this.steps.push({ ...st, retry: true, teach: false }); }
    }
    this.phase = 'wrong'; this.view.free = false; this.hint.hidden = true; sound.play('wrong'); if (m) mood.judge(false);
    if (m && mood.level >= 2) asks.unshift(coach.sorry(before, m));
    this.coach.lesson(null, head, why, asks);
    this.setNext('Play it', () => this.again());
    if (!m) return;
    const after = before.push(m);
    this.view.show(after);
    let pre = cp == null ? await this.engine.ask(before, .3, 1, this) : { cp, pv: best ? [best] : [] };
    const post = await this.engine.ask(after, .3, 1, this);
    if (!pre || !post || this.phase !== 'wrong' || this.step !== st) return;
    const [kind] = classify(before, m, pre.cp, post.cp, pre.pv[0]);
    this.stamp(m.to, kind);
    this.coach.lesson(kind, head, [...coach.yours(before, m, kind, post), ...why], asks);
  }
  setNext(text, fn) { this.next.textContent = text; this.next.hidden = false; this.onGo = fn; this.next.focus({ preventScroll: true }); }
  go() { const f = this.onGo; this.onGo = null; f?.(); }
  again() { this.engine.cancel(this); this.next.hidden = true; this.phase = 'ask'; const m = fromUci(this.step.uci); this.view.show(this.pos); this.view.arrows([[m.from, m.to, MARK]]); this.view.free = true; }
  giveUp() { this.look(); if (this.phase === 'ask') this.miss(this.pos, null); }
  resume() { if (this.phase === 'feed' || this.phase === 'right') this.after(300, () => this.advance()); }
  finish() {
    this.phase = 'end';
    const n = this.right + this.wrong, xp = (this.line ? 10 : 0) + this.right;
    this.store.addXp(xp);
    if (this.line) this.store.finishLesson(this.course.id, this.line.id, n ? Math.round(100 * this.right / n) : 100);
    this.progress(1); sound.play('finish'); setTimeout(() => this.coach.horse.act('win'));
    this.coach.lesson(null, this.line ? 'Lesson complete' : 'Review complete', coach.lines(n ? `You had ${this.right} of ${n} moves right at the first try. ${this.right === n ? 'Perfect. I have nothing to complain about!' : this.right * 2 >= n ? 'Well done, we will practise the others again.' : 'Do not worry, we will see them again soon.'}` : 'You have seen the whole line now. Next time I will ask you.')); this.coach.points(xp);
    if (!this.line) return this.setNext('Done', () => this.leave());
    const c = this.course, x = this.chapter, line = this.app.nextLine(c, this.line.id), acc = n ? Math.round(100 * this.right / n) : null, seeAll = ['See the course', () => this.app.openCourse(c)];
    this.states();
    if (!line) {
      this.coach.lesson(null, 'Opening complete', [['', `You have learned every line of “${c.title}”. I am proud of you!`, null]]); this.coach.points(xp); this.setNext('Done', () => this.leave());
      return this.close(500, { mood: 'win', head: 'Opening complete!', text: `You have learned every line of “${c.title}”.`, accuracy: acc, note: 'I am proud of you! I will ask you about it again from time to time.', points: xp, buttons: [['Done', () => this.leave()], seeAll] });
    }
    const go = () => this.app.lesson(c, line, this.back), next = this.chapters.find(y => y.lines.includes(line)), done = this.store.lessons(c.id);
    this.hint.hidden = false; this.hint.textContent = 'Done'; this.giveUp = () => this.leave();
    if (next === x) { this.coach.add('', line.title.includes(' plays ') ? `Next: what if ${line.title}?` : `Next: ${line.title}.`); return this.setNext('Next line', go); }
    this.setNext('Next variation', go);
    const left = x.lines.filter(l => !done[l.id]).length;
    this.close(500, { mood: 'win', head: 'Variation complete!', text: x.title, accuracy: acc, points: xp, note: `Next comes: ${next.title}.` + (left ? ` ${left} harder line${left === 1 ? '' : 's'} of this one can wait until later.` : ''), buttons: [['Next variation', go], seeAll] });
  }
  key(k) { if (k === ' ' && !this.next.hidden) this.go(); return this.walk(k); }
}

// ---------------------------------------------------------------- tour

/** A walk through the variations of a course: the coach plays the first moves of each and says what it is about. */
export class Tour extends Screen {
  constructor(app, course, at = 0) {
    super(app, course.title, 'course');
    this.course = course; this.chapters = app.course(course).chapters; this.view.free = false;
    if (course.side === 'b') this.view.setFlip(true);
    const done = app.store.lessons(course.id);
    this.next = button('Next variation', () => this.go(), 'primary'); this.prev = tool('Back one', 'prev', () => this.open(this.at - 1));
    this.list = h('ol', { class: 'stops' }, this.chapters.map((c, i) => h('li', null, h('button', { type: 'button', class: c.lines.every(l => done[l.id]) ? 'ok' : '', title: names.sanLine(c.san), onclick: () => this.open(i) }, h('span', null, String(i + 1)), h('span', null, c.title), h('small', null, String(c.lines.length))))));
    this.side.append(this.coach.el, this.list); this.buttons(this.next, [this.prev, tool('Learn this one', 'openings', () => this.learn(this.at))]);
    this.open(at);
  }
  open(i) {
    const c = this.chapters[i], info = i === 0 && this.app.byId[this.course.id]; if (!c) return;
    this.at = i; this.progress((i + 1) / this.chapters.length);
    [...this.list.children].forEach((li, k) => { const b = li.firstChild; if (k === i) { b.setAttribute('aria-current', 'step'); this.list.scrollTop = li.offsetTop - this.list.clientHeight / 2; } else b.removeAttribute('aria-current'); });
    this.coach.lesson(null, c.title, [...(info ? coach.lines(names.movesIn(info.idea)) : []), ...coach.chapter(c, this.course.side)], []);
    this.prev.disabled = i === 0; this.next.textContent = i + 1 < this.chapters.length ? 'Next variation' : 'Start learning';
    // from the position that this one shares with what is on the board, then on with the first moves of its main line
    const goal = c.rest ? c.uci : c.lines[0].uci.slice(0, c.uci.length + 3), now = this.pos ? this.pos.line().map(uci) : goal.slice(0, c.lines[0].start); let n = 0;
    while (n < Math.min(now.length, goal.length, Math.max(0, c.uci.length - 1)) && now[n] === goal[n]) n++;
    this.pos = play(goal.slice(0, n)); this.pending = goal.slice(n); this.view.show(this.pos);
    this.after(450, () => this.play());
  }
  play() {
    if (!this.pending.length) return;
    this.pos = this.pos.push(this.pending.shift()); this.view.show(this.pos);
    this.after(this.store.get('speed') + (this.pos.ply >= this.chapters[this.at].uci.length ? 1100 : 260), () => this.play());
  }
  go() { this.at + 1 < this.chapters.length ? this.open(this.at + 1) : this.learn(0); }
  learn(i) { const c = this.chapters[i]; this.stop(); this.app.lesson(this.course, this.app.nextLine(this.course, null, [c]) || c.lines[0], 'course'); }
  key(k) { if (k === ' ' || k === 'ArrowRight') this.go(); else if (k === 'ArrowLeft') this.open(this.at - 1); }
}

// ---------------------------------------------------------------- puzzles

export class Puzzle extends Screen {
  constructor(app, theme, title, back) {
    super(app, title, back);
    this.theme = theme; this.info = h('p', { class: 'muted' }); this.stats = h('p', { class: 'muted' }); this.list = new Moves(i => this.look(i));
    this.hint = tool('Hint', 'principles', () => this.showHint()); this.solve = tool('Solution', 'eye', () => this.solution()); this.next = button('Next puzzle', () => this.load(), 'primary');
    this.side.append(this.coach.el, this.info, this.stats, this.list.el); this.buttons(this.next, [this.hint, this.solve]);
    this.load();
  }
  async load() {
    this.stop(); this.view.free = false; this.next.hidden = true; this.over = true;
    const token = this.token, rating = this.store.get('puzzle_rating');
    if (!this.pos) this.coach.say(null, 'Fetching puzzles …');
    let p; try { p = await this.app.pickPuzzle(this.theme, rating); } catch { this.next.hidden = false; return this.coach.say(null, 'No connection', 'The puzzles could not be loaded. Try again.'); }
    if (token !== this.token) return;
    if (!p) return this.coach.say(null, 'No puzzles left', 'You have solved everything on this theme.');
    this.p = p; this.pos = new Pos(p.fen); this.moves = p.moves.split(' ').map(fromUci);
    Object.assign(this, { i: 0, failed: false, hinted: false, over: false, white: !this.pos.white });
    this.view.setFlip(!this.white); this.view.side = this.white; this.view.arrows([]); this.view.show(this.pos, null); this.trail(this.pos);
    this.hint.hidden = this.solve.hidden = false;
    this.info.textContent = `Puzzle: ${names.show(p.rating)}  ·  you: ${names.show(rating)}`;
    this.coach.say(null, `${coach.side(this.white)} to move`, coach.pick(['Something is hiding here. Can you find it?', 'One move is much better than all the others. Which one?', 'Look at checks and captures first. What do you see?'], this.pos, this.moves[this.i]));
    const [ok, n] = this.store.puzzleStats(); this.stats.textContent = n ? `${ok} of ${n} puzzles solved` : '';
    this.after(500, () => this.reply());
  }
  resume() { if (!this.over && this.pos.white !== this.white) this.after(300, () => this.reply()); }
  reply() { this.pos = this.pos.push(this.moves[this.i++]); this.view.show(this.pos); this.view.free = !this.over; this.trail(this.pos); }
  onMove(m) {
    const before = this.pos, t = before.push(m), p = this.p;
    if (!same(m, this.moves[this.i]) && !t.mate()) {
      this.result(false); this.view.free = false; this.view.show(t); this.view.badge(m.to, 'mistake'); sound.play('wrong', .13); mood.judge(false);
      this.coach.say('mistake', 'That is not it', coach.grumble(mood.level, before, m) + ' Try again, or let me show you the solution.');
      return this.after(800, () => { if (p === this.p && !this.over) { this.view.show(before); this.view.free = true; } });
    }
    this.pos = t; this.i++; this.view.arrows([]); this.view.show(t); this.view.free = false; this.trail(t);
    const kind = isSacrifice(before, m) ? 'brilliant' : 'best'; mood.judge(true);
    this.view.badge(m.to, kind);
    const [text, asks] = coach.comment(before, m, kind, null, null, this.detail);
    this.coach.lesson(kind, KINDS[kind][0], [...(t.mate() ? text.slice(0, 1) : coach.lines('You ' + coach.does(before, m))), ...text.slice(1)], this.i >= this.moves.length ? asks : []);
    if (this.i >= this.moves.length || t.over()) { this.result(!this.failed && !this.hinted); this.end(); sound.right(mood.streak); } else this.after(kind === 'brilliant' && conf.motion && conf.speed ? 1400 : 550, () => this.reply());
  }
  /** Only the first result counts for the puzzle level. */
  result(ok) {
    if (this.failed || this.over) return;
    this.failed = !ok;
    const mine = this.store.get('puzzle_rating'), k = this.store.puzzleStats()[1] < 30 ? 40 : 20;
    this.store.set('puzzle_rating', Math.max(400, Math.round(mine + k * (ok - 1 / (1 + 10 ** ((this.p.rating - mine) / 400))))));
    this.store.puzzleDone(this.p.id, ok);
    if (ok) this.store.addXp(5);
    this.info.textContent = `Puzzle: ${names.show(this.p.rating)}  ·  you: ${names.show(this.store.get('puzzle_rating'))}`;
  }
  end() { this.over = true; this.view.free = false; this.hint.hidden = this.solve.hidden = true; this.next.hidden = false; this.next.focus({ preventScroll: true }); }
  showHint() {
    if (!this.view.free) return;
    const m = this.moves[this.i];
    this.view.arrows([[m.from, m.from, HINT]]);       // the move itself is behind “Solution”
    this.hinted = true; this.result(false); sound.play('hint'); this.coach.say(null, 'Hint', coach.hint(this.pos, m));
  }
  solution() {
    if (this.over || !this.view.free) return;
    this.result(false);
    const rest = this.moves.slice(this.i), sans = play(rest, this.pos).sans().slice(-rest.length), m = rest[0];
    this.view.arrows([[m.from, m.to, MARK]]);
    this.coach.lesson(null, 'Solution', coach.lines(`It goes ${names.sanLine(sans, this.pos.ply)}.`, coach.thatYours(this.pos, m)), coach.comment(this.pos, m, null, null, null, this.detail)[1]); this.end();
  }
  key(k) { if (k === ' ' && !this.next.hidden) this.load(); return this.walk(k); }
}

// ---------------------------------------------------------------- game

export class Game extends Screen {
  /** o: {pos, side, title, text, goal, elo, tag, back} */
  constructor(app, o) {
    super(app, o.title, o.back);
    Object.assign(this, { o, origin: o.pos, white: o.side === 'w', goal: o.goal, elo: o.elo });
    this.list = new Moves(i => this.peek(i));
    this.hint = tool('Hint', 'principles', () => this.showHint()); this.undo = tool('Take back', 'undo', () => this.takeBack()); this.review = button('Review game', () => this.toReview(), 'primary');
    this.side.append(...(o.text ? [h('p', { class: 'muted task' }, o.text)] : []), this.coach.el, this.list.el); this.buttons(this.review, arrows(i => this.peek(i), () => this.at, () => this.n), [this.hint, this.undo, this.again = tool('Restart', 'again', () => this.restart())]);
    this.view.setFlip(!this.white); this.view.side = this.white;
    const you = ['You', names.show(app.elo)], foe = ['Stockfish', strength(o.elo)]; this.players(this.white ? [you, foe] : [foe, you]);
    this.restart();
  }
  restart() {
    this.stop(); this.again.textContent = 'Restart'; this.pos = this.origin; Object.assign(this, { marks: {}, losses: {}, infos: {}, over: false, hinted: null });
    this.review.hidden = true; this.hint.disabled = this.undo.disabled = false;
    this.coach.say(null, { win: 'Goal: win', draw: 'Goal: hold the draw' }[this.goal] || 'Good luck', this.engine.ok ? this.engine.state === 'loading' ? 'Stockfish is starting.' : '' : NOENGINE);
    sound.play('start'); this.view.show(this.pos); this.showList(); this.turn();
  }
  get n() { return this.pos.line().length - this.origin.line().length; }
  showList() { this.sans = this.pos.sans().slice(this.origin.line().length); this.at = this.sans.length; this.list.show(this.sans, this.marks, this.at, this.origin.ply); }
  async turn() {
    this.view.arrows([]); this.noHint();
    if (this.end_()) return;
    const n = this.n, pos = this.pos;
    if (pos.white !== this.white) { this.view.free = false; const m = await this.engine.play(pos, this.elo, this); if (m && this.pos === pos) this.reply(m); return; }
    this.view.free = true;
    const fresh = !this.infos[n], info = this.infos[n] || await this.engine.ask(pos, this.think, 2, this);
    if (!info || this.pos !== pos) return;
    this.infos[n] = info; this.score(info.cp);
    const s = this.white ? 1 : -1, was = this.infos[n - 1];
    if (fresh && was && this.detail !== 'off' && expected(s * info.cp) - expected(s * was.cp) >= .1) this.coach.add('', 'Psst, that reply was weak. This is your chance, punish it!');
    this.checkGoal(info);
  }
  reply(m) {
    const before = this.pos;
    this.pos = before.push(m); this.view.show(this.pos); this.showList();
    if (this.detail !== 'off') { this.coach.add('', coach.answered(before, m, 'Stockfish')); this.coach.more(coach.nextStep(this.pos, this.white)); }
    this.turn();
  }
  async onMove(m) {
    const before = this.pos, n = this.n;
    this.engine.cancel(this);
    this.pos = before.push(m); this.view.free = false; this.view.arrows([]); this.view.show(this.pos); this.showList();
    if (!this.engine.ok) { this.coach.say(null, 'No engine', NOENGINE); this.view.free = true; this.view.side = null; return; }
    const pos = this.pos, pre = this.infos[n] || await this.engine.ask(before, this.think, 2, this);
    if (!pre) return;
    this.infos[n] = pre;
    const post = await this.engine.ask(pos, this.think, 1, this);
    if (!post || this.pos !== pos) return;
    this.infos[n + 1] = post; this.score(post.cp);
    const [kind, l] = classify(before, m, pre.cp, post.cp, pre.pv[0], pre.second, this.book.has(before, m), this.infos[n - 1] ? loss(!this.white, this.infos[n - 1], pre) : 0);
    this.marks[n] = kind; this.losses[n] = l; this.showList(); this.view.badge(m.to, kind); mood.rate(kind);
    this.coach.lesson(kind, `${names.san(before.san(m))}: ${KINDS[kind][0]}`, ...coach.comment(before, m, kind, pre, post, this.detail, { level: mood.level }));
    this.turn();
  }
  checkGoal(info) {
    if (this.over || !this.goal || this.n < 2) return;
    const s = this.white ? 1 : -1, q = (p, w) => p.pieces(QUEEN, w).length;
    if (this.goal === 'draw' && this.n >= 40 && s * info.cp > -120) this.end(true, 'Draw held', 'The position is still level. Task solved.');
    else if (this.goal === 'win' && !this.o.tag?.mate && s * info.cp > 900 && q(this.pos, this.white) && !q(this.pos, !this.white) && !q(this.origin, this.white)) this.end(true, 'Won', 'You have a new queen. The rest is technique.');
  }
  end_() {
    const p = this.pos;
    if (!terminal(p)) return false;
    if (p.mate()) { const won = p.white !== this.white; this.end(won, won ? 'Checkmate. You win!' : 'Checkmate. You lose.', ''); }
    else this.end(this.goal !== 'win', 'Draw', (p.stalemate() ? 'Stalemate' : p.threefold() ? 'Threefold repetition' : p.bare() ? 'Insufficient material' : 'Fifty-move rule') + '.');
    return true;
  }
  end(ok, head, text) {
    if (this.over) return;
    this.over = true; this.view.free = false; this.engine.cancel(this);
    const acc = accuracy(Object.values(this.losses)), kinds = Object.values(this.marks), mate = this.pos.mate(), draw = head === 'Draw', sans = this.sans;
    const remark = acc != null && this.detail !== 'off' && kinds.length > 2 ? coach.summary(this.marks, this.losses, sans) : '', said = ok && mate ? 'What a game! I would jump over two pawns for you.' : ok ? 'Good work.' : 'Chin up. Every loss teaches you more than a win.';
    let xp = 0;
    if (this.o.tag && ok) this.store.endgameDone(this.o.tag.title);
    if (Object.keys(this.losses).length >= 3 || this.goal && ok) this.store.addXp(xp = ok ? 15 : 5);
    this.coach.lesson(null, head, [said, text, remark].filter(Boolean).map(t => ['', t, null])); sound.play(draw ? 'draw' : ok ? 'finish' : 'end', .35); this.coach.horse.act(ok ? 'win' : 'sad');
    const n = sans.filter((_, i) => (i % 2 === 0) === (this.origin.white === this.white)).length, gem = ['brilliant', 'great'].flatMap(k => Object.keys(this.marks).filter(i => this.marks[i] === k))[0], own = this.o.title !== 'Game against Stockfish';
    const by = mate ? `Checkmate in ${n} move${n === 1 ? '' : 's'}` : (draw ? text : `${head}. ${text}`).replace(/\.$/, '');
    this.again.textContent = 'Play again';
    this.close(kinds.at(-1) === 'brilliant' ? 1500 : 900, { mood: ok && (!draw || this.goal) ? 'win' : draw ? 'draw' : 'loss', head: ok && !draw ? 'You win!' : draw ? 'Draw' : 'Not this time', text: by + (own ? `  ·  ${this.o.title}` : ''), accuracy: acc,
      counts: Object.keys(KINDS).filter(k => kinds.includes(k)).map(k => [k, kinds.filter(x => x === k).length]), note: [said, gem !== undefined && `Your finest move: ${names.san(sans[gem])}.`, remark].filter(Boolean).join(' '), points: xp,
      buttons: [...(this.origin.root.std ? [['Review game', () => this.toReview()]] : []), ['Play again', () => this.restart()], ['See the board', null]] });
    this.hint.disabled = this.undo.disabled = true; this.review.hidden = !this.origin.root.std;
  }
  async showHint(waited = 0) {
    const n = this.n, best = this.infos[n]?.pv[0];
    if (!this.view.free) return;
    if (!best && !this.engine.ok) return this.coach.say(null, 'No hint', NOENGINE);
    if (best) return this.giveHint(n, this.pos, best);
    if (!waited) this.coach.say(null, 'Hint', 'Let me think …');
    const at = this.pos; if (waited < 40) this.after(250, () => this.pos === at && this.showHint(waited + 1));
  }
  takeBack() {
    if (this.over || this.n < 1) return;
    this.engine.cancel(this);
    do this.pos = this.pos.prev; while (this.n && this.pos.white !== this.white);
    const n = this.n;
    for (const d of [this.marks, this.losses, this.infos]) for (const k of Object.keys(d)) if (+k > n || +k === n && d !== this.infos) delete d[k];
    this.view.show(this.pos); this.showList(); sound.play('undo'); this.coach.say(null, 'Taken back'); this.turn();
  }
  peek(i) {
    if (i === this.at) return;
    this.view.arrows([]); if (!this.over) this.noHint();
    this.at = i; const p = this.pos.path()[this.origin.line().length + i], live = i === this.n;
    this.view.show(p); this.view.free = live && !this.over && this.pos.white === this.white;
    if (this.marks[i - 1]) this.view.badge(p.last.to, this.marks[i - 1]);
    this.list.show(this.sans, this.marks, i, this.origin.ply);
  }
  key(k) { const to = { ArrowLeft: this.at - 1, ArrowRight: this.at + 1, Home: 0, End: this.n }[k]; if (to >= 0 && to <= this.n) this.peek(to); return to !== undefined; }
  resume() { if (!this.over) this.turn(); }
  toReview() { this.stop(); this.app.explore(this.pos.line().map(uci), this.o.title, !this.white, this.back, { rate: true }); }
}

// ---------------------------------------------------------------- explorer and analysis

export class Explorer extends Screen {
  constructor(app, ucis, title, flip, back, o = {}) {
    super(app, title, back);
    this.name = h('h2'); this.sub = h('p', { class: 'muted' }); this.vars = h('p'); this.note = h('div', { class: 'note' }); this.table = h('div', { class: 'edges' }); this.pvline = h('p', { class: 'muted pv' });
    this.list = new Moves(i => this.goto(i));
    this.side.append(this.name, this.sub, this.vars, this.coach.el, this.list.el, this.table, this.pvline, this.note);
    this.buttons(null, arrows(n => this.goto(n), () => this.cur, () => this.moves.length), [tool('Flip', 'flip', () => { this.view.setFlip(!this.view.flip); this.meter.classList.toggle('flip'); }), tool('Rate the game', 'star', () => this.rateAll())],
      [button('Train as White', () => app.openLine(this.ucis.slice(0, this.cur), 'w')), button('Train as Black', () => app.openLine(this.ucis.slice(0, this.cur), 'b')),
        button('Play here', () => app.play({ pos: this.pos, side: this.pos.white ? 'w' : 'b', title: 'From here: ' + this.name.textContent, elo: this.store.get('level'), back }))]);
    this.moves = ucis.map(fromUci); this.infos = {}; this.marks = {};
    this.view.setFlip(flip); this.view.free = true;
    this.cur = o.at ?? this.moves.length;
    this.show();
    if (o.rate) this.rateAll();
  }
  get ucis() { return this.moves.map(uci); }
  at(n) { this.path ??= play(this.moves).path(); return this.path[n]; }
  goto(n) { n = Math.max(0, Math.min(this.moves.length, n)); if (n !== this.cur) { this.cur = n; this.show(); } }
  onMove(m) {
    if (same(this.moves[this.cur], m)) return this.goto(this.cur + 1);
    this.moves = [...this.moves.slice(0, this.cur), m]; this.path = null;
    for (const k of Object.keys(this.infos)) if (+k > this.cur) delete this.infos[k];
    for (const k of Object.keys(this.marks)) if (+k >= this.cur) delete this.marks[k];
    this.cur++; this.all = false; this.progress(null); this.show();
  }
  async show() {
    const n = this.cur, p = this.pos = this.at(n), b = this.book, nm = b.nameFor(p);
    this.view.show(p); this.view.arrows([]);
    this.name.textContent = nm ? names.pretty(nm.name) : n ? 'No name' : 'Starting position';
    this.sub.textContent = nm ? [nm.eco, names.show(nm.level)].filter(Boolean).join('  ·  ') : '';
    const line = this.ucis.slice(0, n).join(' '), nv = n ? b.below(line) : 0, title = this.name.textContent;
    this.vars.replaceChildren(...(nv ? [link(`${nv.toLocaleString('en')} named variation${nv === 1 ? '' : 's'} from here`, () => this.app.showDirectory(line, title))] : []));
    const note = b.note(p);
    this.note.replaceChildren(...(note ? [...note[1].split('\n\n').map(t => h('p', null, t)), h('p', { class: 'muted' }, out('Wikibooks', 'https://en.wikibooks.org/wiki/' + encodeURI(note[0].replaceAll(' ', '_'))), ', CC BY-SA 4.0')] : []));
    this.note.hidden = !note; this.edges(p); this.sans = this.at(this.moves.length).sans(); this.paint();
    if (this.all) { if (this.infos[n]) this.info(this.infos[n]); return this.verdict(); }
    this.engine.cancel(this); this.verdict();
    if (!this.engine.ok) { this.pvline.textContent = NOENGINE; return; }
    const cp = b.pos(p.key)[0];
    if (cp != null) this.score(cp);
    if (n && !this.infos[n - 1]) { const i = await this.engine.ask(this.at(n - 1), this.think, 2, this); if (!i || this.pos !== p) return; this.infos[n - 1] = i; }
    const i = this.infos[n] || await this.engine.ask(p, this.think * 1.5, 2, this);
    if (!i || this.pos !== p) return;
    this.infos[n] = i; this.info(i); this.mark(n); this.verdict();
  }
  resume() { this.show(); }
  edges(p) {
    const ms = this.book.movesOld(p.key), own = this.store.override(p.key, p.white ? 'w' : 'b');
    this.table.replaceChildren(h('div', { class: 'eh' }, ['Move', 'Masters', 'Lichess', 'White / draw / Black', 'Eval'].map(t => h('span', null, t))), ...(ms.length ? ms.map(e => {
      const old = (e.old || []).reduce((a, x) => a + x, 0), rare = !games(e) && !e.li && old, [w, d, l] = rare ? e.old : [e.w, e.d, e.l], t = w + d + l, pc = v => Math.round(100 * v / t), name = this.book.byKey.get(e.child);
      return h('button', { type: 'button', class: 'er' + (own === e.uci ? ' own' : ''), title: [name && names.pretty(name.name), own === e.uci && 'My repertoire move', e.src & USER && 'Imported book', old && `Played in ${old} historical game${old > 1 ? 's' : ''}`, e.comment].filter(Boolean).join('\n'), onclick: () => this.onMove(fromUci(e.uci)) },
        h('b', null, names.san(e.san)), h('span', null, rare ? `${old} old` : short(t)), h('span', null, short(e.li)),
        t ? h('span', { class: 'wdl' }, [['w', w], ['d', d], ['l', l]].map(([c, v]) => h('i', { class: c, style: `flex:${v}` }, pc(v) >= 14 ? String(pc(v)) : ''))) : h('span'), h('span', null, fmt(e.cp)));
    }) : [h('p', { class: 'muted' }, 'The book ends here.')]));
  }
  paint() { this.list.show(this.sans, this.marks, this.cur); }
  info(i) { this.score(i.cp); if (i.pv.length) { const m = []; let p = this.pos; for (const x of i.pv.slice(0, 7)) { if (!p.find(x)) break; m.push(p.san(x)); p = p.push(x); } this.pvline.textContent = `${fmt(i.cp)}  ${names.sanLine(m, this.pos.ply)}`; } else this.pvline.textContent = ''; }
  mark(n) {
    const pre = this.infos[n - 1], post = this.infos[n];
    if (n < 1 || this.marks[n - 1] || !pre || !post) return;
    const p = this.at(n - 1), m = this.moves[n - 1];
    this.marks[n - 1] = classify(p, m, pre.cp, post.cp, pre.pv[0], pre.second, this.book.has(p, m), this.infos[n - 2] ? loss(!p.white, this.infos[n - 2], pre) : 0)[0];
    this.paint();
  }
  verdict() {
    const k = this.cur ? this.marks[this.cur - 1] : null;
    this.coach.el.hidden = !k;
    if (!k) return;
    const m = this.moves[this.cur - 1], p = this.at(this.cur - 1), pre = this.infos[this.cur - 1], post = this.infos[this.cur];
    this.view.badge(m.to, k);
    if (coach.BAD.includes(k) && pre?.pv[0]) this.view.arrows([[pre.pv[0].from, pre.pv[0].to, MARK]]);
    this.coach.lesson(k, `${names.san(p.san(m))}: ${KINDS[k][0]}`, ...coach.comment(p, m, k, pre, post, this.detail, { mine: false }));
  }
  async rateAll() {
    if (!this.engine.ok || !this.moves.length || this.all) return;
    this.engine.cancel(this); this.all = true;
    const token = this.token, total = this.moves.length;
    for (let n = 0; n <= total; n++) {
      if (!this.infos[n]) { const i = await this.engine.ask(this.at(n), Math.max(.1, this.think / 2), 2, this); if (token !== this.token) return; if (!i) { this.all = false; return this.progress(null); } this.infos[n] = i; }
      this.mark(n); this.progress(n / total);
      if (n === this.cur) { this.info(this.infos[n]); this.verdict(); }
    }
    this.progress(null); this.all = false;
    const acc = w => accuracy(this.moves.map((_, i) => i).filter(i => (i % 2 === 0) === w).map(i => loss(w, this.infos[i], this.infos[i + 1]))) ?? '–';
    this.sub.textContent = `Accuracy: White ${acc(true)} %, Black ${acc(false)} %`;
  }
  key(k) { const to = { ArrowLeft: this.cur - 1, ArrowRight: this.cur + 1, Home: 0, End: this.moves.length }[k]; if (to !== undefined) this.goto(to); return to !== undefined; }
}

// ---------------------------------------------------------------- guess the move

export class Guess extends Screen {
  constructor(app, back) {
    super(app, 'Guess the move', back);
    this.info = h('p', { class: 'muted' }); this.list = new Moves(i => this.look(i)); this.next = button('Continue', () => this.advance(), 'primary'); this.next.hidden = true;
    this.hint = tool('Hint', 'principles', () => this.view.free && this.giveHint(this.round, this.pos, this.moves[this.at])); this.hint.hidden = true;
    this.side.append(this.coach.el, this.info, this.list.el); this.buttons(this.next, [this.hint]); this.ROUNDS = 8; this.begin();
  }
  async begin() {
    this.coach.say(null, 'Fetching a game …');
    let all; try { all = await this.app.masterGames(); } catch { return this.coach.say(null, 'No connection', 'The games could not be loaded.'); }
    let g, mv; do { g = all[Math.floor(Math.random() * all.length)]; mv = g[5].split(' '); } while (g[2] === 1 || mv.length < 24 + this.ROUNDS * 2);
    this.moves = mv.map(fromUci); this.white = g[2] === 0;
    let at = 20 + Math.floor(Math.random() * Math.max(1, Math.min(20, mv.length - 22 - this.ROUNDS * 2)));
    if ((at % 2 === 0) !== this.white) at++;
    Object.assign(this, { at, round: 0, losses: [], hits: 0, pos: play(this.moves.slice(0, at)) });
    this.info.textContent = `${g[0]} – ${g[1]}, ${g[4]} ${g[3]}`; this.view.setFlip(!this.white); this.view.side = this.white; this.players([[g[0], 'White'], [g[1], 'Black']]); this.ask_();
  }
  async ask_() {
    const r = this.round;
    this.pre = null; this.progress(r / this.ROUNDS); this.next.hidden = true; this.hint.hidden = false; this.noHint(); this.view.arrows([]); this.view.show(this.pos); this.view.free = true; this.trail(this.pos);
    this.coach.say(null, 'Which move was played?', `${coach.side(this.white)} won this game, so put yourself in the winner’s place. What would you play? This is position ${r + 1} of ${this.ROUNDS}.`);
    this.wait = this.engine.ask(this.pos, this.think, 2, this);
    const i = await this.wait; if (i && r === this.round) this.score(i.cp);
  }
  async onMove(m) {
    const real = this.moves[this.at], before = this.pos, after = before.push(m), hit = same(m, real), r = this.round, [text, asks] = coach.comment(before, real, null, null, null, this.detail);
    this.view.free = false; this.view.show(after); this.hint.hidden = true; this.hits += hit && this.hinted?.[1] !== 2; if (hit) { sound.right(mood.streak + 1); }
    const head = hit ? 'Exactly what was played' : `The game went ${names.san(before.san(real))}`, why = [...coach.lines(hit ? 'You think like a master! You ' + coach.does(before, real) : `The master chose ${names.san(before.san(real))}. ${coach.that(before, real)}`), ...text.slice(1)];
    this.coach.lesson(null, head, why, asks); this.next.hidden = false;
    if (!hit) this.view.arrows([[real.from, real.to, MARK]]);
    const pre = await this.wait, post = await this.engine.ask(after, this.think, 1, this);
    if (!pre || !post || r !== this.round) return;
    const [k, l] = classify(before, m, pre.cp, post.cp, pre.pv[0], pre.second);
    this.losses.push(l); this.stamp(m.to, k); mood.rate(k);
    this.coach.lesson(k, head, [...why, ...(hit ? [] : coach.yours(before, m, k, post))], asks);
  }
  advance() {
    if (this.round >= this.ROUNDS) return this.leave();
    this.engine.cancel(this); this.round++; this.pos = play(this.moves.slice(this.at, this.at + 2), this.pos); this.at += 2;
    if (this.round < this.ROUNDS && this.at < this.moves.length) return this.ask_();
    this.round = this.ROUNDS; this.progress(1);
    const acc = accuracy(this.losses), xp = 10 + this.hits;
    this.store.addXp(xp); this.view.arrows([]); this.view.show(this.pos); this.view.free = false; this.trail(this.pos); sound.play('finish'); setTimeout(() => this.coach.horse.act('win'));
    this.coach.lesson(null, 'Finished', [`You found ${this.hits} of ${this.ROUNDS} master moves.`, acc ? `Accuracy ${acc} %` : '', `+${xp} points`].map(t => ['', t, null])); this.next.textContent = 'Done';
  }
  key(k) { if (k === ' ' && !this.next.hidden) this.advance(); return this.walk(k); }
}

// ---------------------------------------------------------------- principles

/** One basic principle: the learner makes the moves of one side, the coach says why each one is played. */
export class Principle extends Screen {
  constructor(app, key, back) {
    const p = app.principles.find(x => x[0] === key);
    super(app, p[3], back);
    this.k = key; this.name = p[3]; this.text = p[4]; this.caption = p[7]; this.target = p[8]; this.white = p[9] === 'w'; this.why = p[10];
    this.first = p[5].includes('/') ? new Pos(p[5]) : playSan(p[5]);
    this.path = playSan(p[6], this.first).path().slice(this.first.path().length - 1); this.end = this.path.length - 1; this.sans = this.path[this.end].sans().slice(-this.end);
    this.list = new Moves(n => this.goto(n));
    this.hint = tool('Hint', 'principles', () => this.showHint()); this.again = tool('Start again', 'again', () => { this.stop(); app.swap(new Principle(app, key, back)); });
    this.other = button('Next principle', () => this.following(), 'primary'); this.train = tool('Practise this', 'puzzles', () => { this.stop(); app.practise(this.target); }); this.skip = link('Skip to the next principle ›', () => this.following());
    this.side.append(this.coach.el, h('p', { class: 'muted' }, `${p[1]}  ·  ${names.show(p[2])}`), this.list.el, this.skip); this.buttons(this.other, [this.hint, this.train, this.again]);
    this.view.setFlip(!this.white); this.view.side = this.white;
    this.at = this.misses = 0; this.cur = -1; this.noHint(); this.goto(0);
    if (!this.mine) this.after(1500, () => this.reply());
  }
  get ended() { return this.at === this.end; }
  get mine() { return !this.ended && this.path[this.at].white === this.white; }
  /** Show the position after n moves; only at the furthest one the learner can move. */
  goto(n) {
    n = Math.max(0, Math.min(this.at, n));
    if (n === this.cur) return;
    this.cur = n; const m = n ? this.path[n].last : null, own = n && this.path[n - 1].white === this.white;
    this.noHint(); this.view.arrows([]); this.view.show(this.path[n], m); this.view.badge(own ? m.to : 0, own ? 'best' : null);
    this.view.free = n === this.at && this.mine;
    this.list.show(this.sans.slice(0, this.at), {}, n, this.first.ply); this.progress(this.at / this.end);
    this.hint.hidden = this.skip.hidden = this.ended; this.other.hidden = !this.ended; this.train.hidden = !this.ended || !this.target; this.again.hidden = !this.at; this.hint.disabled = !this.view.free;
    this.tell(own);
  }
  because(i) { const san = names.san(this.sans[i]), w = this.path[i].white; return ['', (w === this.white ? `You played ${san}. ` : `${coach.side(w)} answers ${san}. `) + names.movesIn(this.why[i]), null]; }
  tell(own) {
    const n = this.cur, rows = !n ? [['', names.movesIn(this.text), null]] : [...(n > 1 && !own ? [this.because(n - 2)] : []), this.because(n - 1)];
    if (n === this.end) rows.push(['', 'Now look at the board. ' + names.movesIn(this.caption), null]);
    else if (n === this.at && this.mine) rows.push(['', n < 2 ? `You have ${coach.side(this.white)}. Which move follows this rule?` : 'How do you go on?', null]);
    this.coach.lesson(null, own && n === this.at ? this.ended ? 'Well done' : praise() : this.name, rows);
  }
  onMove(m) {
    const before = this.path[this.at], want = this.path[this.at + 1].last;
    if (same(m, want)) { mood.judge(true); sound.right(mood.streak); return this.advance(); }
    this.misses++; mood.judge(false); sound.play('wrong', .13);
    const broken = coach.principle(before, m, false);
    this.view.free = false; this.view.show(before.push(m)); this.view.badge(m.to, broken ? 'mistake' : 'inaccuracy');
    this.coach.lesson(null, 'Not this one', [['', coach.grumble(mood.level, before, m) + ' ' + (broken ? broken[1] : `With ${names.san(before.san(m))} you ${coach.does(before, m)} But I want to show you something else here.`), broken && broken[0] !== this.k ? broken[0] : null],
      ['', this.misses < 2 ? coach.hint(before, want) : 'Look at the arrow. Play that move, then I will tell you why.', null]], mood.level >= 2 ? [coach.sorry(before, m)] : []);
    this.after(1000, () => this.backAgain());
  }
  backAgain() {
    const m = this.path[this.at + 1].last;
    this.view.show(this.path[this.at], this.at ? this.path[this.at].last : null); this.view.arrows(this.misses > 1 ? [[m.from, m.to, MARK]] : []); this.view.free = true;
  }
  advance() {
    this.at++; this.misses = 0; this.noHint(); this.goto(this.at);
    if (this.ended) this.finish(); else if (!this.mine) this.after(1300, () => this.reply());
  }
  reply() { if (!this.ended && !this.mine) this.advance(); }
  finish() {
    const known = this.store.get('principles'), old = known.includes(this.k), xp = old ? 2 : 10;
    if (!old) this.store.set('principles', [...known, this.k]);
    this.store.addXp(xp); this.coach.points(xp); this.coach.horse.act('win'); this.other.focus({ preventScroll: true });
  }
  showHint() { if (this.view.free) this.giveHint(this.at, this.path[this.at], this.path[this.at + 1].last); }
  following() { this.stop(); const l = this.app.principles, i = l.findIndex(x => x[0] === this.k); this.app.swap(new Principle(this.app, l[(i + 1) % l.length][0], this.back)); }
  resume() { if (!this.ended) this.after(500, () => this.mine ? this.backAgain() : this.reply()); }
  key(k) { if (k === ' ' && this.ended) this.following(); else if (k === 'ArrowLeft') this.goto(this.cur - 1); else if (k === 'ArrowRight') this.goto(this.cur + 1); else return false; return true; }
}
