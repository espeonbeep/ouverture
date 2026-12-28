// The coach: puts moves into words, derived from the position, the book and the engine's best reply.
import { PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING, sq, file, rank, square, dist, parseSq, same, play, fromUci } from './rules.js';
import { VAL, see } from './rating.js';
import * as names from './names.js';

const N = ['', 'pawn', 'knight', 'bishop', 'rook', 'queen', 'king'];
const CENTER = ['d4', 'e4', 'd5', 'e5'].map(parseSq), FILES = 'abcdefgh';
export const side = w => w ? 'White' : 'Black';
const lower = s => s.slice(0, 1).toLowerCase() + s.slice(1);
const join = xs => xs.length === 1 ? xs[0] : xs.slice(0, -1).join(', ') + (xs.some(x => x.includes(' and ')) ? ', and ' : ' and ') + xs.at(-1);
const mapGet = (o, k, d) => o[k] ?? d;
let titles = {}, rules = {}, courseFor = () => null;
export const setup = (principles, texts, fn) => { titles = principles; rules = texts; courseFor = fn; };

function pins(b, a, s) {
  const df = Math.sign(file(s) - file(a)), dr = Math.sign(rank(s) - rank(a));
  if (file(s) - file(a) && rank(s) - rank(a) && Math.abs(file(s) - file(a)) !== Math.abs(rank(s) - rank(a))) return false;
  for (let f = file(s) + df, r = rank(s) + dr; f >= 0 && f < 8 && r >= 0 && r < 8; f += df, r += dr) {
    const q = square(f, r);
    if (b.b[q]) return (b.b[q] < 8) === (b.b[s] < 8) && VAL[b.type(q)] > Math.max(VAL[b.type(s)], VAL[b.type(a)], 3);
  }
  return false;
}
function targets(b, s, me) {
  const v = VAL[b.type(s)];
  return b.attacks(s).filter(t => b.foe(t, me) && (b.type(t) === KING || VAL[b.type(t)] > v || see(b, t, me) > 0));
}
const pawnsOn = (b, f, white) => { for (let r = 0; r < 8; r++) { const p = b.b[square(f, r)]; if ((p & 7) === 1 && (white == null || (p < 8) === white)) return true; } return false; };
export function passed(b, s, me) {
  if (b.type(s) !== PAWN) return false;
  return !b.pieces(PAWN, !me).some(q => Math.abs(file(q) - file(s)) <= 1 && (me ? rank(q) > rank(s) : rank(q) < rank(s)));
}
const isolated = (b, s) => !b.pieces(PAWN, b.b[s] < 8).some(q => Math.abs(file(q) - file(s)) === 1);
const home = (b, me) => [[1, KNIGHT], [6, KNIGHT], [2, BISHOP], [5, BISHOP]].map(([f, t]) => [square(f, me ? 0 : 7), t]).filter(([s, t]) => b.b[s] === (me ? t : t + 8)).map(x => x[0]);
const isEnd = b => b.b.reduce((n, p) => { const t = p & 7; return n + (t > 1 && t < 6 ? VAL[t] : 0); }, 0) <= 20;
export const material = (b, me) => b.b.reduce((n, p) => { const t = p & 7; return !t || t === 6 ? n : n + ((p < 8) === me ? VAL[t] : -VAL[t]); }, 0);

