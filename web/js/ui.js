// Small helpers for the page and the parts that several screens share.
import { KINDS } from './rating.js';
import * as names from './names.js';
import * as sound from './sound.js';
import { FACES } from './faces.js';
import { SORRY, THANKS } from './coach.js';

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
class Horse {
  constructor() {
    this.el = h('span', { class: 'face', onclick: () => this.act('poke') }); this.wear(mood.face); this.act('hello');
  }
  wear(m) {
    if (m === this.mood) return;
    this.mood = m; this.el.title = MOODS[m];
    const f = FACES[m], g = (k, inner = f[k] || '') => `<g class="h-${k}">${inner}</g>`;
    this.el.innerHTML = `<svg viewBox="0 -8 126 130" aria-hidden="true"><g class="h-all m${m}">${g('fire')}${g('mane')}${g('body')}<g class="h-skull">${g('ear')}${g('jaw')}${g('head')}${g('pupil')}${m === 6 ? '' : g('lid')}${g('brow')}</g>${g('air')}</g></svg>`;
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
    this.head = h('h3'); this.body = h('div', { class: 'talk' }); this.answers = h('div', { class: 'asks' }); this.bubble = h('div', { class: 'bubble', 'aria-live': 'polite' }, this.run, this.head, this.body, this.answers);
    this.horse = new Horse(); this.asks = [];
    this.el = h('div', { class: 'coach' }, this.horse.el, this.bubble);
  }
  title(kind, text) { this.head.replaceChildren(...(kind ? [badge(kind)] : []), text); this.head.hidden = !text; }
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
  part([head, text, key]) { return h('p', null, head && h('b', null, head + ': '), text, key && [' ', link(this.app.principleTitle(key) + ' ›', () => this.app.showPrinciple(key))]); }
  add(...r) { this.body.append(this.part([r[0], r[1], r[2]])); this.horse.react(false, (r[1] || '').length); }
}

/** Moves in notation; a click jumps to the position after the move. */
export class Moves {
  constructor(jump) { this.jump = jump; this.el = h('div', { class: 'moves' }); }
  show(sans, marks = {}, cur = sans.length, start = 0) {
    const kids = [];
    sans.forEach((s, i) => {
      const p = start + i;
      const no = p % 2 === 0 ? `${p / 2 + 1}.` : i ? '' : `${(p + 1) / 2}…`;
      const k = marks[i], g = k && !['book', 'good', 'excellent', 'forced'].includes(k) ? KINDS[k] : null, t = [names.san(s), g && h('span', { style: `color:${g[2]}` }, g[1])];
      const mv = this.jump ? button(t, () => this.jump(i + 1), i + 1 === cur ? 'on' : '') : h('span', { class: i + 1 === cur ? 'mv on' : 'mv' }, t);
      kids.push(no ? h('span', { class: 'nw' }, h('span', { class: 'no' }, no), mv) : mv);
    });
    this.el.replaceChildren(...kids.flatMap(k => [k, ' ']));
    const on = this.el.querySelector('.on');
    if (on) this.el.scrollTop = Math.max(0, on.offsetTop - this.el.clientHeight / 2);
  }
}
