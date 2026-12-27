// Reading PGN: own books with variations, and own games.
import { Pos, uci } from './rules.js';

/** Text -> [{tags, moves: [{m, pos, san, comment, next}] tree}] */
export function parse(text) {
  const out = [];
  let tags = {}, root = null, node, stack = [], bad = 0, body = false;
  const begin = () => { root = { pos: new Pos(), next: [], comment: '' }; node = root; stack = []; bad = 0; };
  const finish = () => { if (root && (root.next.length || Object.keys(tags).length)) out.push({ tags, root }); tags = {}; root = null; body = false; };
  const re = /^\s*\[(\w+)\s+"((?:[^"\\]|\\.)*)"\]\s*$|\{([^}]*)\}|;([^\n]*)|(\()|(\))|(1-0|0-1|1\/2-1\/2|\*)(?=\s|$|\))|\$\d+|([a-hKQRBNO0][a-h1-8xKQRBNO0=+#-]*)|\d+\.*|[^\s]/gm;
  for (const t of text.replace(/^\uFEFF/, '').matchAll(re)) {
    if (t[1]) { if (body) finish(); tags[t[1]] = t[2].replace(/\\(.)/g, '$1'); continue; }
    if (!root) begin();
    if (t[3] !== undefined || t[4] !== undefined) { const c = (t[3] ?? t[4]).replace(/\[%[^\]]*\]/g, '').replace(/\s+/g, ' ').trim(); if (c && !bad) node.comment = (node.comment + ' ' + c).trim(); }
    else if (t[5]) { stack.push([node, bad]); if (node.up) node = node.up; }
    else if (t[6]) { if (stack.length) [node, bad] = stack.pop(); }
    else if (t[7]) { if (!stack.length) finish(); }
    else if (t[8] && !bad) {
      const m = node.pos.parseSan(t[8]);
      body = true;
      if (!m) { bad = 1; continue; }
      const same = node.next.find(x => uci(x.m) === uci(m)), n = same || { m, san: node.pos.san(m), pos: node.pos.push(m), next: [], comment: '', up: node };
      if (!same) node.next.push(n);
      node = n;
    }
  }
  finish();
  return out.filter(g => !g.tags.FEN && /^standard$/i.test(g.tags.Variant || 'standard'));
}
export const mainline = g => { const out = []; for (let n = g.root.next[0]; n; n = n.next[0]) out.push(uci(n.m)); return out; };

/** All variations as edges of the own book: {edges, root, games} */
export function toBook(games) {
  const edges = new Map(); let common = null, n = 0;
  for (const g of games) {
    if (!g.root.next.length) continue;
    n++;
    const main = mainline(g);
    if (!common) common = main; else { let i = 0; while (i < common.length && common[i] === main[i]) i++; common = common.slice(0, i); }
    const todo = [g.root];
    while (todo.length) { const x = todo.pop(); if (x.pos.ply >= 60) continue; for (const c of x.next) { const k = x.pos.key + uci(c.m), old = edges.get(k); edges.set(k, [x.pos.key, uci(c.m), c.san, c.pos.key, c.comment || old?.[4] || '']); todo.push(c); } }
  }
  return { edges: [...edges.values()], root: common || [], games: n };
}
export function toGames(games, user, src) {
  return games.map(g => [g, mainline(g)]).filter(([, mv]) => mv.length >= 4).map(([{ tags: t }, mv]) => ({
    id: t.Link || (t.Site || '').startsWith('http') && t.Site || [t.White, t.Black, t.Date, ...mv.slice(0, 20)].join(' '),
    white: t.White || '?', black: t.Black || '?', result: t.Result || '*', date: t.UTCDate || t.Date || '', side: (t.White || '').toLowerCase() === user.toLowerCase() || !user ? 'w' : 'b', moves: mv.join(' '), src }));
}
