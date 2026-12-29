// Small helpers for the page and the parts that several screens share.
import { KINDS } from './rating.js';
import * as names from './names.js';
import * as sound from './sound.js';
import { FACES } from './faces.js';
import { SORRY, THANKS, loosen } from './coach.js';

export function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'class') el.className = v;
    else if (k === 'style') el.style.cssText = v;
    else if (k in el && typeof v !== 'string') el[k] = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  el.append(...kids.flat(9).filter(k => k != null && k !== false));
  return el;
}
export const button = (text, fn, cls = '', props = {}) => h('button', { type: 'button', class: cls, onclick: fn, ...props }, text);
export const link = (text, fn) => button(text, fn, 'link');
export const out = (text, url) => h('a', { href: url, target: '_blank', rel: 'noopener' }, text);
/** A button with a small drawing; the text can change without it. */
export const tool = (text, ico, fn) => button(text, fn, 'tool', { style: `--i:url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#000' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='${ICONS[ico]}'/></svg>`)}")` });
export const row = (...kids) => h('div', { class: 'row' }, kids);
export const bar = v => { const i = h('i', { style: `width:${Math.round(100 * v)}%` }); const b = h('div', { class: 'bar' }, i); b.set = x => { i.style.width = `${100 * x}%`; }; return b; };
export const select = (id, opts, value, fn, name) => h('select', { id, 'aria-label': name, onchange: e => fn(opts[e.target.selectedIndex][1]) }, opts.map(([t, v]) => h('option', { selected: v === value }, t)));
export const check = (id, text, value, fn) => h('label', { class: 'check' }, h('input', { type: 'checkbox', id, checked: !!value, onchange: e => fn(e.target.checked) }), text);
export const badge = kind => h('span', { class: 'glyph', style: `background:${KINDS[kind][2]}` }, KINDS[kind][1]);

export function toast(text) {
  document.querySelector('.toast')?.remove();
  const t = h('div', { class: 'toast', role: 'status' }, text);
  document.body.append(t); setTimeout(() => t.remove(), 5000);
}
export const confirmBox = (title, text, yes) => new Promise(done => {
  const d = h('dialog', { onclose: () => { d.remove(); done(d.returnValue === 'yes'); } }, h('h2', null, title), h('p', null, text), row(button(yes, () => d.close('yes'), 'primary'), button('Cancel', () => d.close(''))));
  document.body.append(d); d.showModal();
});

/** How angry the coach is, 0 to 5. Every mistake makes it worse, three right moves calm it by one step.
    Each course, puzzle theme and kind of game has a mood of its own. */
export const mood = {
  level: 0, calm: 0, streak: 0, news: '', place: '', others: new Map(),
  enter(place) {
    if (place === this.place) return;
    this.others.set(this.place, [this.level, this.calm, this.streak]);
    [this.level, this.calm, this.streak] = this.others.get(place) || [0, 0, 0]; this.place = place; this.news = '';
  },
  /** 6 is the proud face */
  get face() { return this.streak >= 5 && !this.level ? 6 : this.level; },
  judge(ok) {
    this.streak = ok ? this.streak + 1 : 0;
    this.news = !ok ? 'angry' : this.streak % 5 ? 'nod' : 'proud';
    if (!ok) { this.calm = 0; this.level = Math.min(5, this.level + 1); } else if (++this.calm >= 3) { this.calm = 0; this.level = Math.max(0, this.level - 1); }
  },
  rate(kind) { if (kind !== 'inaccuracy') this.judge(!['miss', 'mistake', 'blunder'].includes(kind)); },
};

const PRAISE = ['Right', 'Nice', 'Well played', 'Strong', 'Superb', 'Unstoppable'];
export const praise = () => PRAISE[Math.max(0, Math.min(PRAISE.length, mood.streak) - 1)];