/** One sentence on what the move does. */
export function explain(b, m) {
  const me = b.white, pt = b.type(m.from), a = b.push(m), out = [], cap = b.isCapture(m);
  if (a.mate()) return 'Checkmate.';
  if (b.isCastling(m)) out.push('tucks the king away and brings a rook into play');
  else if (cap) out.push(`${b.last && b.last.to === m.to ? 'recaptures' : 'takes'} the ${N[b.type(m.to) || PAWN]} on ${sq(m.to)}`);
  if (m.promo) out.push(`promotes to a ${N[m.promo]}`);
  const reach = a.attacks(m.to), before = b.attacks(m.from);
  const hit = CENTER.filter(s => reach.includes(s)).map(sq), aim = targets(a, m.to, me), safe = see(a, m.to, !me) === 0;
  if (aim.length >= 2 && safe) {
    aim.sort((x, y) => VAL[a.type(y)] - VAL[a.type(x)]);
    out.push(`forks ${join(aim.slice(0, 2).map(s => 'the ' + N[a.type(s)]))}`);
  } else if (a.check()) out.push('gives check');

  if ((pt === KNIGHT || pt === BISHOP) && rank(m.from) === (me ? 0 : 7) && !cap) {
    if (pt === BISHOP && ['b2', 'g2', 'b7', 'g7'].includes(sq(m.to))) out.push('puts the bishop on the long diagonal');
    else out.push(`develops the ${N[pt]}` + (hit.length ? ` and controls ${join(hit)}` : ''));
  } else if (pt === PAWN && !cap) {
    if (CENTER.includes(m.to)) out.push('claims the center');
    else if (hit.length) out.push(`takes control of ${join(hit)}`);
    if (aim.length < 2) for (const s of reach) if (a.foe(s, me) && a.type(s) !== KING) out.push(a.type(s) === PAWN ? `attacks the pawn on ${sq(s)}` : `hits the ${N[a.type(s)]} on ${sq(s)}`);
    if (!CENTER.includes(m.to) && b.pieces(BISHOP, me).some(s => a.attacks(s).length - b.attacks(s).length >= 2)) out.push('opens a diagonal for the bishop');
    if (passed(a, m.to, me) && a.count() < 20) out.push('advances the passed pawn');
  } else if (pt === ROOK && !cap) {
    const f = file(m.to);
    if (rank(m.to) === (me ? 6 : 1)) out.push(me ? 'reaches the seventh rank' : 'reaches the second rank');
    else if (!pawnsOn(a, f)) out.push(`takes the open ${FILES[f]}-file`);
    else if (!pawnsOn(a, f, me)) out.push(`uses the half-open ${FILES[f]}-file`);
  }
  if (pt !== PAWN && aim.length < 2) for (const s of reach) if (a.foe(s, me) && a.type(s) !== KING && !before.includes(s) && see(a, s, me) > 0) { out.push(`threatens the ${N[a.type(s)]} on ${sq(s)}`); break; }
  if (pt >= BISHOP && pt <= QUEEN) for (const s of reach) if (a.foe(s, me) && a.type(s) !== PAWN && a.type(s) !== KING && pins(a, m.to, s) && !(before.includes(s) && pins(b, m.from, s))) { out.push(`pins the ${N[a.type(s)]} on ${sq(s)}`); break; }
  const saved = b.all(me).find(s => b.type(s) !== KING && see(b, s, !me) > 0 && s !== m.from && a.own(s, me) && see(a, s, !me) === 0);
  if (saved !== undefined) out.push(`protects ${sq(saved)}`);
  else if (!cap && pt !== PAWN && safe && see(b, m.from, !me) > 0) out.push('steps out of the attack');
  let say = [...new Set(out)].slice(0, 3);
  if (!say.length) say = [pt === PAWN ? 'gains space' : pt === KING ? (b.count() <= 12 ? 'activates the king' : 'moves the king') : `repositions the ${N[pt]}`];
  const s = join(say);
  return s[0].toUpperCase() + s.slice(1) + '.';
}

const isolatedTarget = (a, to, me) => a.type(to) !== PAWN && a.attacks(to).some(s => a.type(s) === PAWN && a.foe(s, me) && isolated(a, s));

