// Progress and settings. Kept in this browser and, if the page around it offers one, also in the reader's private storage.
const DEFAULTS = { goal: 40, theme: 'system', accent: 'ink', board: 'slate', pieces: 'cburnett', scale: 1, notation: 'en', think: .4, level: 1200, puzzle_rating: 1200,
  coach: 'full', speed: 190, motion: true, power: 'auto', sound: 'wood', coachsound: true, volume: 60, evalbar: true, coords: true, dots: true, group_by: 0, clear: 80, boardsize: 100, principles: [], only_mine: false, lichess: '', chesscom: '' };
const PARTS = ['kv', 'days', 'started', 'drops', 'lessons', 'cards', 'override', 'puzzles', 'endgames', 'own', 'mygames'];
const PREFIX = 'ouverture.', OLD = 'tabiya.';     // OLD: the prefix before the new name
export const day = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
export const shift = n => { const d = new Date(); d.setHours(12); d.setDate(d.getDate() + n); return d; };

export class Store {
  constructor() {
    this.d = {}; this.dirty = new Set(); this.remote = null; this.onsync = () => {};
    for (const p of PARTS) { try { const was = localStorage.getItem(OLD + p); if (was !== null) { if (localStorage.getItem(PREFIX + p) === null) localStorage.setItem(PREFIX + p, was); localStorage.removeItem(OLD + p); } } catch { /* storage full or blocked */ } }
    for (const p of PARTS) { try { this.d[p] = JSON.parse(localStorage.getItem(PREFIX + p)) || {}; } catch { this.d[p] = {}; } }
    this.index();
  }
  index() {
    this.edges = new Map();
    for (const o of Object.values(this.d.own)) for (const [parent, ...e] of o.edges || []) { if (!this.edges.has(parent)) this.edges.set(parent, new Map()); const g = this.edges.get(parent), old = g.get(e[0]); g.set(e[0], old && !e[3] ? old : e); }
  }
  save(...parts) {
    for (const p of parts) {
      try { localStorage.setItem(PREFIX + p, JSON.stringify(this.d[p])); } catch { /* storage full or blocked: the session still works */ }
      this.dirty.add(p);
    }
    clearTimeout(this.timer); this.timer = setTimeout(() => this.push(), 2500);
  }

  // --- the reader's private storage: globalThis.privateStorage() gives a collection or nothing
  async connect() {
    try {
      const col = await globalThis.privateStorage?.();
      if (!col) return;
      const snap = await col.get();
      if (snap.metadata?.fromCache) return;
      for (const doc of snap.docs) if (PARTS.includes(doc.id)) { try { this.merge(doc.id, JSON.parse(doc.data().json)); } catch { /* unreadable entry: keep ours */ } }
      this.remote = col; this.index();
      for (const p of PARTS) { try { localStorage.setItem(PREFIX + p, JSON.stringify(this.d[p])); } catch { /* see save() */ } if (Object.keys(this.d[p]).length) this.dirty.add(p); }
      this.push(); this.onsync();
    } catch { /* not available here */ }
  }
  /** Progress from two devices: the later entry wins, points never shrink. */
  merge(part, other) {
    const mine = this.d[part];
    if (part === 'lessons') { for (const [c, ls] of Object.entries(other)) { mine[c] ??= {}; for (const [l, v] of Object.entries(ls)) if (!(mine[c][l]?.t >= v.t)) mine[c][l] = v; } return; }
    for (const [k, v] of Object.entries(other)) {
      if (part === 'days') mine[k] = Math.max(mine[k] || 0, v);
      else if (mine[k] === undefined || (v?.t || 0) > (mine[k]?.t || 0)) mine[k] = v;
    }
  }
  async push() {
    if (!this.remote || this.busy) return;
    this.busy = true;
    for (const p of [...this.dirty]) {
      this.dirty.delete(p);
      try { await this.remote.doc(p).set({ json: JSON.stringify(this.d[p]) }); } catch { /* too large or offline: it stays in this browser */ }
    }
    this.busy = false;
    if (this.dirty.size) this.timer = setTimeout(() => this.push(), 2500);
  }

  get(k) { return this.d.kv[k] ? this.d.kv[k].v : DEFAULTS[k]; }
  set(k, v) { this.d.kv[k] = { v, t: Date.now() }; this.save('kv'); }

