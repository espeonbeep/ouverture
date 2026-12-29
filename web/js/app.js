// Start, navigation and everything the screens share.
import { LOGO } from './logo.js';
import { Pos, play, playSan, uci } from './rules.js';
import * as names from './names.js';
import * as coach from './coach.js';
import * as sound from './sound.js';
import * as pages from './pages.js';
import { Book } from './book.js';
import { Store } from './store.js';
import { Engine } from './engine.js';
import { conf } from './board.js';
import { Lesson, Tour, Puzzle, Game, Explorer, Guess, Principle } from './screens.js';
import { h, icon, toast, mood } from './ui.js';

const home = document.querySelector('.home'); home.firstChild.innerHTML = LOGO;
const NAV = [['Dashboard', 'dashboard', pages.dashboard], ['Openings', 'openings', pages.openings], ['Principles', 'principles', pages.principles], ['Puzzles', 'puzzles', pages.puzzles], ['Middlegame', 'middlegame', pages.middlegame], ['Endgame', 'endgame', pages.endgame], ['Play', 'play', pages.playPage], ['Game library', 'games', pages.gamesPage], ['Settings', 'options', pages.options]];
const HEADS = { openings: 'Learn', puzzles: 'Practise', play: 'Games' };        // headings in the navigation, above these pages
/** The page a screen belongs to. A game that was started on another page, like an endgame, counts as that page. */
const homeOf = s => s instanceof Game && PAGES[s.back] && s.back !== 'dashboard' ? s.back : s instanceof Puzzle ? 'puzzles' : s instanceof Game ? 'play' : s instanceof Guess ? 'middlegame' : s instanceof Principle ? 'principles' : 'openings';
/** An old or small device, which should not have to do more than it must. */
const weak = () => { const c = navigator.hardwareConcurrency || 8, m = navigator.deviceMemory || 8; return c <= 2 || m <= 2 || c <= 4 && m <= 4; };
const PAGES = Object.fromEntries(NAV.map(([, k, f]) => [k, f]));
const root = document.documentElement, main = document.querySelector('main'), nav = document.querySelector('nav');

const files = new Map();
/** A data file, loaded once. */
function data(name, onbytes) {
  if (!files.has(name)) files.set(name, (async () => {
    const r = await fetch(`data/${name}.json`);
    if (!r.ok) throw new Error(name);
    if (!onbytes || !r.body) return r.json();
    const parts = []; let n = 0;
    for (const rd = r.body.getReader(); ;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); onbytes(name, n += value.length); }
    return JSON.parse(await new Blob(parts).text());
  })().catch(e => { files.delete(name); throw e; }));
  return files.get(name);
}