/** [key, sentence] of the basic principle the move follows (good) or breaks, or null. */
export function principle(b, m, good = true) {
  const me = b.white, pt = b.type(m.from), ply = b.ply, a = b.push(m), cap = b.isCapture(m), to = m.to, rest = home(b, me), end = isEnd(b);
  const opening = ply < 24 && rest.length >= 1 && !end;
  if (!good) {
    for (const s of a.all(me)) {
      if (a.type(s) === PAWN || a.type(s) === KING) continue;
      const v = see(a, s, !me);
      if (v >= 2 && !(cap && s === to && VAL[b.type(to)] >= v)) return ['hanging', `The ${N[a.type(s)]} on ${sq(s)} can be taken. Check every piece before you let go of a move.`];
    }
    if (opening && pt === QUEEN && rest.length >= 3 && !cap) return ['queen', 'The queen goes out while most pieces are still at home. She will be chased around.'];
    const k = a.king(me);
    if (pt === PAWN && [0, 1, 2, 6, 7].includes(file(k)) && Math.abs(file(k) - file(m.from)) <= 1 && (me ? rank(k) < 2 : rank(k) > 5) && !end && ply > 10) return ['shield', 'This pawn was guarding your king. The hole it leaves does not close again.'];
    if (opening && pt === KING && !b.isCastling(m) && b.canCastle(me)) return ['castle', 'The king has lost the right to castle and stays in the center.'];
    if (opening && (pt === KNIGHT || pt === BISHOP) && !rest.includes(m.from) && !cap && see(b, m.from, !me) === 0) return ['once', `The ${N[pt]} moves a second time while ${join(rest.slice(0, 2).map(s => N[b.type(s)] + ' ' + sq(s)))} still wait${rest.length === 1 ? 's' : ''} at home.`];
    if (pt === KNIGHT && (file(to) === 0 || file(to) === 7) && !cap) return ['rim', 'On the edge a knight reaches only half as many squares.'];
    if (opening && pt === PAWN && [0, 1, 6, 7].includes(file(to)) && rest.length >= 3) return ['develop', 'A pawn move on the edge does not bring a piece into play. Development comes first.'];
    return null;
  }
  if (b.isCastling(m)) return ['castle', 'King safe, rook in play: two jobs in one move.'];
  if (targets(a, to, me).length >= 2 && see(a, to, !me) === 0) return ['fork', 'One move, two targets. The opponent can only save one of them.'];
  if (pt >= BISHOP && pt <= QUEEN && a.attacks(to).some(s => a.foe(s, me) && a.type(s) !== PAWN && a.type(s) !== KING && pins(a, to, s))
    && !b.attacks(m.from).some(s => b.foe(s, me) && pins(b, m.from, s))) return ['pin', 'A pinned piece cannot move freely, so it is a good target for a second attacker.'];
  if (opening && rest.includes(m.from)) return ['develop', rest.length > 1 ? 'One more piece has joined the party.' : 'And that was the last one, all your knights and bishops are out.'];
  if (opening && pt === PAWN && CENTER.includes(to)) return ['center', 'Whoever holds the center has more room for the pieces.'];
  if (pt === PAWN && passed(a, to, me) && end) return ['passed', 'The closer it gets to promotion, the more pieces it ties down.'];
  const mid = s => Math.min(...CENTER.map(c => dist(s, c)));
  if (pt === KING && end && mid(to) < mid(m.from)) return ['king_active', 'In the endgame the king belongs in the center.'];
  if (pt === ROOK) {
    if (rank(to) === (me ? 6 : 1)) return ['seventh', 'From there the rook attacks pawns sideways and cuts off the king.'];
    if (end && a.pieces(PAWN, me).some(s => file(s) === file(to) && passed(a, s, me) && (rank(s) > rank(to)) === me)) return ['rook_behind', 'From behind, the rook gains room with every step of the pawn.'];
    if (!pawnsOn(a, file(to))) return ['open_file', 'Only an open file lets a rook use its full reach.'];
  }
  if (pt === KNIGHT && (me ? [3, 4, 5] : [2, 3, 4]).includes(rank(to)) && a.attackers(me, to).some(s => a.type(s) === PAWN)
    && !a.pieces(PAWN, !me).some(q => Math.abs(file(q) - file(to)) === 1 && (rank(q) > rank(to)) === me)) return ['outpost', 'No enemy pawn can ever drive this knight away.'];
  if (cap && VAL[b.type(to)] === VAL[pt] && VAL[pt] >= 3 && material(b, me) >= 2) return ['ahead', 'You are ahead, so every trade brings you closer to a win.'];
  if (pt === PAWN && !cap && a.attacks(to).some(s => a.type(s) === PAWN && a.foe(s, me))) return ['break', 'A pawn that touches an enemy pawn opens lines for your pieces.'];
  if (isolatedTarget(a, to, me)) return ['weak_pawn', 'An isolated pawn needs pieces to protect it. Keep up the pressure.'];
  return null;
}