const TIMES = { nod: 750, angry: 900, proud: 1300, think: 1800, win: 1700, sad: 2000, hello: 900, poke: 600 }, MOODS = ['Friendly', 'Sceptical', 'Annoyed', 'Angry', 'Furious', 'On fire', 'Proud'];
/** The coach's body: a chess knight in parts (faces.js). How they move is in app.css; the app has the same movements in ouverture/horse.py. */
let horses = 0;      // the gradients of each drawing need names of their own
export class Horse {
  constructor() {
    this.el = h('span', { class: 'face', onclick: () => this.act('poke') }); this.wear(mood.face); this.act('hello');
  }
  wear(m) {
    if (m === this.mood) return;
    this.mood = m; this.el.title = MOODS[m];
    const id = this.id ??= ++horses, f = Object.fromEntries(Object.entries(FACES[m]).map(([k, v]) => [k, v.replace(/(id="|url\(#)gr(\w)/g, `$1g${id}$2`).replaceAll('fill="#26507f"', 'style="fill:var(--accent)"')])), g = (k, inner = f[k] || '') => `<g class="h-${k}">${inner}</g>`;
    this.el.innerHTML = `<svg viewBox="0 -15 126 137" aria-hidden="true"><defs>${f.defs || ''}</defs><g class="h-all m${m}">${g('fire')}${g('mane')}${g('body')}<g class="h-skull">${g('jaw')}${g('head')}${g('ear')}${g('pupil')}${m === 6 ? '' : g('lid')}${g('brow')}</g>${g('air')}</g></svg>`;
  }
  act(name) {
    if (name === 'win') this.wear(6);
    clearTimeout(this.timer); this.el.removeAttribute('data-act'); void this.el.offsetWidth; this.el.dataset.act = name;
    this.timer = setTimeout(() => this.el.removeAttribute('data-act'), TIMES[name]);
  }
  /** The mouth moves for as long as it would take to say so many letters. */
  speak(letters) {
    clearTimeout(this.hush); this.el.classList.toggle('talks', letters > 0);
    this.hush = setTimeout(() => this.el.classList.remove('talks'), Math.min(2600, letters * 13));
  }
  /** Put on the face for the mood, answer the last move and speak. */
  react(thinking, letters) {
    const news = mood.news; mood.news = ''; this.wear(mood.face); this.el.style.setProperty('--rage', mood.level);
    if (news === 'angry') sound.snort(mood.level);
    if (news || thinking) this.act(news || 'think');
    this.speak(letters);
  }
}

/** The coach with a speech bubble. */
export class Coach {
  constructor(app) {
    this.app = app;
    this.run = h('span', { class: 'run', hidden: true });
    this.head = h('h3'); this.body = h('div', { class: 'talk' }); this.answers = h('div', { class: 'asks' }); this.bubble = h('div', { class: 'bubble', 'aria-live': 'polite' }, this.run, this.head, this.body);
    this.horse = new Horse(); this.asks = [];
    this.el = h('div', { class: 'coach' }, h('div', { class: 'says' }, this.horse.el, this.bubble), this.answers);
  }
  title(kind, text) {
    this.bubble.classList.toggle('rated', !!kind); this.bubble.style.setProperty('--kind', kind ? KINDS[kind][2] : '');
    this.head.replaceChildren(...(kind ? [badge(kind)] : []), text); this.head.hidden = !text; }
  say(kind, title, text = '') { this.lesson(kind, title, text ? [['', text, null]] : []); }
  /** The learner's side of the conversation: [[question, answer, principle key]] */
  offer(asks) { this.asks = asks; this.answers.replaceChildren(...asks.map(a => button(a[0], () => this.reply(a), 'ask'))); }
  reply(ask) {
    if (!this.asks.includes(ask)) return;
    const turn = this.turn;
    this.offer(this.asks.filter(a => a !== ask));
    const say = h('p', { class: 'you' }, ask[0]); this.body.append(say); say.scrollIntoView({ block: 'nearest' });
    setTimeout(() => {
      if (turn !== this.turn) return;       // the lesson has gone on
      if (ask[0] === SORRY) mood.level = Math.max(0, mood.level - 1);
      this.add('', ask[1], ask[2]); this.body.lastChild.scrollIntoView({ block: 'nearest' });
      if (ask[0] === SORRY || ask[0] === THANKS) this.horse.act('nod');
    }, 420);
  }
  /** New questions take the place of old ones. */
  more(asks) { this.offer([...this.asks.filter(a => !asks.some(n => n[0] === a[0]) && !/^(What will |How do I repair)/.test(a[0])), ...asks]); }
  lesson(kind, title, rows, asks = []) {
    this.turn = (this.turn || 0) + 1; this.offer(asks);
    this.title(kind, title);
    this.body.replaceChildren(...rows.filter(r => r[1]).map(r => this.part(r)));
    const angry = mood.news === 'angry';
    this.run.textContent = `${mood.streak} in a row`; this.run.hidden = mood.streak < 3;
    this.horse.react(title === 'Hint', rows.reduce((n, r) => n + (r[1] || '').length, (title || '').length));
    this.bubble.classList.remove('pop'); void this.bubble.offsetWidth; this.bubble.classList.toggle('pop', !kind || angry);
  }
  points(n) { this.run.textContent = `+${n} points`; this.run.hidden = false; }
  part([head, text, key]) { return h('p', null, head && h('b', null, head + ': '), loosen(text), key && [' ', link(this.app.principleTitle(key) + ' ›', () => this.app.showPrinciple(key))]); }
  add(...r) { this.body.append(this.part([r[0], r[1], r[2]])); this.horse.react(false, (r[1] || '').length); }
}

/** Moves in notation; a click jumps to the position after the move. */
export class Moves {
  constructor(jump) { this.jump = jump; this.el = h('div', { class: 'moves' }); }
  show(sans, marks = {}, cur = sans.length, start = 0) {
    const rows = [];
    sans.forEach((s, i) => {
      const p = start + i, k = marks[i], g = k && !['book', 'good', 'excellent', 'forced'].includes(k) ? KINDS[k] : null;
      const t = [names.san(s), g && h('i', { class: 'glyph', style: `background:${g[2]}`, title: g[0] }, g[1])], cls = 'mv' + (i + 1 === cur ? ' on' : '');
      if (p % 2 === 0 || !i) rows.push(h('div', { class: 'mr' }, h('span', { class: 'no' }, `${Math.floor(p / 2) + 1}.`), p % 2 ? h('span', { class: 'mv' }, '…') : null));
      rows.at(-1).append(this.jump ? button(t, () => this.jump(i + 1), cls) : h('span', { class: cls }, t));
    });
    this.el.replaceChildren(...rows);
    const on = this.el.querySelector('.on');
    if (on) { this.el.scrollTop = Math.max(0, on.offsetTop - this.el.clientHeight / 2); this.el.scrollLeft = Math.max(0, on.offsetLeft + on.parentNode.offsetLeft * (on.offsetParent !== this.el) - this.el.clientWidth / 2); }
  }
}

/** The four arrows that lead through a game. */
export const arrows = (go, now, last) => h('div', { class: 'arrows' }, [['first', 'Start', () => 0], ['prev', 'Previous move', () => now() - 1], ['next', 'Next move', () => now() + 1], ['last', 'End', last]].map(([i, t, n]) => { const b = tool('', i, () => go(Math.max(0, Math.min(last(), n())))); b.title = t; b.setAttribute('aria-label', t); return b; }));

const ICONS = {"first": "M17 6l-6 6 6 6M7 6v12", "prev": "M15 6l-6 6 6 6", "next": "M9 6l6 6-6 6", "last": "M7 6l6 6-6 6M17 6v12", "back": "M15 5l-7 7 7 7",
  "review": "M4 7.500h11v12H4zM8 7.500v-3h12v12h-5M7 13.500l2 2 3.500-4", "undo": "M9 6 4 11l5 5M4 11h10a5.500 5.500 0 0 1 0 8h-3", "again": "M19 12a7 7 0 1 1-2.200-5.100M19 3v4.500h-4.500", "flip": "M8 4v15M8 4 4.500 7.500M8 4l3.500 3.500M16 20V5M16 20l-3.500-3.500M16 20l3.500-3.500",
  "eye": "M2.500 12C5 7.500 8.500 5.500 12 5.500s7 2 9.500 6.500c-2.500 4.500-6 6.500-9.500 6.500S5 16.500 2.500 12zM12 9.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5", "star": "M12 4l2.400 5.100 5.600.700-4.100 3.800 1.100 5.500-5-2.800-5 2.800 1.100-5.500L4 9.800l5.600-.700z", "dashboard": "M4 11 12 4l8 7v9h-5v-6H9v6H4z",
  "openings": "M12 6C9 4 6 4 3 5v13c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1zM12 6v13",
  "principles": "M9 18h6M10 21h4M8.5 15C6 13 5.5 11 5.5 9.500a6.5 6.5 0 0 1 13 0C18.5 11 18 13 15.5 15z",
  "puzzles": "M4 8h4.500a2.5 2.5 0 1 1 5 0H18v4.500a2.5 2.5 0 1 1 0 5V20H4z",
  "middlegame": "M5 5l10 10M19 5 9 15M4.5 14.500l5 5M19.5 14.500l-5 5M6 18l-2 2M18 18l2 2",
  "endgame": "M12 3v5M9.5 5.500h5M8 20h8M9 20l-1-4C5 14 4.5 9.5 8 9c2-.3 3.5 1 4 2.500C12.5 10 14 8.7 16 9c3.5.5 3 5 0 7l-1 4",
  "play": "M7 4.500v15L19.5 12z",
  "games": "M4 5h16v14H4zM4 9.700h16M4 14.300h16M9 5v14",
  "options": "M4 7h9M17 7h3M4 17h3M11 17h9M15 5a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM9 15a2 2 0 1 0 0 4 2 2 0 0 0 0-4z"};
/** Line drawing for the navigation. */
export const icon = k => { const i = h('i', { class: 'ico i-' + k, 'aria-hidden': true }); i.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${ICONS[k]}"/></svg>`; return i; };

/** The closing screen: the coach, what was reached and what comes next.
    o: {head, text, mood: win, draw or loss, accuracy, counts: [[kind, number]], note, points, buttons: [[text, function]]} */
export function result(o, { motion = true, light = false } = {}) {
  const horse = new Horse(), box = h('div', { class: 'box' }), d = h('dialog', { class: 'result ' + o.mood, 'aria-label': o.head, onclose: () => d.remove(), onclick: e => { if (e.target === d) d.close(); } }, box);
  horse.wear({ win: 6, draw: 0, loss: 1 }[o.mood]);
  const col = o.accuracy >= 75 ? 'var(--good)' : o.accuracy >= 50 ? '#d9a531' : '#c8553d', ring = h('div', { class: 'ringed', role: 'img', 'aria-label': `Accuracy ${o.accuracy} %` });
  ring.innerHTML = `<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="42" stroke="var(--line)"/><circle class="part" cx="50" cy="50" r="42" stroke="${col}" pathLength="100" stroke-dasharray="${o.accuracy} 100" transform="rotate(-90 50 50)"/></svg><b>${Math.round(o.accuracy)} %</b><span>accuracy</span>`;
  box.append(...[horse.el, h('h2', null, o.head), o.text && h('p', { class: 'muted' }, o.text),
    (o.accuracy != null || o.counts?.length) && h('div', { class: 'score' }, o.accuracy != null && ring, o.counts?.length > 0 && h('ul', { class: o.counts.length > 5 ? 'two' : '' }, o.counts.map(([k, n]) => h('li', null, badge(k), h('b', null, String(n)), h('span', { class: 'muted' }, KINDS[k][0]))))),
    o.note && h('p', null, o.note), o.points > 0 && h('span', { class: 'run' }, `+${o.points} points`),
    h('div', { class: 'row' }, o.buttons.map(([t, fn], i) => button(t, () => { d.close(); fn?.(); }, i ? '' : 'primary')))].filter(Boolean));
  if (o.mood === 'win' && motion) {       // confetti from both lower corners
    const rnd = (a, b) => a + Math.random() * (b - a), colours = ['#e0a92e', '#4f9a94', '#c8553d', '#5b7fc7', '#8c6bb1', '#7fa650'];
    const party = h('div', { class: 'party', 'aria-hidden': true }, [...Array(light ? 18 : 70).keys()].map(i => h('i', { style: `--x:${(i % 2 ? -1 : 1) * rnd(12, 62)}vw;--y:${-rnd(45, 95)}vh;--r:${rnd(300, 1200)}deg;--c:${colours[i % 6]};--t:${rnd(0, .45)}s;--s:${rnd(6, 11)}px;${i % 2 ? 'right' : 'left'}:0` })));
    d.append(party); setTimeout(() => party.remove(), 3600);
  }
  document.body.append(d); d.showModal(); box.querySelector('.primary').focus(); horse.act({ win: 'win', draw: 'nod', loss: 'sad' }[o.mood]);
  return d;
}
