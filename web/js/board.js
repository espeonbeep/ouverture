// The board on the page: animated pieces, dragging, clicking, keyboard, arrows and badges.
import { sq, file, rank, square } from './rules.js';
import { KINDS } from './rating.js';
import { h } from './ui.js';
import * as sound from './sound.js';

const L = ' PNBRQK', NAMES = ['', 'pawn', 'knight', 'bishop', 'rook', 'queen', 'king'];
export const code = p => (p < 8 ? 'w' : 'b') + L[p & 7];
/** Milliseconds a brilliant move shines */
export const SHINE = 1150;
/** What is highlighted on a board: moves and arrows (the same colour as --mark), and what the coach gives away as a hint. */
export const MARK = '#f28c1b', HINT = '#2487f5';
export const conf = { url: c => c, speed: 190, motion: true, light: false, dots: true, coords: true };

/** Small picture of a position. */
export function mini(pos, flip = false) {
  const at = s => `left:${12.5 * (flip ? 7 - file(s) : file(s))}%;top:${12.5 * (flip ? rank(s) : 7 - rank(s))}%`, out = [];
  if (pos.last) for (const s of [pos.last.from, pos.last.to]) out.push(h('i', { class: 'hl', style: at(s) }));
  pos.b.forEach((p, s) => { if (p) out.push(h('img', { src: conf.url(code(p)), alt: '', draggable: false, style: at(s) })); });
  return out;
}