/** What the opponent would do if it were their turn. */
export function threats(b) {
  if (b.check() || b.over()) return '';
  const me = b.white, n = b.withTurn(!me);
  for (const m of n.legal().slice().sort((x, y) => y.from - x.from || y.to - x.to)) if (n.push(m).mate()) return `Careful: ${side(!me)} threatens mate with ${names.san(n.san(m))}.`;
  let worst = [0, 0];
  for (const s of n.all(me)) if (n.type(s) !== KING) { const v = see(n, s, !me); if (v > worst[0] || v === worst[0] && s > worst[1]) worst = [v, s]; }
  return worst[0] >= 1 ? `${side(!me)} is attacking your ${N[b.type(worst[1])]} on ${sq(worst[1])}.` : '';
}

const LOSS = { 1: 'a pawn', 2: 'two pawns’ worth of material', 3: 'a piece', 4: 'a piece and a pawn', 5: 'a rook', 6: 'a rook and a pawn', 7: 'a lot of material', 8: 'the queen for a pawn', 9: 'the queen' };
/** What the best reply does to a weak move, from the engine's line after it. */
export function punish(before, m, pv) {
  if (!pv?.length) return '';
  const me = before.white, b = before.push(m), sans = [], start = material(before, me);
  let c = b, worstAt = 0, low = start, i = 0;
  for (const x of pv.slice(0, 9)) {
    if (!c.find(x)) break;
    const cap = c.isCapture(x);
    sans.push(c.san(x));
    c = c.push(x); i++;
    if (!(cap && c.attacked(c.white, x.to)) && material(c, me) < low) { low = material(c, me); worstAt = i; }
    if (c.mate()) return c.white === me ? `It runs into mate: ${names.sanLine(sans, b.ply)}` : '';
  }
  const fin = material(c, me), line = names.sanLine(sans.slice(0, Math.max(1, worstAt)), b.ply);
  const lost = start - Math.max(low, fin < start ? fin - 1 : fin);
  if (worstAt && lost >= 1) return `It loses ${mapGet(LOSS, lost, 'a lot of material')}: ${line}.`;
  return `The reply ${names.san(b.san(pv[0]))} is strong. It ${lower(explain(b, pv[0]))}`;
}

/** One or two sensible next steps: [[principle key, text]]. */
export function plan(b, me) {
  const out = [];
  if (isEnd(b)) {
    const mine = b.pieces(PAWN, me).filter(s => passed(b, s, me));
    if (mine.length) {
      const s = mine.reduce((x, y) => (me ? rank(y) > rank(x) : rank(y) < rank(x)) ? y : x);
      out.push(['passed', `Support the passed pawn on ${sq(s)}` + (b.pieces(ROOK, me).length ? ' with a rook behind it.' : ' and bring the king along.')]);
    }
    if (Math.min(...CENTER.map(s => dist(b.king(me), s))) > 1) out.push(['king_active', 'Bring your king towards the center.']);
  } else {
    const rest = home(b, me);
    if (rest.length && b.ply < 40) out.push(['develop', `Bring out ${join(rest.map(s => `the ${N[b.type(s)]} on ${sq(s)}`))}.`]);
    if (b.canCastle(me) && b.ply < 40) out.push(['castle', 'Get the king castled soon.']);
    const km = file(b.king(me)), ko = file(b.king(!me));
    if (!out.length && (km <= 2 && ko >= 5 || km >= 5 && ko <= 2)) out.push([null, `The kings stand on opposite wings. Push the pawns in front of the ${me ? 'black' : 'white'} king.`]);
    const weak = b.pieces(PAWN, !me).filter(s => isolated(b, s)), open = [...Array(8).keys()].filter(f => !pawnsOn(b, f)), rooks = b.pieces(ROOK, me).map(file);
    if (open.length && rooks.length && !rooks.some(f => open.includes(f))) out.push(['open_file', `Put a rook on the open ${FILES[open[0]]}-file.`]);
    if (weak.length) out.push(['weak_pawn', `The pawn on ${sq(weak[0])} is isolated. Block it, then attack it.`]);
  }
  if (out.length < 2 && !b.over()) {
    const kinds = home(b, me).length ? [KNIGHT, BISHOP] : [KNIGHT, BISHOP, ROOK], full = { 2: 8, 3: 13, 4: 14 };
    let best = null, low = 9;
    for (const s of b.all(me)) if (kinds.includes(b.type(s))) { const r = b.attacks(s).filter(t => !b.own(t, me)).length / full[b.type(s)]; if (r < low) { low = r; best = s; } }
    if (best !== null && low < .35) out.push(['worst', `Your ${N[b.type(best)]} on ${sq(best)} does little. Find it a better square.`]);
  }
  return out.slice(0, 2);
}

