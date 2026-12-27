// Chess rules: positions, legal moves, notation. A position never changes; push() returns a new one.
// Squares 0..63 (a1 = 0). Pieces: 1 pawn, 2 knight, 3 bishop, 4 rook, 5 queen, 6 king; black pieces + 8.
export const PAWN = 1, KNIGHT = 2, BISHOP = 3, ROOK = 4, QUEEN = 5, KING = 6;
export const START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
const LETTERS = ' PNBRQK', CASTLE = 'KQkq';
export const file = s => s & 7, rank = s => s >> 3, square = (f, r) => r * 8 + f;
export const sq = s => 'abcdefgh'[s & 7] + ((s >> 3) + 1);
export const parseSq = t => t.charCodeAt(0) - 97 + (t.charCodeAt(1) - 49) * 8;
export const type = p => p & 7, isWhite = p => p > 0 && p < 8;
export const dist = (a, b) => Math.max(Math.abs(file(a) - file(b)), Math.abs(rank(a) - rank(b)));

const JUMPS = { 2: [[1, 2], [2, 1], [2, -1], [1, -2], [-1, -2], [-2, -1], [-2, 1], [-1, 2]], 6: [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]] };
const DIAG = [[1, 1], [1, -1], [-1, 1], [-1, -1]], STRAIGHT = [[1, 0], [-1, 0], [0, 1], [0, -1]];
const walk = dirs => Array.from({ length: 64 }, (_, s) => dirs.map(([df, dr]) => {
  const out = [];
  for (let f = file(s) + df, r = rank(s) + dr; f >= 0 && f < 8 && r >= 0 && r < 8; f += df, r += dr) out.push(square(f, r));
  return out;
}).filter(x => x.length));
const hop = jumps => walk(jumps).map(rays => rays.map(r => r[0]));
const TO = { 2: hop(JUMPS[2]), 6: hop(JUMPS[6]) }, RAYS = { 3: walk(DIAG), 4: walk(STRAIGHT) };
RAYS[5] = RAYS[3].map((x, i) => [...x, ...RAYS[4][i]]);
const PAWNS = [hop([[-1, -1], [1, -1]]), hop([[-1, 1], [1, 1]])];   // attacked squares by colour (1 = white)

export const uci = m => sq(m.from) + sq(m.to) + (m.promo ? 'nbrq'[m.promo - 2] : '');
export const fromUci = u => ({ from: parseSq(u), to: parseSq(u.slice(2)), promo: u[4] ? 'nbrq'.indexOf(u[4]) + 2 : 0 });
export const same = (a, b) => !!a && !!b && a.from === b.from && a.to === b.to && (a.promo || 0) === (b.promo || 0);

export function h53(s) {
  let a = 0xdeadbeef, b = 0x41c6ce57;
  for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); a = Math.imul(a ^ c, 2654435761); b = Math.imul(b ^ c, 1597334677); }
  a = Math.imul(a ^ (a >>> 16), 2246822507) ^ Math.imul(b ^ (b >>> 13), 3266489909);
  b = Math.imul(b ^ (b >>> 16), 2246822507) ^ Math.imul(a ^ (a >>> 13), 3266489909);
  return (4294967296 * (2097151 & b) + (a >>> 0)).toString(36);
}

export class Pos {
  constructor(fen = START) {
    const [rows, turn, castle, ep, half, full] = fen.split(' ');
    this.b = new Uint8Array(64);
    let r = 7, f = 0;
    for (const c of rows) {
      if (c === '/') { r--; f = 0; } else if (c > '0' && c < '9') f += +c;
      else { const u = c.toUpperCase(); this.b[square(f++, r)] = LETTERS.indexOf(u) + (c === u ? 0 : 8); }
    }
    this.white = turn !== 'b';
    this.castle = [...CASTLE].reduce((n, c, i) => n | (castle.includes(c) ? 1 << i : 0), 0);
    this.ep = ep && ep !== '-' ? parseSq(ep) : -1;
    this.half = +half || 0; this.full = +full || 1;
    this.prev = null; this.last = null; this.std = fen === START;
  }

  copy() { const p = Object.create(Pos.prototype); Object.assign(p, this); p.b = this.b.slice(); p._legal = p._key = p._fen = undefined; return p; }
  /** Same pieces, other side to move. */
  withTurn(white) { const p = this.copy(); p.white = white; p.ep = -1; return p; }
  get ply() { return 2 * (this.full - 1) + (this.white ? 0 : 1); }
  own(s, white = this.white) { const p = this.b[s]; return p > 0 && (p < 8) === white; }
  foe(s, white = this.white) { const p = this.b[s]; return p > 0 && (p < 8) !== white; }
  type(s) { return this.b[s] & 7; }
  pieces(t, white) { const out = [], c = white ? t : t + 8; for (let s = 0; s < 64; s++) if (this.b[s] === c) out.push(s); return out; }
  all(white) { const out = []; for (let s = 0; s < 64; s++) if (this.own(s, white)) out.push(s); return out; }
  count() { let n = 0; for (const p of this.b) if (p) n++; return n; }
  king(white) { return this.b.indexOf(white ? 6 : 14); }