export class Board {
  constructor(onMove = null) {
    this.onMove = onMove; this.flip = false; this.free = false; this.side = null; this.loud = true; this.men = new Map(); this.sel = null; this.cursor = 12;
    this.marks = h('div', { class: 'layer' }); this.men_ = h('div', { class: 'layer men' }); this.dots = h('div', { class: 'layer' }); this.top = h('div', { class: 'layer' });
    this.under = h('div', { class: 'layer' }); this.over = h('div', { class: 'layer' });
    this.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); this.svg.setAttribute('viewBox', '0 0 8 8'); this.svg.classList.add('layer');
    this.coords = h('div', { class: 'layer coords' });
    this.live = h('span', { class: 'sr', 'aria-live': 'polite' });
    this.el = h('div', { class: 'board', tabindex: onMove ? 0 : null, role: onMove ? 'application' : 'img', 'aria-label': onMove ? 'Chess board. Arrow keys move the cursor, Enter picks up and puts down a piece.' : 'Chess board' },
      this.coords, this.marks, this.under, this.men_, this.dots, this.svg, this.over, this.top, this.live);
    if (onMove) {
      this.el.addEventListener('pointerdown', e => this.down(e)); this.el.addEventListener('pointermove', e => this.drag(e));
      this.el.addEventListener('pointerup', e => this.up(e)); this.el.addEventListener('pointercancel', () => this.cancel());
      this.el.addEventListener('keydown', e => this.key(e)); this.el.addEventListener('blur', () => this.ring?.remove());
    }
    this.setFlip(false);
  }
  xy(s) { return this.flip ? [7 - file(s), rank(s)] : [file(s), 7 - rank(s)]; }
  put(el, s) { const [x, y] = this.xy(s); el.style.transform = `translate(${x * 100}%,${y * 100}%)`; return el; }
  cell(cls, s, ...kids) { return this.put(h('div', { class: 'cell ' + cls }, kids), s); }
  setFlip(f) {
    this.flip = f;
    this.coords.replaceChildren(...(conf.coords ? [...Array(8).keys()].flatMap(i => {
      const a = square(f ? 7 : 0, i), b = square(i, f ? 7 : 0), tone = s => (file(s) + rank(s)) % 2 ? 'lt' : 'dk';
      return [this.cell('co r ' + tone(a), a, String(i + 1)), this.cell('co f ' + tone(b), b, 'abcdefgh'[i])];
    }) : []));
    for (const [s, m] of this.men) this.put(m.el, s);
    this.paintMarks(); this.arrows(this.arr || []);
  }
  image(p) { return h('img', { src: conf.url(code(p)), alt: '', draggable: false }); }

  show(pos, last = pos.last) {
    const old = this.pos, gone = [], fresh = [];
    if (this.lit != null && pos.b[this.lit] !== old?.b[this.lit]) this.dim();
    this.cancel(); this.pos = pos; this.last = last;
    for (let s = 0; s < 64; s++) {
      const p = pos.b[s], m = this.men.get(s);
      if (m && m.p === p) continue;
      if (m) { gone.push([s, m]); this.men.delete(s); }
      if (p) fresh.push([s, p]);
    }
    const near = (a, b) => Math.hypot(file(a) - file(b), rank(a) - rank(b));
    for (const [s, p] of fresh) {
      let c = gone.filter(([, m]) => m.p === p).sort((a, b) => near(a[0], s) - near(b[0], s))[0];
      if (!c && last?.promo && last.to === s) c = gone.find(([q]) => q === last.from);
      if (c) {
        gone.splice(gone.indexOf(c), 1);
        const m = c[1];
        if (m.p !== p) { m.p = p; m.el.querySelector('img').src = conf.url(code(p)); }
        if (this.dropped === s) { m.el.style.transition = 'none'; this.put(m.el, s); void m.el.offsetWidth; m.el.style.transition = ''; } else { m.el.style.zIndex = 3; this.put(m.el, s); setTimeout(() => { m.el.style.zIndex = ''; }, conf.speed + 40); }
        this.men.set(s, m);
      } else { const el = this.cell('man' + (old ? ' in' : ''), s, this.image(p)); this.men.set(s, { p, el }); this.men_.append(el); }
    }
    for (const [, m] of gone) { m.el.classList.add('out'); setTimeout(() => m.el.remove(), conf.speed); }
    this.dropped = null;
    this.badge(); this.paintMarks(); this.seen?.(pos);
    if (this.loud && last && pos.prev && old && old.key === pos.prev.key) { sound.play(sound.forMove(pos.prev, last, pos, this.side === null || this.side === pos.prev.white)); this.live.textContent = pos.prev.san(last); }
  }
  paintMarks() {
    if (!this.pos) return;
    const m = this.last ? [this.cell('hl', this.last.from), this.cell('hl', this.last.to)] : [];
    if (this.pos.check()) m.push(this.cell('chk', this.pos.king(this.pos.white)));
    for (const [a, b] of this.arr || []) if (a === b) m.push(this.cell('tip', a));
    if (this.sel != null) m.push(this.cell('sel', this.sel));
    this.marks.replaceChildren(...m);
    this.dots.replaceChildren(...(this.sel != null && conf.dots ? [...new Set(this.targets(this.sel).map(x => x.to))].map(t => this.cell(this.pos.b[t] ? 'dot cap' : 'dot', t)) : []));
  }
  arrows(list) {
    this.arr = list; this.svg.replaceChildren(); this.paintMarks();       // the same square twice marks the piece on it
    for (const [a, b, color] of list) {
      if (a === b) continue;
      const [x1, y1] = this.xy(a).map(v => v + .5), [x2, y2] = this.xy(b).map(v => v + .5), n = Math.hypot(x2 - x1, y2 - y1), el = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      const ux = (x2 - x1) / n, uy = (y2 - y1) / n, P = (d, w) => `${x1 + ux * d - uy * w} ${y1 + uy * d + ux * w}`, e = n - .12;
      el.setAttribute('d', `M${P(.3, .09)}L${P(e - .36, .09)}L${P(e - .36, .24)}L${P(e, 0)}L${P(e - .36, -.24)}L${P(e - .36, -.09)}L${P(.3, -.09)}Z`); el.setAttribute('fill', color);
      el.setAttribute('opacity', .8); this.svg.append(el);
    }
  }
  dim() { this.under.replaceChildren(); this.over.replaceChildren(); this.men_.querySelector('.lit')?.classList.remove('lit'); clearTimeout(this.dark); this.lit = null; }
  /** The only good move that gets a show: light, a gleam and small stars. It waits until the piece has arrived. */
  shine(s) {
    this.dim();
    if (!conf.motion || !conf.speed) return;
    this.lit = s; this.el.style.setProperty('--late', conf.speed + 'ms');
    this.under.append(this.cell('shine', s, h('i'), h('i'), h('i')));
    this.over.append(this.cell('gleam', s, h('i')), this.cell('stars', s, [...Array(10).keys()].map(k => h('i', { style: `--a:${36 * k - 18}deg;--d:${k % 2 ? 80 : 112}%;--z:${k % 2 ? .7 : 1};--c:${['#fff', '#63e0d4', '#ffe08a'][k % 3]}` }))));
    this.men.get(s)?.el.classList.add('lit');
    this.dark = setTimeout(() => this.dim(), SHINE + conf.speed);
  }
  badge(s, kind) {
    this.mark = [s, kind]; const was = this.shown; this.shown = kind ? s + kind : '';
    if (kind === 'brilliant' && was !== this.shown) this.shine(s);
    this.top.replaceChildren(...(kind ? [this.cell(['inaccuracy', 'miss', 'mistake', 'blunder'].includes(kind) ? 'bdg bad' : kind === 'brilliant' && this.lit === s ? 'bdg star' : 'bdg', s, h('b', { style: `background:${KINDS[kind][2]}` }, KINDS[kind][1]))] : []));
  }

  // --- input
  mine(s) { return this.free && this.pos.own(s) && (this.side === null || this.side === this.pos.white); }
  targets(s) { return this.pos.legal().filter(m => m.from === s); }
  hit(e) {
    const r = this.el.getBoundingClientRect(), x = Math.floor((e.clientX - r.left) / r.width * 8), y = Math.floor((e.clientY - r.top) / r.height * 8);
    return x < 0 || x > 7 || y < 0 || y > 7 ? -1 : this.flip ? square(7 - x, y) : square(x, 7 - y);
  }
  down(e) {
    if (e.button || !this.pos || this.choosing) return;
    const s = this.hit(e);
    if (this.sel != null && s !== this.sel && this.targets(this.sel).some(m => m.to === s)) return this.try(this.sel, s);
    if (!this.mine(s)) { this.sel = null; return this.paintMarks(); }
    this.again = this.sel === s; this.sel = s; this.held = { s, x: e.clientX, y: e.clientY, on: false };
    try { this.el.setPointerCapture(e.pointerId); } catch { /* synthetic event */ }
    this.paintMarks();
  }
  drag(e) {
    const d = this.held;
    if (!d) return;
    if (!d.on && Math.hypot(e.clientX - d.x, e.clientY - d.y) < 5) return;
    const el = this.men.get(d.s).el, r = this.el.getBoundingClientRect(), c = r.width / 8;
    d.on = true; el.classList.add('held'); el.style.transform = `translate(${e.clientX - r.left - c / 2}px,${e.clientY - r.top - c / 2}px)`;
  }
  up(e) {
    const d = this.held;
    if (!d) return;
    this.held = null;
    if (!d.on) { if (this.again) { this.sel = null; this.paintMarks(); } return; }
    const el = this.men.get(d.s).el, s = this.hit(e);
    el.classList.remove('held');
    if (this.targets(d.s).some(m => m.to === s)) { this.dropped = s; el.style.transition = 'none'; this.put(el, s); void el.offsetWidth; el.style.transition = ''; this.try(d.s, s); } else { if (s >= 0 && s !== d.s && this.pos.check()) sound.play('illegal'); this.put(el, d.s); }
  }
  cancel() { if (this.held) { const m = this.men.get(this.held.s); m.el.classList.remove('held'); this.put(m.el, this.held.s); } this.held = null; this.sel = null; this.choosing?.remove(); this.choosing = null; }
  try(a, b) {
    const ms = this.targets(a).filter(m => m.to === b);
    this.sel = null; this.paintMarks();
    if (ms.length < 2) return this.onMove(ms[0]);
    const [x, y] = this.xy(b), close = m => { this.choosing.remove(); this.choosing = null; if (m) this.onMove(m); else { this.dropped = null; this.put(this.men.get(a).el, a); } };
    this.choosing = h('div', { class: 'promo', style: `left:${x * 12.5}%;${y < 4 ? 'top:0' : 'bottom:0'}`, onpointerdown: e => e.stopPropagation() },
      ms.map(m => h('button', { type: 'button', 'aria-label': 'Promote to ' + NAMES[m.promo], onclick: () => close(m) }, this.image(m.promo + (this.pos.white ? 0 : 8)))));
    this.el.append(this.choosing); this.choosing.firstChild.focus();
    this.choosing.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); close(null); this.el.focus(); } });
  }
  key(e) {
    const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key];
    if (!this.free || this.choosing || !d && e.key !== 'Enter') return;
    e.preventDefault(); e.stopPropagation();
    if (d) { const k = this.flip ? -1 : 1, f = file(this.cursor) + d[0] * k, r = rank(this.cursor) + d[1] * k; if (f >= 0 && f < 8 && r >= 0 && r < 8) this.cursor = square(f, r); }
    else if (this.sel != null && this.targets(this.sel).some(m => m.to === this.cursor)) this.try(this.sel, this.cursor);
    else { this.sel = this.mine(this.cursor) ? this.cursor : null; this.paintMarks(); }
    const p = this.pos.b[this.cursor];
    this.live.textContent = sq(this.cursor) + (p ? ` ${p < 8 ? 'white' : 'black'} ${NAMES[p & 7]}` : '') + (this.sel === this.cursor ? ', picked up' : '');
    this.ring?.remove(); this.ring = this.cell('ring', this.cursor); this.top.append(this.ring);
  }
}
