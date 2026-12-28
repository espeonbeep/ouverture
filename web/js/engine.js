// Stockfish in a worker. Jobs run one after another.
import { fromUci, uci } from './rules.js';
import { MATE } from './rating.js';

/** Result of a finished position, or null. */
export function terminal(p) {
  if (p.mate()) return { cp: p.white ? -MATE : MATE, pv: [], second: null };
  if (p.stalemate() || p.bare() || p.threefold() || p.half >= 100) return { cp: 0, pv: [], second: null };
  return null;
}

export class Engine {
  constructor(base = 'engine/') { this.base = base; this.jobs = []; this.state = 'loading'; this.onstate = () => {}; this.start('stockfish-lite-single.js'); }
  get ok() { return this.state !== 'failed'; }
  start(file) {
    const next = () => { if (this.state === 'ready' || this.file !== file) return; this.w?.terminate(); file.includes('asm') ? this.set('failed') : this.start('stockfish-asm.js'); };
    this.file = file;
    try {
      this.w = new Worker(new URL(this.base + file, document.baseURI));
      this.w.onmessage = e => this.line(String(e.data));
      this.w.onerror = next;
      this.w.postMessage('uci');
      setTimeout(next, 25000);
    } catch { next(); }
  }
  set(s) { this.state = s; this.onstate(s); if (s === 'failed') { for (const j of this.jobs) j.done(null); this.jobs = []; } }
  line(t) {
    if (t === 'uciok') { this.w.postMessage(`setoption name Hash value ${this.light ? 8 : 32}`); this.set('ready'); return this.next(); }
    const j = this.run;
    if (!j) return;
    if (t.startsWith('info ') && t.includes(' pv ')) {
      const n = +(/ multipv (\d+)/.exec(t)?.[1] || 1), s = / score (cp|mate) (-?\d+)/.exec(t), d = +/ depth (\d+)/.exec(t)[1];
      if (!s || / (lower|upper)bound/.test(t)) return;
      let cp = s[1] === 'cp' ? Math.max(-9000, Math.min(9000, +s[2])) : +s[2] > 0 ? MATE - +s[2] : -MATE - +s[2];
      if (!j.pos.white) cp = -cp;
      j.res[n - 1] = { cp, pv: t.split(' pv ')[1].trim().split(' '), depth: d };
    } else if (t.startsWith('bestmove')) {
      this.run = null;
      const best = t.split(' ')[1];
      if (j.kind === 'play') j.done(best && best !== '(none)' ? fromUci(best) : null);
      else { const r = j.res[0]; j.done(r ? { cp: r.cp, pv: r.pv.map(fromUci), second: j.res[1]?.cp ?? null, depth: r.depth } : null); }
      this.next();
    }
  }
  next() {
    if (this.run || this.state !== 'ready' || !this.jobs.length) return;
    const j = this.run = this.jobs.shift(), say = x => this.w.postMessage(x);
    const moves = j.pos.line();
    say(`setoption name MultiPV value ${j.multi}`);
    say(`setoption name UCI_LimitStrength value ${j.elo ? 'true' : 'false'}`);
    if (j.elo) say(`setoption name UCI_Elo value ${j.elo}`);
    say(`position fen ${j.pos.root.fen}` + (moves.length ? ' moves ' + moves.map(uci).join(' ') : ''));
    say(`go movetime ${Math.round(j.ms)}`);
  }
  _put(job) {
    if (!this.ok) return Promise.resolve(null);
    return new Promise(done => { this.jobs.push({ res: [], ...job, done: r => done(job.owner && job.owner.token !== job.token ? null : r) }); this.next(); });
  }
  /** Evaluation from White's view: {cp, pv, second}. Resolves to null if the owner has cancelled. */
  ask(pos, sec, multi = 1, owner = null) {
    const t = terminal(pos);
    if (t) return Promise.resolve(t);
    return this._put({ kind: 'eval', pos, ms: sec * 1000, multi: Math.min(multi, pos.legal().length), owner, token: owner?.token });
  }
  play(pos, elo, owner) {
    const LOW = 1320, legal = pos.legal();
    if (elo < LOW && Math.random() < (LOW - elo) / 2600) { const t = owner.token; return new Promise(r => setTimeout(() => r(owner.token === t ? legal[Math.floor(Math.random() * legal.length)] : null), 350)); }
    return this._put({ kind: 'play', pos, ms: elo >= 3000 ? 500 : 200, multi: 1, elo: elo >= 3000 ? 0 : Math.max(LOW, Math.round(elo)), owner, token: owner.token });
  }
  cancel(owner) { owner.token = {}; const drop = this.jobs.filter(j => j.owner === owner); this.jobs = this.jobs.filter(j => j.owner !== owner); for (const j of drop) j.done(null); }
}