  addXp(n) { const d = day(), was = this.xpOn(d), goal = this.get('goal'); this.d.days[d] = was + n; this.save('days'); if (was < goal && was + n >= goal) this.ongoal?.(); }
  xpOn(d) { return this.d.days[d] || 0; }
  xpTotal() { return Object.values(this.d.days).reduce((a, b) => a + b, 0); }
  streak() { let n = 0, i = this.xpOn(day()) ? 0 : -1; while (this.xpOn(day(shift(i)))) { n++; i--; } return n; }

  startCourse(id, title, side, root) { this.d.started[id] = { title, side, root, t: Date.now() }; this.save('started'); }
  dropCourse(id) { this.d.drops[id] = { t: Date.now() }; this.save('drops'); }
  _live(id, x) { return !(this.d.drops[id]?.t >= x.t); }
  courses() { return Object.entries(this.d.started).filter(([id, c]) => this._live(id, c)).sort((a, b) => b[1].t - a[1].t).map(([id, c]) => ({ id, ...c })); }
  lessons(id) { return Object.fromEntries(Object.entries(this.d.lessons[id] || {}).filter(([, l]) => this._live(id, l))); }
  finishLesson(id, line, acc) { const old = this.lessons(id)[line]; (this.d.lessons[id] ??= {})[line] = { n: Math.min(3, (old?.n || 0) + 1), acc: Math.max(acc, old?.acc || 0), t: Date.now() }; this.save('lessons'); }

  // --- spaced repetition (simplified SM-2)
  card(key, side) { return this.d.cards[key + side]; }
  grade(key, side, uci, line, ok) {
    const c = this.card(key, side), known = c && c.uci === uci;
    let { ivl, ease, reps, lapses } = known ? c : { ivl: 0, ease: 2.4, reps: 0, lapses: 0 };
    if (known && ok && c.due > day()) return;            // practised early: do not stretch the interval
    if (ok) { reps++; ivl = reps === 1 ? 1 : reps === 2 ? 3 : Math.max(4, ivl * ease); }
    else { reps = 0; ivl = 0; lapses++; ease = Math.max(1.4, ease - .2); }
    this.d.cards[key + side] = { key, side, uci, line, due: day(shift(Math.round(Math.min(ivl, 365)))), ivl, ease, reps, lapses, t: Date.now() };
    this.save('cards');
  }
  due(limit = 1e9) { const d = day(); return Object.values(this.d.cards).filter(c => c.uci && c.due <= d).sort((a, b) => b.lapses - a.lapses || (a.due < b.due ? -1 : 1)).slice(0, limit); }
  cardCount() { return Object.values(this.d.cards).filter(c => c.uci).length; }

  override(key, side) { return this.d.override[key + side]?.uci; }
  setOverride(key, side, uci) {
    this.d.override[key + side] = { uci, t: Date.now() };
    const c = this.card(key, side);
    if (c && c.uci !== uci) this.d.cards[key + side] = { t: Date.now() };
    this.save('override', 'cards');
  }
  userEdges(key) { return this.edges.has(key) ? [...this.edges.get(key).values()] : []; }
  addOwn(title, root, edges) { const t = Date.now(); this.d.own['b' + t] = { title, root, edges, t }; this.save('own'); this.index(); }
  dropOwn(id) { this.d.own[id] = { t: Date.now() }; this.save('own'); this.index(); }
  own() { return Object.entries(this.d.own).filter(([, o]) => o.edges).sort((a, b) => b[1].t - a[1].t); }

  puzzleDone(id, ok) { this.d.puzzles[id] = { ok: +ok, t: Date.now() }; this.save('puzzles'); }
  solved(id) { return this.d.puzzles[id]?.ok; }
  puzzleStats() { const v = Object.values(this.d.puzzles); return [v.filter(x => x.ok).length, v.length]; }
  endgameDone(title) { this.d.endgames[title] = { t: Date.now() }; this.save('endgames'); }
  addGame(g) { this.d.mygames[g.id] = { ...g, t: Date.now() }; }

  dump() { return JSON.stringify(this.d); }
  restore(text) { const o = JSON.parse(text); if (!o || typeof o.kv !== 'object') throw new Error('format'); for (const p of PARTS) if (o[p] && typeof o[p] === 'object') this.merge(p, o[p]); this.index(); this.save(...PARTS); }
}
