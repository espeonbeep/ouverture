// The opening book: positions, named variations and the courses built from them.
import { Pos, uci as toUci } from './rules.js';
import * as names from './names.js';

export const LICHESS = 1, USER = 8;
const MIN_SHARE = .02, MIN_CLUB = .04, MAX_DEPTH = 26, MIN_OWN = 3;
const START = new Pos().key;
export const games = e => e.w + e.d + e.l;
const plain = s => s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f'’]/g, '').replaceAll('-', ' ');
const sum = (a, f) => a.reduce((n, x) => n + f(x), 0);

const FULL = 12, MOST = 15;       // lines in a chapter before it is divided, chapters of a course
/** Number of moves that all lines share. */
const common = ls => { let n = 0; const a = ls[0].uci; while (n < a.length && ls.every(l => l.uci[n] === a[n])) n++; return n; };
export class Book {
  constructor(rows, list, notes, store) {
    this.rows = rows; this.notes = notes; this.store = store;
    this.at = new Map(); this.hash = new Array(rows.length);
    rows.forEach((r, i) => { const h = r.slice(0, r.indexOf(' ')); this.hash[i] = h; if (!this.at.has(h)) this.at.set(h, i); });
    this.list = list.map(([key, eco, name, line, level, seen, elo]) => ({ key, eco, name, line, level, seen, elo }));
    this.byKey = new Map(this.list.map(n => [n.key, n]));
    this.cache = new Map(); this.past = new Map();
  }
  _head(k) { const r = this.rows[this.at.get(k)]; return r ? r.split(' ', 3) : null; }
  /** [score, best move] of a position, by key */
  pos(k) { const h = this._head(k); return h && h[1] !== 'None' ? [+h[1], h[2] === '-' ? null : h[2]] : [null, null]; }

  /** All known continuations, most frequent first. */
  moves(k) {
    let out = this.cache.get(k);
    if (out) return out;
    const past = [];
    const r = this.rows[this.at.get(k)], seen = new Map();
    if (r) for (const x of r.split(' ').slice(3)) {
      const [uci, san, child, w, d, l, li, src, ...o] = x.split(','), c = this.hash[+child], old = o.map(Number);
      if (src === '-1') past.push({ uci, san, child: c, w: 0, d: 0, l: 0, li: 0, src: 0, cp: this.pos(c)[0], comment: '', old });
      else seen.set(uci, { uci, san, child: c, w: +w, d: +d, l: +l, li: +li, src: +src, cp: this.pos(c)[0], comment: '', old });
    }
    for (const [uci, san, child, comment] of this.store.userEdges(k)) {
      const o = seen.get(uci);
      seen.set(uci, o ? { ...o, src: o.src | USER, comment } : { uci, san, child, w: 0, d: 0, l: 0, li: 0, src: USER, cp: this.pos(child)[0], comment });
    }
    out = [...seen.values()].sort((a, b) => games(b) - games(a) || b.li - a.li || (b.src & 1) - (a.src & 1) || (b.src & 8) - (a.src & 8) || (a.san < b.san ? -1 : a.san > b.san ? 1 : 0));
    this.cache.set(k, out);
    this.past.set(k, past.filter(e => !seen.has(e.uci)).sort((a, b) => sum(b.old, x => x) - sum(a.old, x => x) || (a.san < b.san ? -1 : 1)));
    return out;
  }
  /** The same with the moves that only historical games have. The courses do not use them. */
  movesOld(k) { return [...this.moves(k), ...this.past.get(k)]; }
  has(pos, m) { return this.moves(pos.key).some(e => e.uci === toUci(m)); }
  /** Last named position of the game so far. */
  nameFor(pos) {
    if (!pos.root.std) return null;
    for (let p = pos; p.prev; p = p.prev) { const n = this.byKey.get(p.key); if (n) return n; }
    return null;
  }
  note(pos) { return this.notes[pos.key]; }

  search(text, limit = 400, prefix = '', tier = null) {
    const words = plain(text).split(/\s+/).filter(Boolean), out = [];
    for (const n of this.list) {
      if (!n.line.startsWith(prefix) || tier !== null && names.tier(n.level) !== tier) continue;
      if (words.length) { n.hay ??= plain(n.eco + ' ' + n.name + ' ' + names.pretty(n.name)); if (!words.every(w => n.hay.includes(w))) continue; }
      out.push(n);
    }
    return out.sort((a, b) => a.line.length - b.line.length).slice(0, limit);
  }
  below(line) { const p = line + ' '; return sum(this.list, n => n.line.startsWith(p) ? 1 : 0); }
  /** Notation of a line given in long moves; walks the book, or the rules where it ends. */
  sans(ucis) {
    const out = []; let k = START;
    for (const [i, u] of ucis.entries()) {
      const e = this.moves(k).find(x => x.uci === u);
      if (!e) return ucis.reduce((p, x) => p.push(x), new Pos()).sans();
      out.push(e.san); k = e.child;
    }
    return out;
  }