  attacks(s) {
    const p = this.b[s], t = p & 7;
    if (!t) return [];
    if (t === 1) return PAWNS[p < 8 ? 1 : 0][s];
    if (TO[t]) return TO[t][s].slice().sort((a, b) => a - b);
    const out = [];
    for (const ray of RAYS[t][s]) for (const q of ray) { out.push(q); if (this.b[q]) break; }
    return out.sort((a, b) => a - b);
  }
  attackers(white, s) {
    const out = [], c = white ? 0 : 8, b = this.b;
    for (const q of PAWNS[white ? 0 : 1][s]) if (b[q] === 1 + c) out.push(q);
    for (const q of TO[2][s]) if (b[q] === 2 + c) out.push(q);
    for (const q of TO[6][s]) if (b[q] === 6 + c) out.push(q);
    for (const [k, t] of [[3, 3], [4, 4]]) for (const ray of RAYS[k][s]) for (const q of ray) if (b[q]) { if (b[q] === t + c || b[q] === 5 + c) out.push(q); break; }
    return out.sort((a, b2) => a - b2);
  }
  attacked(white, s) {
    const c = white ? 0 : 8, b = this.b;
    for (const q of PAWNS[white ? 0 : 1][s]) if (b[q] === 1 + c) return true;
    for (const q of TO[2][s]) if (b[q] === 2 + c) return true;
    for (const q of TO[6][s]) if (b[q] === 6 + c) return true;
    for (const t of [3, 4]) for (const ray of RAYS[t][s]) for (const q of ray) if (b[q]) { if (b[q] === t + c || b[q] === 5 + c) return true; break; }
    return false;
  }
  check(white = this.white) { const k = this.king(white); return k >= 0 && this.attacked(!white, k); }

  isCastling(m) { return this.type(m.from) === 6 && Math.abs(file(m.from) - file(m.to)) === 2; }
  isEp(m) { return this.type(m.from) === 1 && file(m.from) !== file(m.to) && !this.b[m.to]; }
  isCapture(m) { return !!this.b[m.to] || this.isEp(m); }
  canCastle(white = this.white) { return (this.castle & (white ? 3 : 12)) > 0; }

  _apply(m) {
    const b = this.b, p = b[m.from], t = p & 7, w = p < 8;
    if (this.isEp(m)) b[m.to + (w ? -8 : 8)] = 0;
    if (this.isCastling(m)) { const right = m.to > m.from, r = right ? m.from + 3 : m.from - 4; b[right ? m.from + 1 : m.from - 1] = b[r]; b[r] = 0; }
    b[m.to] = m.promo ? m.promo + (w ? 0 : 8) : p; b[m.from] = 0;
    return t;
  }
  push(m) {
    if (typeof m === 'string') m = fromUci(m);
    const p = this.copy(), cap = this.isCapture(m), t = p._apply(m);
    p.ep = t === 1 && Math.abs(m.to - m.from) === 16 ? (m.to + m.from) / 2 : -1;
    for (const [s, bits] of [[4, 3], [60, 12], [7, 1], [0, 2], [63, 4], [56, 8]]) if (m.from === s || m.to === s) p.castle &= ~bits;
    p.half = cap || t === 1 ? 0 : this.half + 1;
    if (!this.white) p.full++;
    p.white = !this.white; p.prev = this; p.last = m;
    return p;
  }
  /** Is a move that fits the piece legal, that is, does the own king stay safe? */
  safe(m) {
    const white = this.b[m.from] < 8, save = this.b;
    this.b = save.slice(); this._apply(m);
    const ok = !this.check(white);
    this.b = save;
    return ok;
  }
  legal() {
    if (this._legal) return this._legal;
    const out = [], w = this.white, b = this.b, up = w ? 8 : -8;
    const add = (from, to) => {
      if (this.type(from) === 1 && (to > 55 || to < 8)) for (const promo of [5, 4, 3, 2]) out.push({ from, to, promo });
      else out.push({ from, to, promo: 0 });
    };
    for (let s = 0; s < 64; s++) {
      if (!this.own(s)) continue;
      const t = b[s] & 7;
      if (t === 1) {
        if (!b[s + up]) { add(s, s + up); if (rank(s) === (w ? 1 : 6) && !b[s + 2 * up]) add(s, s + 2 * up); }
        for (const q of PAWNS[w ? 1 : 0][s]) if (this.foe(q) || q === this.ep && !b[q] && rank(q) === (w ? 5 : 2)) add(s, q);
      } else for (const q of this.attacks(s)) if (!this.own(q)) add(s, q);
    }
    const k = w ? 4 : 60, bits = w ? this.castle : this.castle >> 2;
    if (bits & 3 && b[k] === (w ? 6 : 14) && !this.check()) {
      const rook = w ? 4 : 12;
      if (bits & 1 && b[k + 3] === rook && !b[k + 1] && !b[k + 2] && !this.attacked(!w, k + 1)) out.push({ from: k, to: k + 2, promo: 0 });
      if (bits & 2 && b[k - 4] === rook && !b[k - 1] && !b[k - 2] && !b[k - 3] && !this.attacked(!w, k - 1)) out.push({ from: k, to: k - 2, promo: 0 });
    }
    return this._legal = out.filter(m => this.safe(m));
  }
  find(m) { return this.legal().find(x => same(x, m)); }

