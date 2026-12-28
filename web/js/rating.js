// Move ratings by the expected-points model.
import { rank, file } from './rules.js';
export const MATE = 10000;
export const KINDS = {
  brilliant: ['Brilliant', '!!', '#1f9d93'], great: ['Great', '!', '#4a7fa8'], best: ['Best', '★', '#6d9a3c'], excellent: ['Excellent', '✓', '#7fa650'],
  good: ['Good', '✓', '#7d9c78'], book: ['Book', 'B', '#9a7a58'], forced: ['Forced', '→', '#7d8580'], inaccuracy: ['Inaccuracy', '?!', '#d9a531'],
  miss: ['Miss', '×', '#d9694f'], mistake: ['Mistake', '?', '#dc8034'], blunder: ['Blunder', '??', '#c23b30'],
};
export const VAL = [0, 1, 3, 3, 5, 9, 100];
export const expected = cp => 1 / (1 + Math.exp(-0.00368208 * Math.max(-MATE, Math.min(MATE, cp))));

/** Material `side` wins by starting to capture on s (static exchange). */
export function see(pos, s, side) {
  const victim = pos.type(s);
  if (!victim) return 0;
  let best = null, val = 0;
  for (const f of pos.attackers(side, s)) {
    const t = pos.type(f);
    if (best && VAL[t] >= val) continue;
    const m = { from: f, to: s, promo: t === 1 && (rank(s) === 0 || rank(s) === 7) ? 5 : 0 };
    if (pos.safe(m)) { best = m; val = VAL[t]; }
  }
  if (!best) return 0;
  const next = Object.create(pos);
  next.b = pos.b.slice();
  next.b[s] = best.promo ? best.promo + (side ? 0 : 8) : next.b[best.from]; next.b[best.from] = 0;
  return Math.max(0, VAL[victim] - see(next, s, !side));
}
const hanging = (pos, me) => Math.max(0, ...pos.all(me).filter(s => pos.type(s) !== 1 && pos.type(s) !== 6).map(s => see(pos, s, !me)));

export function isSacrifice(pos, m) {
  const me = pos.white;
  if (pos.check() && pos.legal().length < 3) return false;
  const got = VAL[pos.type(m.to)], lost = hanging(pos.push(m), me);
  return lost - got >= 2 && lost > hanging(pos, me);
}

/** All scores from White's view. Returns [kind, loss]. */
export function classify(pos, m, bestCp, afterCp, best = null, second = null, inBook = false, prevLoss = 0) {
  const s = pos.white ? 1 : -1, eBest = expected(s * bestCp), eAfter = expected(s * afterCp);
  const played = !!best && best.from === m.from && best.to === m.to && (best.promo || 0) === (m.promo || 0);
  const loss = played ? 0 : Math.max(0, eBest - eAfter);
  if (inBook && loss < .1) return ['book', loss];
  if (pos.legal().length === 1) return ['forced', 0];
  if (loss <= .02 && eAfter >= .45 && eBest < .95 && isSacrifice(pos, m)) return ['brilliant', loss];
  if (played) {      // only the engine's first choice; an equally good move is excellent
    if (second != null) {
      const back = pos.last && pos.last.to === m.to && pos.isCapture(m);
      if (eBest - expected(s * second) >= .1 && !back && eBest >= .4 && expected(s * second) < .9) return ['great', 0];
    }
    return ['best', loss];
  }
  if (loss <= .02) return ['excellent', loss];
  if (loss <= .05) return ['good', loss];
  if (prevLoss >= .1 && loss >= .1 && eBest >= .6 && eAfter >= .4) return ['miss', loss];
  return [loss <= .1 ? 'inaccuracy' : loss <= .2 ? 'mistake' : 'blunder', loss];
}

export function accuracy(losses) {
  if (!losses.length) return null;
  const a = losses.map(x => Math.max(0, Math.min(100, 103.1668 * Math.exp(-4.354 * x) - 3.1669)));
  const harm = a.length / a.reduce((n, x) => n + 1 / Math.max(x, 1), 0);
  return Math.round((a.reduce((n, x) => n + x, 0) / a.length + harm) * 5) / 10;
}
export function fmt(cp) {
  if (cp == null) return '';
  if (Math.abs(cp) === MATE) return '#';
  if (Math.abs(cp) > MATE - 500) return `${cp > 0 ? '' : '-'}M${MATE - Math.abs(cp)}`;
  return (cp >= 0 ? '+' : '-') + (Math.abs(cp) / 100).toFixed(1);
}