const PRAISE = {
  brilliant: 'Wow, what a move! You gave up material, and it works.', great: 'Well spotted! Nothing else would have held your position together.',
  best: 'Exactly what I would have played.', excellent: 'Very good, it hardly gets stronger than that.', good: 'Solid. There was something a bit better, though.',
  book: 'Straight from the book.', forced: 'Well, there was nothing else to play.', inaccuracy: 'Not quite, that is a little too generous to your opponent.',
  miss: 'Oh, you had a big chance here and let it slip.', mistake: 'That makes your life a lot harder.', blunder: 'Ouch, that one hurts.',
};
export const BAD = ['inaccuracy', 'miss', 'mistake', 'blunder'];

/** Full comment on a move: [[heading, text, principle key or null]]. pre, post: engine results before and after. */
export function lesson(b, m, kind = null, pre = null, post = null, detail = 'full', learner = null) {
  const after = b.push(m), bad = BAD.includes(kind);
  if (after.mate()) return [['', 'Checkmate. Well played!', null]];
  const out = kind ? [['', PRAISE[kind] || '', null]] : [], over = after.over();
  out.push(['Idea', explain(b, m), null]);
  const other = pre?.pv?.[0] && !same(pre.pv[0], m) ? pre.pv[0] : null;
  if (bad) {
    let mated = false;
    if (post?.pv?.length && !over) {
      const t = punish(b, m, post.pv);
      mated = t.startsWith('It runs into mate');
      if (t) out.push(['What goes wrong', t, null]);
    }
    const p = principle(b, m, false);
    if (p && !mated) out.push(['Principle', p[1], p[0]]);
    if (other) {
      const good = principle(b, other);
      out.push(['Better', `${names.san(b.san(other))}. ${explain(b, other)}` + (good && detail === 'full' ? ` ${good[1]}` : ''), good ? good[0] : null]);
    }
  } else {
    const p = principle(b, m);
    if (p) out.push(['Principle', p[1], p[0]]);
    if (kind === 'good' && other) out.push(['Even better', `${names.san(b.san(other))}. ${explain(b, other)}`, null]);
  }
  if (detail !== 'full') { const keep = bad ? ['', 'What goes wrong', 'Better'] : ['', 'Idea']; return out.filter(x => keep.includes(x[0])).slice(0, 3); }
  if (!over) {
    const me = learner ?? b.white, c = after.ply <= 16 ? courseFor(after, me ? 'w' : 'b') : null;
    const n = c ? Math.floor((after.ply - c.line.split(' ').length) / 2) : 9, plans = c ? c.plans.filter(p => !p.startsWith('Against')) : [];
    if (n < Math.min(2, plans.length)) out.push(['Plan', names.movesIn(plans[n]) + '.', null]);
    else if (!bad) { const pl = plan(after, me); if (pl.length) out.push(['Plan', pl.map(x => x[1]).join(' '), pl[0][0]]); }
  }
  return out;
}

// ---------------------------------------------------------------- the horse speaks