class App {
  constructor(content, rows, list, notes) {
    this.content = content; this.store = new Store();
    this.principles = content.principles; this.byId = Object.fromEntries(content.courses.map(c => [c.id, c])); this.courses = new Map();
    names.setup(content.short, content.special);
    this.book = new Book(rows, list, notes, this.store);
    const starts = new Map();
    for (const c of content.courses) {
      const add = p => starts.set(p.key, [...(starts.get(p.key) || []), c]), at = playSan(c.line); add(at);
      for (const v of c.via) { let p = at; for (const t of v.split(' ')) { const mine = p.white === (c.side === 'w'); p = p.push(p.parseSan(t)); if (mine) add(p); } }   // the key moves also belong to this course
    }
    coach.setup(Object.fromEntries(this.principles.map(p => [p[0], p[3]])), Object.fromEntries(this.principles.map(p => [p[0], p[4]])), (pos, side) => {
      if (!pos.root.std) return null;
      let best = null; for (const p of pos.path().slice(1, 25)) best = (starts.get(p.key) || []).find(c => c.side === side) || best;
      return best;
    });
    this.engine = new Engine(); this.timers = [];
    this.apply();
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => this.apply());
    new MutationObserver(() => this.apply()).observe(root, { attributeFilter: ['data-theme'] });
    home.onclick = e => { e.preventDefault(); if (!nav.hidden) this.go('dashboard'); };
    nav.append(...NAV.slice(1).flatMap(([t, k]) => [HEADS[k] && h('b', null, HEADS[k]), h('a', { href: '#' + k, onclick: e => { e.preventDefault(); this.go(k); } }, icon(k), t)]).filter(Boolean));
    addEventListener('hashchange', () => { if (location.hash !== this.hash) this.route(); });
    addEventListener('keydown', e => {
      if (!this.screen || e.ctrlKey || e.metaKey || e.altKey || e.target.closest('input,textarea,select,dialog') || e.key === ' ' && e.target.closest('button,a')) return;
      if (this.screen.key(e.key) || e.key === ' ') e.preventDefault();
    });
    this.store.ongoal = () => { sound.play('goal', 1.1); toast('Daily goal reached.'); };
    this.store.onsync = () => { this.fresh(); this.apply(); if (!this.screen && document.activeElement === document.body && !document.querySelector('dialog')) this.route(); };
    const clock = document.querySelector('#panel time'), tick = () => { clock.textContent = new Date().toLocaleString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }).replace(',', ''); };
    tick(); setInterval(tick, 5000);
    document.querySelector('#panel div').append(...NAV.map(([t, k], i) => h('a', { href: '#' + k, title: t, tabindex: -1 }, String(i + 1))));
    this.route(); this.store.connect();
  }
  get elo() { return this.store.get('elo') || 1000; }

  apply() {
    const g = k => this.store.get(k), t = g('theme'), host = root.dataset.theme, dark = t === 'system' ? host ? host === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches : !pages.LOOKS.lights.includes(t);
    const a = pages.LOOKS.accents[g('accent')] || pages.LOOKS.accents.ink, b = pages.LOOKS.boards[g('board')] || pages.LOOKS.boards.slate, look = pages.LOOKS.match[t] || t === 'black' ? t : dark ? 'dark' : 'light';
    if (root.dataset.look !== look) root.dataset.look = look;
    root.style.setProperty('--clear', g('clear') / 100); root.style.setProperty('--size', g('boardsize') / 100);
    root.classList.toggle('dk', dark); root.classList.toggle('solid', !/glass|linux|terminal/.test(t));
    const light = g('power') === 'low' || g('power') === 'auto' && weak();
    root.classList.toggle('still', !g('motion')); root.classList.toggle('light', light); this.engine.light = light;
    for (const [k, v] of [['accent', a[dark ? 3 : 1]], ['soft', a[dark ? 4 : 2]], ['band', dark ? a[4] : a[1]], ['sq-l', b[1]], ['sq-d', b[2]], ['mark', b[3]], ['speed', g('speed') + 'ms']]) root.style.setProperty('--' + k, v);
    root.style.fontSize = 100 * g('scale') + '%';
    names.setNotation(g('notation')); sound.setup(g('sound'), g('volume'), g('coachsound'));
    Object.assign(conf, { light, url: this.pieceUrl.bind(this), speed: g('speed'), motion: g('motion') && !matchMedia('(prefers-reduced-motion: reduce)').matches, dots: g('dots'), coords: g('coords') });
  }
  /** Special themes bring their own accent and board; going back restores the learner's choice. */
  theme(t) {
    const s = this.store, m = pages.LOOKS.match, was = m[s.get('theme')];
    if (m[t] && !was) s.set('plain', [s.get('accent'), s.get('board')]);
    const pair = m[t] || was && (s.get('plain') || ['ink', 'slate']);
    if (pair) { s.set('accent', pair[0]); s.set('board', pair[1]); }
    s.set('theme', t); this.apply();
  }
  pieceUrl(code) { return `pieces/${this.store.get('pieces')}/${code}.svg`; }
  fresh() { this.courses.clear(); this.book.cache.clear(); }
  /** Repeats fn until the page changes. */
  every(ms, fn) { this.timers.push(setInterval(() => { if (!document.hidden) fn(); }, ms)); }

  // --- navigation
  show(el, hash, screen = null) {
    this.timers.forEach(clearInterval); this.timers = [];
    if (this.screen && this.screen !== screen) this.screen.stop();
    this.screen = screen; this.hash = '#' + hash; main.dataset.cwd = `learner@ouverture: ~/${screen ? screen.constructor.name.toLowerCase() : hash.replace(/^c-/, 'openings/').replace('options', 'settings')}`;
    if (screen) mood.enter(screen.place);
    if (location.hash !== this.hash) { if (!location.hash) history.replaceState(null, '', this.hash); else location.hash = this.hash; }
    document.body.classList.toggle('playing', !!screen);
    return el;
  }
  mount(el) { main.replaceChildren(el); scrollTo(0, 0); }
  route() {
    const k = location.hash.slice(1);
    if (this.store.get('elo') === undefined) return this.welcome();
    if (k.startsWith('c-')) { const c = this.byId[k.slice(2)] || this.store.courses().find(x => x.id === k.slice(2)) || this.last?.id === k.slice(2) && this.last; if (c) return this.openCourse(c); }
    this.go(PAGES[k] ? k : 'dashboard');
  }
  welcome() { nav.hidden = true; this.show(null, 'welcome'); this.mount(pages.welcome(this)); }
  go(k) {
    nav.hidden = false; this.show(null, k); this.page = k;
    this.mark(k);
    this.mount(PAGES[k](this));
  }
  /** Show in the navigation where the learner is. */
  mark(k) {
    k === 'dashboard' ? home.setAttribute('aria-current', 'page') : home.removeAttribute('aria-current');
    for (const a of nav.querySelectorAll('a')) { const on = a.hash === '#' + k; on ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); if (on) nav.scrollLeft = a.offsetLeft - nav.clientWidth / 2 + a.clientWidth / 2; }
    for (const a of document.querySelectorAll('#panel a')) a.classList.toggle('on', a.hash === '#' + k);
  }
  swap(screen) { nav.hidden = false; this.show(null, 'board', screen); this.mark(homeOf(screen)); this.mount(screen.el); }
  back(to) {
    if (to instanceof Object) { this.swap(to); to.resume(); }
    else if (to === 'course' && this.last) this.openCourse(this.last);
    else this.go(PAGES[to] ? to : 'dashboard');
  }

  // --- courses
  rootOf(c) { return c.line ? playSan(c.line).line().map(uci) : c.root; }
  course(c) {
    if (!this.courses.has(c.id)) { const lines = this.book.course(this.rootOf(c), c.side, this.byId[c.id]?.level ?? null, this.byId[c.id]?.via); this.courses.set(c.id, { lines, chapters: this.book.chapters(lines, c.side, this.byId[c.id]?.title) }); }
    return this.courses.get(c.id);
  }
  progressOf(c) {
    const ids = this.store.lessons(c.id);
    if (!this.courses.has(c.id) && this.content.sizes[c.id]) { const n = this.content.sizes[c.id]; return [Math.min(Object.keys(ids).length, n), n]; }
    const { lines } = this.course(c);
    return [lines.filter(l => ids[l.id]).length, lines.length];
  }
  /** The way through a course: the open lines of a chapter that suit the learner, then the next chapter, and the harder lines at the end. after: the line that was learned last */
  nextLine(c, after, chapters = this.course(c).chapters) {
    const done = this.store.lessons(c.id), i = Math.max(0, chapters.findIndex(x => x.lines.some(l => l.id === after))), todo = [...chapters.slice(i), ...chapters.slice(0, i)].flatMap(x => x.lines).filter(l => !done[l.id]);
    return todo.find(l => names.fits(l.level, this.elo)) || todo.reduce((a, l) => !a || names.tier(l.level) < names.tier(a.level) ? l : a, null);
  }
  suggestions() {
    const e = this.elo, G = this.content.groups, cs = this.content.courses, solid = ['italian', 'ruy', 'caro', 'najdorf', 'qgd', 'nimzo', 'semislav', 'scandi', 'catalan'];
    return [[G[0], G[2]], [G[1]], [G[3]]].map(g => {
      const all = cs.filter(c => g.includes(c.group)), fit = all.filter(c => names.fits(c.level, e) && !['e5black', 'antisic', 'vlondon'].includes(c.id) && !c.title.startsWith('Against') && (!this.content.gambits.includes(c.id) || c.title.includes('Queen’s'))), v = c => (c.level >= e - 500) * 1e6 + solid.includes(c.id) * 1e5 + c.level;
      return fit.length ? fit.reduce((a, c) => v(c) > v(a) ? c : a) : all.reduce((a, c) => c.level < a.level ? c : a);
    });
  }
  openCourse(c) { this.last = c; nav.hidden = false; this.show(null, 'c-' + c.id); this.page = 'course'; this.mark('openings'); this.mount(pages.course(this, c)); }
  nextLesson(c) { const l = this.nextLine(c); l ? this.lesson(c, l, 'dashboard') : this.openCourse(c); }
  lesson(c, line, back) { this.last = c; this.store.startCourse(c.id, c.title, c.side, this.rootOf(c)); this.swap(Lesson.forLine(this, c, c.title, c.side, line, back)); }
  tour(c, at = 0) { this.last = c; this.swap(new Tour(this, c, at)); }
  openLine(ucis, side) {
    const pos = play(ucis), n = this.book.nameFor(pos), c = { id: `x${pos.key}${side}`, title: n ? names.pretty(n.name) : 'All openings', side, root: ucis };
    if (!this.course(c).lines.length) { this.courses.delete(c.id); return toast('The book has no further moves for this side here. Go back a few moves.'); }
    this.openCourse(c);
  }
  review() { const cards = this.store.due(20); if (cards.length) this.swap(Lesson.review(this, cards, 'dashboard')); }
  showDirectory(prefix, title) { this.filter = { q: '', tier: null, prefix: prefix + ' ', title }; pages.openTab('openings', 1); this.go('openings'); }
  showGames(prefix, title) { this.gameFilter = { q: '', prefix, title }; pages.openTab('games', 0); this.go('games'); }

  // --- exercises
  masterGames() { return data('games'); }
  async pickPuzzle(theme, rating) {
    const c = this.content, t = theme ? c.themeOrder.indexOf(theme) : -1, seen = this.store.d.puzzles;
    for (const span of [120, 250, 500, 3000]) {
      const bands = c.bands.filter(b => b + 99 >= rating - span && b <= rating + span), all = (await Promise.all(bands.map(b => data('puzzles/' + b)))).flat();
      const fit = all.filter(p => Math.abs(p[3] - rating) <= span && !seen[p[0]] && (t < 0 || p[4].includes(t)));
      if (fit.length >= (span < 3000 ? 5 : 1)) { const [id, fen, moves, r] = fit[Math.floor(Math.random() * fit.length)]; return { id, fen, moves, rating: r }; }
    }
    return null;
  }
  puzzle(theme, title, back = this.page) { this.swap(new Puzzle(this, theme, title, back)); }
  guess(back = this.page) { this.swap(new Guess(this, back)); }
  play(o) { this.swap(new Game(this, o)); }
  explore(ucis, title, flip, back, o) { this.swap(new Explorer(this, ucis, title, flip, back, o)); }
  structure(title, back) { const [, side, , line, idea, task] = this.content.structures.find(s => s[0] === title); this.play({ pos: playSan(line), side, title, text: names.movesIn(idea + '\n\n' + task), elo: this.store.get('level'), back }); }
  endgame(title, back) { const [g, , , fen, goal, why] = this.content.endgames.find(e => e[1] === title), pos = new Pos(fen); this.play({ pos, side: pos.white ? 'w' : 'b', title, text: names.movesIn(why), goal, elo: 3200, tag: { title, mate: g === 'Basic mates' }, back }); }
  principleTitle(k) { return this.principles.find(p => p[0] === k)[3]; }
  showPrinciple(k) { this.swap(new Principle(this, k, this.screen instanceof Principle ? this.screen.back : this.screen || this.page)); }
  practise([kind, what]) {
    const c = this.content;
    if (kind === 'puzzle') this.puzzle(what, Object.fromEntries([...c.themes, ...c.endThemes])[what], 'principles');
    else if (kind === 'structure') this.structure(what, 'principles');
    else if (kind === 'endgame') this.endgame(what, 'principles');
    else this.openCourse(this.byId[what]);
  }
}

const SIZE = { content: 1e5, book: 4.8e6, names: 1.7e6, notes: 8e4 }, got = {}, total = Object.values(SIZE).reduce((a, b) => a + b);
async function start() {
  const box = main.querySelector('.load'), fill = box.querySelector('i'), text = box.querySelector('p');
  try {
    const parts = await Promise.all(Object.keys(SIZE).map(n => data(n, (k, v) => { got[k] = Math.min(v, SIZE[k]); fill.style.width = `${100 * Object.values(got).reduce((a, b) => a + b) / total}%`; })));
    const app = new App(...parts);
    if (location.hostname === 'localhost') window.ouverture = app;
  } catch (e) {
    console.error(e);
    text.textContent = 'The opening book could not be loaded. Check your connection.';
    box.append(h('button', { type: 'button', class: 'primary', onclick: () => location.reload() }, 'Try again'));
  }
}
start();