  /** Key moves of a course, position -> move, so that a gambit is taught as a gambit. The opponent's moves on the way are always part of the course. root: long moves, via: lines in notation */
  keyMoves(root, via, side) {
    const out = new Map();
    for (const line of via) {
      let p = root.reduce((q, x) => q.push(x), new Pos());
      for (const t of line.split(' ')) { const m = p.parseSan(t); p.white === (side === 'w') ? out.set(p.key, toUci(m)) : out.set(p.key + toUci(m), true); p = p.push(m); }
    }
    return out;
  }
  /** The learner's move: their own choice, then a key move of the course, otherwise the most played one that is sound. */
  pick(k, side, fixed = null) {
    let ms = this.moves(k);
    if (!ms.length) return null;
    const own = this.store.override(k, side), mine = ms.find(e => e.uci === own);
    if (mine) return mine;
    const must = fixed?.get(k), key = must && ms.find(e => e.uci === must);
    if (key) return key;
    const s = side === 'w' ? 1 : -1, scored = ms.filter(e => e.cp !== null);
    if (scored.length) {
      const here = this.pos(k)[0], top = Math.max(...scored.map(e => s * e.cp), here === null ? -1e9 : s * here);
      const sound = scored.filter(e => s * e.cp >= top - 40);
      ms = sound.length ? sound : [scored.reduce((a, e) => s * e.cp > s * a.cp ? e : a)];
    }
    const user = ms.filter(e => e.src & USER);
    if (user.length) ms = user;
    const tm = sum(ms, games) || 1, tl = sum(ms, e => e.li) || 1, v = e => games(e) / tm + .3 * e.li / tl;
    return ms.reduce((a, e) => v(e) > v(a) || v(e) === v(a) && s * (e.cp || 0) > s * (a.cp || 0) ? e : a);
  }

  /** Lines of a course: one move for the learner, all important replies of the opponent. root: long moves */
  course(root, side, level = null, via = [], max = 400) {
    const start = root.length, me = side === 'w', stack = [], lines = new Map(), short = new Set(), seen = new Set(), fixed = this.keyMoves(root, via, side);
    let k = START, rootLevel = null;
    for (const [i, san] of this.sans(root).entries()) { const p = this.moves(k).find(e => e.uci === root[i]); k = p ? p.child : root.slice(0, i + 1).reduce((q, x) => q.push(x), new Pos()).key; stack.push([root[i], san, k]); rootLevel = this.byKey.get(k)?.level ?? rootLevel; }
    const leaf = weight => {
      const st = stack.slice(), count = () => st.filter((_, i) => (i % 2 === 0) === me).length;
      let own = count();
      if (own < MIN_OWN) {              // too short: go on with the main moves
        let p = st.reduce((q, x) => q.push(x[0]), new Pos());
        while (own < MIN_OWN && !p.over()) {
          const e = p.white === me ? this.pick(p.key, side, fixed) : this.moves(p.key).reduce((a, x) => !a || games(x) + x.li > games(a) + a.li ? x : a, null);
          if (!e) break;
          st.push([e.uci, e.san, e.child]); p = p.push(e.uci); own = count();
        }
        if (p.over()) own = MIN_OWN;
      }
      while (st.length > start && (st.length % 2 === 1) !== me) st.pop();
      if (st.length <= start) return;
      const id = st.map(x => x[0]).join(' ');
      if (lines.has(id)) return;
      let name = '';
      for (const x of st) name = this.byKey.get(x[2])?.name ?? name;
      lines.set(id, { id, uci: st.map(x => x[0]), san: st.map(x => x[1]), keys: st.map(x => x[2]), weight, name, start, level: 0 });
      if (own < MIN_OWN) short.add(id);
    };
    const walk = (k, weight) => {
      const mine = (stack.length % 2 === 0) === me;
      if (stack.length - start >= MAX_DEPTH) return leaf(weight);
      if (mine && seen.has(k)) return leaf(weight * .05);
      let next = [];
      if (mine) { seen.add(k); const e = this.pick(k, side, fixed); if (e) next = [[e, 1]]; }
      else {
        const ms = this.moves(k), tot = sum(ms, games), tli = sum(ms, e => e.li);
        for (const e of ms) {
          const club = tli ? e.li / tli : 0, share = tot ? games(e) / tot : 0;
          if (fixed.has(k + e.uci) || share >= MIN_SHARE || club >= MIN_CLUB || e.src & (LICHESS | USER) || !tot && !tli && e.src) next.push([e, Math.max(tot && tli ? (share + club) / 2 : share + club, .002)]);
        }
      }
      if (!next.length) return leaf(weight);
      next = [...next.filter(([e]) => fixed.has(k + e.uci)), ...next.filter(([e]) => !fixed.has(k + e.uci))];      // the moves the opening is named after come first
      for (const [e, share] of next) { stack.push([e.uci, e.san, e.child]); walk(e.child, weight * share); stack.pop(); }
    };
    walk(k, 1);
    const ids = [...lines.keys()].sort(), extra = new Set(ids.filter((a, i) => ids[i + 1]?.startsWith(a + ' ')));
    let out = [...lines.values()].sort((a, b) => b.weight - a.weight).filter(l => !extra.has(l.id));
    const full = out.filter(l => !short.has(l.id));
    out = (full.length ? full : out).slice(0, max);
    for (const l of out) l.level = names.lineLevel(level ?? rootLevel ?? 900, l.uci.length - start, l.weight / out[0].weight);
    return out;
  }