  mate() { return this.check() && !this.legal().length; }
  stalemate() { return !this.check() && !this.legal().length; }
  bare() {     // insufficient material
    const minor = [];
    for (let s = 0; s < 64; s++) { const t = this.b[s] & 7; if (t === 6 || !t) continue; if (t !== 2 && t !== 3) return false; minor.push([t, (file(s) + rank(s)) & 1]); }
    return minor.length < 2 || minor.every(x => x[0] === 3 && x[1] === minor[0][1]);
  }
  threefold() { let n = 0; for (let p = this; p; p = p.half ? p.prev : null) if (p.key === this.key) n++; return n >= 3; }
  over() { return !this.legal().length || this.bare(); }

  san(m) {
    if (this.isCastling(m)) return this._mark(m, m.to > m.from ? 'O-O' : 'O-O-O');
    const t = this.type(m.from), x = this.isCapture(m) ? 'x' : '';
    let out;
    if (t === 1) out = (x ? 'abcdefgh'[file(m.from)] + 'x' : '') + sq(m.to) + (m.promo ? '=' + LETTERS[m.promo] : '');
    else {
      const twin = this.legal().filter(o => o.to === m.to && o.from !== m.from && this.type(o.from) === t);
      let d = '';
      if (twin.length) {
        const sameFile = twin.some(o => file(o.from) === file(m.from)), sameRank = twin.some(o => rank(o.from) === rank(m.from));
        d = !sameFile ? 'abcdefgh'[file(m.from)] : !sameRank ? String(rank(m.from) + 1) : sq(m.from);
      }
      out = LETTERS[t] + d + x + sq(m.to);
    }
    return this._mark(m, out);
  }
  _mark(m, s) { const a = this.push(m); return s + (a.check() ? a.legal().length ? '+' : '#' : ''); }
  parseSan(s) {
    const t = s.replace(/[+#?!]+/g, '').replace(/0/g, 'O');
    if (/^O-O(-O)?$/.test(t)) return this.legal().find(m => this.isCastling(m) && (m.to < m.from) === (t.length > 3));
    const r = /^([KQRBN])?([a-h])?([1-8])?x?([a-h][1-8])(?:=?([QRBN]))?$/.exec(s.replace(/[+#?!]+/g, ''));
    if (!r) return undefined;
    const ty = r[1] ? LETTERS.indexOf(r[1]) : 1, to = parseSq(r[4]), promo = r[5] ? LETTERS.indexOf(r[5]) : 0;
    return this.legal().find(m => m.to === to && this.type(m.from) === ty && (m.promo || 0) === promo
      && (!r[2] || file(m.from) === r[2].charCodeAt(0) - 97) && (!r[3] || rank(m.from) === r[3] - 1));
  }

  _board() {
    let out = '';
    for (let r = 7; r >= 0; r--) {
      let gap = 0;
      for (let f = 0; f < 8; f++) {
        const p = this.b[square(f, r)];
        if (!p) { gap++; continue; }
        if (gap) out += gap;
        gap = 0; out += p < 8 ? LETTERS[p] : LETTERS[p & 7].toLowerCase();
      }
      if (gap) out += gap;
      if (r) out += '/';
    }
    return out + (this.white ? ' w ' : ' b ') + ([...CASTLE].filter((_, i) => this.castle & 1 << i).join('') || '-');
  }
  /** Identifies the position in the book (without en passant). */
  get key() { return this._key ??= h53(this._board()); }
  get fen() { return `${this._board()} ${this.ep >= 0 ? sq(this.ep) : '-'} ${this.half} ${this.full}`; }

  /** Positions from the first one to this one. */
  path() { const out = []; for (let p = this; p; p = p.prev) out.push(p); return out.reverse(); }
  line() { return this.path().slice(1).map(p => p.last); }
  sans() { const p = this.path(); return p.slice(1).map((x, i) => p[i].san(x.last)); }
  get root() { let p = this; while (p.prev) p = p.prev; return p; }
}

export const play = (moves, pos = new Pos()) => moves.reduce((p, m) => p.push(m), pos);
export const playSan = (text, pos = new Pos()) => text.split(' ').filter(Boolean).reduce((p, s) => p.push(p.parseSan(s)), pos);