const VERBS = new RegExp('\\b(tucks|brings|recaptures|takes|promotes|forks|gives|puts|develops|controls|claims|attacks|hits|opens|advances|reaches|uses|threatens|pins|protects|steps|gains|activates|moves|repositions|gets|grabs|plants|stakes|fights|lets|clears|makes|finds|sends|points|wakes)\\b', 'g');
export const SORRY = "Sorry!", THANKS = "Thanks, coach!";
const RULES = ["fork", "pin", "center", "passed", "king_active", "open_file", "ahead", "break", "weak_pawn", "rook_behind"];      // their sentences are rules, the others describe the move
const GRUMBLE = [[], ["Hmm.", "Wait a moment.", "Not so fast."], ["Hey, careful!", "Slow down a little.", "That was too quick."], ["Oh, come on!", "Not again!", "You are testing my patience."], ["My nostrils are steaming!", "Look at the whole board, please!", "I am this close to kicking something!"], ["NEIGH! My mane is on fire!", "I need a bucket of water. Now!", "Whoa! Hands off the pieces for a second!"]];
const CALM = ["All right. Before the next move, look at every check and every capture. For both sides.", "Apology accepted. Take your time, the pieces are not running away.", "Fine. I was a foal once too. Ask yourself first what your opponent wants.", "Good. Breathe in, breathe out, and then find the piece that has no protection."];
const MODEST = ["You did the work. I only stand on my pedestal.", "Keep going like that and I will have nothing left to say.", "My pleasure. An apple would be fine."];

// The dry words of explain() and how a horse would put it.
const SAY = [
  [/\bdevelops the (\w+) and controls /, ['brings the $1 out, keeping an eye on ', 'brings the $1 into the game, aiming at ', 'gets the $1 going, with an eye on ']],
  [/\bdevelops the (\w+)/, ['brings the $1 into the game', 'gets the $1 off the back rank', 'brings the $1 out']],
  [/\bclaims the center/, ['grabs a share of the center', 'plants a pawn right in the center', 'stakes a claim in the center']],
  [/\btakes control of /, ['gets a grip on ', 'fights for ', 'takes aim at ']],
  [/\bopens a diagonal for the bishop/, ['lets the bishop breathe', 'clears the way for the bishop']],
  [/\bgains space/, ['grabs some space', 'makes a little more room']],
  [/\brepositions the (\w+)/, ['finds a better spot for the $1', 'sends the $1 somewhere more useful']],
  [/\bsteps out of the attack/, ['gets out of danger', 'steps out of the line of fire']],
  [/\btucks the king away and brings a rook into play/, ['tucks the king into safety and wakes up a rook', 'gets the king out of trouble and a rook into play']],
  [/\bputs the bishop on the long diagonal/, ['points the bishop down the long diagonal', 'puts the bishop on the long diagonal']],
  [/\bactivates the king/, ['gets the king into the fight', 'lets the king join in']],
];
const SHORT = { 'That is': 'That’s', 'It is': 'It’s', 'it is': 'it’s', 'There is': 'There’s', 'What is': 'What’s', 'I will': 'I’ll', 'you will': 'you’ll', 'You will': 'You’ll', 'I would have': 'I’d have', 'I would': 'I’d', 'I have': 'I’ve', 'You have': 'You’ve', 'I am': 'I’m', 'You are': 'You’re', 'you are': 'you’re', 'They are': 'They’re', 'do not': 'don’t', 'Do not': 'Don’t', 'does not': 'doesn’t', 'did not': 'didn’t', 'cannot': 'can’t', 'is not': 'isn’t', 'are not': 'aren’t', 'has not': 'hasn’t', 'will not': 'won’t', 'let us': 'let’s' }, LONG = new RegExp(`\\b(${Object.keys(SHORT).sort((a, b) => b.length - a.length).join('|')})(?= \\w)`, 'g');
/** The way people talk: do not becomes don't. */
export const loosen = t => t.replace(LONG, x => SHORT[x]);
/** explain() in livelier words. The same position always gets the same ones. */
const chat = (b, m) => SAY.reduce((t, [dry, words], i) => t.replace(dry, words[(seed(b, m) + i) % words.length]), lower(explain(b, m)));
const own = t => t.replace(/\b(tuck|develop|put|move|activate|reposition|advance|bring|get|let|point|send)(s?) the\b/g, '$1$2 your').replace(/\bfor the (?=bishop|knight|rook|queen|king)/g, 'for your ');
/** 'Develops the knight.' becomes 'develop your knight.' */
const you = t => own(lower(t).replace(VERBS, v => v === 'reaches' ? 'reach' : v.slice(0, -1)));
/** What the learner's move does, said to them. */
export const does = (b, m) => you(chat(b, m));
/** What somebody's move does, as a sentence of its own. */
export function that(b, m) { const t = chat(b, m); return t === 'checkmate.' ? 'That is checkmate.' : 'That ' + t; }
export const thatYours = (b, m) => own(that(b, m));
const seed = (b, m) => b.ply * 7 + m.from + 3 * m.to;
/** The same position always gets the same words, the next one others. */
export const pick = (words, b, m) => words[seed(b, m) % words.length];
export const grumble = (level, b, m) => pick(GRUMBLE[Math.max(1, Math.min(5, level))], b, m);
export const sorry = (b, m) => [SORRY, pick(CALM, b, m), null];
export const lines = (...texts) => texts.filter(Boolean).map(t => ['', t, null]);
const dot = t => /[.!?]$/.test(t) ? t : t + '.';