  /** The variations of a course as a way through it: a chapter begins where the opponent chooses.
      [{title, uci, san, keys, lines, rest, level}]: the moves to where it begins, the last one is the choice. rest: rare moves together, here the position before the choice.
      The lines get a title and, in at, the ply where they leave the lines before them. */
  chapters(lines, side, title = '') {
    if (!lines.length) return [];
    const by = (ls, n) => { const m = new Map(); for (const l of ls) { const u = l.uci[n] || ''; m.has(u) ? m.get(u).push(l) : m.set(u, [l]); } return m; };
    const fork = (ls, first) => {       // chapters that begin at the next choice of the opponent
      const n = common(ls), kids = by(ls, n), ms = new Map(this.moves(n ? ls[0].keys[n - 1] : START).map(e => [e.uci, e])), all = [...ms.values()], tot = sum(all, games), tli = sum(all, e => e.li), few = [], out = [];
      // how often the opponent goes there; without numbers the size of the branch counts
      const share = u => { const e = ms.get(u); return e && tot + tli ? (tot ? games(e) / tot : 0) + (tli ? e.li / tli : 0) : kids.get(u).length / ls.length; };
      for (const [u, k] of [...kids].sort((a, b) => share(b[0]) - share(a[0]))) ((first ? k.length < 3 && share(u) < .2 : k.length < 4) ? few : out).push(k);
      return few.length < 2 || !out.length ? [...out, ...few].map(k => [k, n + 1, false]) : [...out.map(k => [k, n + 1, false]), [few.flat(), n, true]];
    };
    let found = lines.length > 1 ? fork(lines, true) : [[lines, common(lines), false]];
    for (;;) {
      const big = found.reduce((a, c, i) => !c[2] && (a < 0 || c[0].length > found[a][0].length) ? i : a, -1);
      if (big < 0 || found[big][0].length <= (found.length < MOST ? FULL : found.length < 1.6 * MOST ? 2.5 * FULL : 1e9)) break;
      found.splice(big, 1, ...fork(found[big][0]));
    }
    const order = (ls, ply) => ls.length < 2 || ply > 200 ? ls : [...by(ls, ply).values()].sort((a, b) => sum(b, l => l.weight) - sum(a, l => l.weight)).flatMap(k => order(k, ply + 1));
    const used = names.parts(title).slice(-1);
    return found.map(([ls, ply, rest]) => {
      const c = { uci: ls[0].uci.slice(0, ply), san: ls[0].san.slice(0, ply), keys: ls[0].keys.slice(0, ply), lines: order(ls, ply), rest, level: Math.min(...ls.map(l => l.level)) }, told = this.entitle(c, side, used);
      c.lines.forEach((l, i) => {
        l.at = Math.min(i ? Math.max(...c.lines.slice(0, i).map(x => common([l, x]))) : ply, l.uci.length - 1);
        const own = names.special(l.name);
        if (own && !names.same(own, told)) { l.title = own; told.push(names.plain(own)); }
        else l.title = !i && !rest ? 'Main line' : `${l.at % 2 ? 'Black' : 'White'} plays ${names.sanLine(l.san.slice(l.at, l.at + 1), l.at)}`;
      });
      return c;
    });
  }
  /** Give the chapter its name. used: names that are taken, those of the chapter are added. Returns the names that its lines need not repeat. */
  entitle(c, side, used) {
    const told = [...used], l = c.lines[0], n = c.uci.length; let near = '', own = '';
    for (let i = 1; i <= common(c.lines); i++) {
      const nm = this.byKey.get(l.keys[i - 1])?.name, x = nm ? names.special(nm) : '';
      if (!x || own) continue;
      if (i < n || c.rest) { if (i > l.start && !names.same(x, used.slice(0, 1))) near = x; told.push(...names.parts(nm)); }     // on the way there
      else if (!names.same(x, told)) own = x;     // the name of the position, or the first one that all its lines reach
    }
    const move = names.sanLine(c.san.slice(-1), n - 1), k = (n >> 1) + 1;
    if (c.rest) { c.title = `${side === 'w' ? 'Black' : 'White'}’s other ${k}${{ 1: 'st', 2: 'nd', 3: 'rd' }[k] || 'th'} moves`; if (used.includes(names.plain(c.title))) c.title += ` after ${move}`; }
    else c.title = own || (near ? `${near}, ${move}` : `The ${move} line`);
    used.push(names.plain(c.title));
    return [...told, names.plain(c.title)];
  }

  /** Ply at which the player was the first to leave the book, or null. */
  deviation(ucis, side) {
    let k = START;
    for (const [i, u] of ucis.entries()) {
      const ms = this.moves(k);
      if (!ms.length) return null;
      const e = ms.find(x => x.uci === u);
      if (!e) return (i % 2 === 0) === (side === 'w') ? i : null;
      k = e.child;
    }
    return null;
  }
}
