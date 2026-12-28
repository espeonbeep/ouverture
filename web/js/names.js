// Opening names, move notation, levels.
let SHORT = {}, SPECIAL = {}, notation = 'en';
export const setup = (short, special) => { SHORT = short; SPECIAL = special; };
export const setNotation = n => { notation = n; cache.clear(); };
const MOVE = /(?<![A-Za-z])[KQRBN][a-h1-8]?x?[a-h][1-8](?![0-9a-z])/g, cache = new Map();
const DE = { N: 'S', B: 'L', R: 'T', Q: 'D', O: '0' }, FIG = { K: '♔', Q: '♕', R: '♖', B: '♗', N: '♘' };

export function san(s) {
  if (notation === 'de') return s.replace(/[NBRQO]/g, c => DE[c]);
  if (notation === 'fig') return s.replace(/[KQRBN]/g, c => FIG[c]);
  return s;
}
export function movesIn(text) {
  if (notation === 'en') return text;
  text = text.replace(MOVE, san);
  return notation === 'de' ? text.replaceAll('O-O', '0-0') : text;
}
export function pretty(name) {
  if (cache.has(name)) return cache.get(name);
  const i = name.indexOf(':'), fam = i < 0 ? name : name.slice(0, i), rest = i < 0 ? '' : name.slice(i + 1);
  let out = SHORT[fam] ?? fam;
  if (rest) out += ': ' + rest.split(',').map(x => SPECIAL[x.trim()] ?? x.trim()).join(', ');
  out = movesIn(out);
  cache.set(name, out);
  return out;
}
const part = (s, t) => { const i = s.indexOf(t); return i < 0 ? [s, false, ''] : [s.slice(0, i), true, s.slice(i + t.length)]; };
/** [family, variation, sub-variation] */
export function split(name) {
  const [fam, colon, rest] = part(pretty(name), ': ');
  if (!colon) { const [f, , sub] = part(fam, ', '); return [f, '', sub]; }
  const [v, , sub] = part(rest, ', ');
  return /^\d/.test(v) ? [fam, '', rest] : [fam, v, sub];
}
export const plain = s => s.normalize('NFKD').replace(/[^\x00-\x7f]|['’]/g, '').toLowerCase();
const partsOf = name => pretty(name).split(/: |, | - /).map(x => x.trim().replace('Defence', 'Defense')).filter(x => x && !/^(\d|with |without |Main Line)/.test(x));
/** The most exact part of a name: "Two Knights Defense" of "Italian Game: Two Knights Defense, 4.d3". */
export const special = name => name ? partsOf(name).at(-1) || '' : '';
export const parts = name => name ? partsOf(name).map(plain) : [];
const core = x => x.replace(/ (variation|defense|attack|gambit|system|opening|game|line)$/, '');
/** Is this one of the names told before? The kind, like Variation or Attack, does not count. */
export const same = (name, told) => { const a = core(plain(name)); return told.some(t => core(t) === a); };
export function sanLine(sans, start = 0) {
  return sans.map((s, i) => { const p = start + i; return p % 2 === 0 ? `${p / 2 + 1}.${san(s)}` : i === 0 ? `${(p + 1) / 2}…${san(s)}` : san(s); }).join(' ');
}

export const TIERS = [[0, 'Beginner'], [1000, 'Intermediate'], [1400, 'Advanced'], [1800, 'Master']];
export const OWN = [800, 1200, 1600, 2200];       // what is stored when somebody chooses a level for themselves
export const ABOUT = ['You know the rules and want to learn how to start a game.', 'You see simple tactics and know a few openings.', 'You play regularly and know your openings well.', 'You play tournaments and want the whole theory.'];
const even = x => { const r = Math.round(x); return Math.abs(x % 1) === 0.5 ? 2 * Math.round(x / 2) : r; };   // round half to even
export const snap = x => Math.max(400, Math.min(2400, even(x / 50) * 50));
export const tier = l => TIERS.reduce((n, t, i) => l >= t[0] ? i : n, 0);
export const tierName = i => TIERS[i][1];
export const show = l => l ? tierName(tier(l)) : '';
/** Is material of this level right for a player of that level? Harder material comes later. */
export const fits = (level, own) => tier(level) <= tier(own);
export const lineLevel = (base, extra, share) => snap(base + 8 * Math.max(0, extra - 10) + 90 * -Math.log10(Math.max(share, 1e-5)));