/** What the horse says about the learner's move and what can be asked back: [rows, [[question, answer, principle key]]].
    kind null: the move is shown for the first time. level: how angry the horse is. reply: the usual answer. others: what else is played. mine: the learner played it. */
export function comment(b, m, kind = null, pre = null, post = null, detail = 'full', { learner = null, level = 0, reply = null, others = [], mine = true } = {}) {
  const after = b.push(m), say = [], asks = [], bad = BAD.includes(kind);
  if (after.mate()) return [lines('Checkmate! The king has nowhere left to go. Well played!'), [[THANKS, pick(MODEST, b, m), null]]];
  const found = Object.fromEntries(lesson(b, m, kind, pre, post, 'full', learner).map(([h, t, k]) => [h, [t, k]])), wrong = found['What goes wrong']?.[0], p = found.Principle, full = detail === 'full';
  if (!mine) say.push([PRAISE[kind], that(b, m), wrong && 'But ' + lower(wrong)].filter(Boolean).join(' '));
  else if (!kind) say.push(pick(['Here you {}', 'I like this one. You {}', 'See what happens? You {}', 'This is a good one: you {}'], b, m).replace('{}', does(b, m)));
  else if (bad) say.push(`${grumble(level, b, m)} I get the idea, you ${does(b, m)} ${wrong ? 'But ' + lower(wrong) : PRAISE[kind]}`);
  else say.push(`${PRAISE[kind] || ''} You ${does(b, m)}`.trim());
  say[0] = dot(say[0]);
  if (p && full) say.push(RULES.includes(p[1]) && seed(b, m) % 4 ? pick(['', 'You know what they say: ', 'My old trainer always said: ', 'Remember: '], b, m) + lower(p[0]) : p[0]);
  const best = pre?.pv?.[0] && !same(pre.pv[0], m) ? pre.pv[0] : null;
  if (best && (bad || kind === 'good')) {
    const good = bad && full ? principle(b, best) : null;
    say.push(`${bad ? 'I would have played' : 'Even stronger was'} ${names.san(b.san(best))}. ${thatYours(b, best)}${good ? ' ' + good[1] : ''}`);
  }
  if (detail !== 'off') {
    if (p) asks.push([bad ? 'Which rule is that?' : 'Why is that good?', `${titles[p[1]]}. ${names.movesIn(rules[p[1]] || '')}`.trim(), p[1]]);
    if (found.Plan) asks.push(['What do I do next?', found.Plan[1] ? found.Plan[0] : 'In this opening, this is what we go for: ' + found.Plan[0], found.Plan[1]]);
    else if (bad && !after.over()) { const pl = plan(after, b.white); if (pl.length) asks.push(['How do I repair this?', 'Do not panic. ' + pl.map(x => x[1]).join(' '), pl[0][0]]); }
    const r = after.find(reply || post?.pv?.[0] || {});
    if (r) asks.push([`What will ${side(after.white)} do?`, `Probably ${names.san(after.san(r))}. ${that(after, r)}`, null]);
    if (others.length) asks.push(['What else can I play?', `${join(others.map(o => names.san(b.san(o))))} ${others.length === 1 ? 'is' : 'are'} played here too. ${names.san(b.san(others[0]))}, for example: you ${does(b, others[0])} But let us get one move right first.`, null]);
    if (bad && level >= 2 && mine) asks.unshift(sorry(b, m));
    else if (kind === 'brilliant' || kind === 'great') asks.push([THANKS, pick(MODEST, b, m), null]);
  }
  return [lines(...say), asks];
}

/** A word on the learner's own move after another one was wanted. */
export const yours = (b, m, kind, post) => lines(dot(`And your ${names.san(b.san(m))}? ${PRAISE[kind]}` + (BAD.includes(kind) && post.pv.length && !b.push(m).over() ? ' ' + punish(b, m, post.pv) : '')));
/** The opponent's move, told to the learner. b: before the move */
export const answered = (b, m, who) => `${who} ${pick(['answers', 'replies', 'goes'], b, m)} ${names.san(b.san(m))}. ${that(b, m)} ${threats(b.push(m))}`.trim();
/** What a chapter of a course is about, told on its first position. */
export function chapter(c, side) {
  const who = side === 'w' ? 'Black' : 'White', n = c.uci.length, b = play(c.uci.slice(0, n - !c.rest));
  if (c.rest) {
    const first = [...new Set(c.lines.filter(l => l.san.length > n).map(l => names.sanLine(l.san.slice(n, n + 1), n)))];
    return lines(`${who} has rarer moves here too: ${join(first.slice(0, 6))}${first.length > 6 ? ' and more' : ''}.`, 'They come up now and then, so let us be ready for them.');
  }
  const m = fromUci(c.uci.at(-1)), a = b.push(m), u = c.lines[0].uci[n];
  return lines(`${who} goes ${names.sanLine(c.san.slice(-1), n - 1)} here. ${that(b, m)}`, u && `You answer ${names.sanLine(c.lines[0].san.slice(n, n + 1), n)}. You ${does(a, fromUci(u))}`);
}
/** A question about the plan for the position on the board. */
export function nextStep(b, me) { const pl = b.over() ? [] : plan(b, me); return pl.length ? [['What do I do next?', pl.map(x => x[1]).join(' '), pl[0][0]]] : []; }

/** A nudge in words, without giving the move away. */
export function hint(b, m) {
  const pt = b.type(m.from), a = b.push(m);
  if (a.mate()) return 'There is a mate on the board.';
  if (b.isCastling(m)) return 'Think about your king.';
  const p = principle(b, m);
  if (p && (p[0] === 'fork' || p[0] === 'pin')) return `Look for a ${p[0]} with your ${N[pt]}.`;
  if (b.isCapture(m)) return `A capture with the ${N[pt]} is worth a look.`;
  if (a.check()) return 'Look at the checks first.';
  const t = threats(b);
  if (t) return t + ' What can you do about it?';
  if (p) return `${titles[p[0]]}. Which move does that?`;
  return `Your ${N[pt]} on ${sq(m.from)} can do more.`;
}

/** Closing words after a game. */
export function summary(marks, losses, sans) {
  const kinds = Object.values(marks), n = k => kinds.filter(x => k.includes(x)).length;
  if (!kinds.length) return '';
  const worst = Object.keys(losses).reduce((a, k) => a === null || losses[k] > losses[a] ? k : a, null);
  const out = [`${n(['best', 'great', 'brilliant', 'excellent', 'book'])} of your ${kinds.length} moves were first-rate.`];
  if (n(['blunder', 'mistake'])) { if (worst !== null && losses[worst] >= .1) out.push(`The turning point was ${names.san(sans[worst])}. Go through that position again.`); }
  else if (kinds.length > 8) out.push('No serious mistakes. That is how games are won.');
  return out.join(' ');
}
