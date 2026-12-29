// Pages without a running board: dashboard, openings, course, principles, middlegame, endgame, play, games, options, welcome.
import { LOGO } from './logo.js';
import { play, playSan, uci, Pos } from './rules.js';
import { h, icon, button, link, out, row, bar, select, check, toast, confirmBox } from './ui.js';
import { day, shift } from './store.js';
import { Board, conf, mini } from './board.js';
import * as names from './names.js';
import * as pgn from './pgn.js';
import * as sound from './sound.js';

export const SIDE = { w: 'White', b: 'Black' };
export const LOOKS = {
  accents: { ink: ['Ink blue', '#26507f', '#dde6ef', '#8db4dc', '#26333f'], forest: ['Forest', '#2f6b4a', '#dbe9e1', '#86c29f', '#21352b'], wine: ['Wine', '#8a2f45', '#f1dfe3', '#dd8fa2', '#3b252b'], ochre: ['Ochre', '#8a5a14', '#efe5d3', '#d9b06c', '#392f1f'], plum: ['Plum', '#5e4387', '#e6dfee', '#b9a0dd', '#302939'], graphite: ['Graphite', '#3c4543', '#dfe3e1', '#c3cbc8', '#2f3537'], aqua: ['Aqua', '#0a5cb0', '#cfe3f8', '#86c5ff', '#2a4a6b'], violet: ['Violet', '#54487a', '#e2ddf0', '#b5a3f5', '#3b3459'], lime: ['Lime', '#4a7523', '#e0edd2', '#8cc255', '#41502f'], sepia: ['Sepia', '#7a3b1d', '#ecd9c2', '#dda37c', '#3d2c20'], rose: ['Rose', '#ad3566', '#f8dbe6', '#f29bbd', '#432838'], teal: ['Teal', '#0d6b70', '#d0e9e8', '#5fd0cf', '#1a4450'], coral: ['Coral', '#b0432a', '#f7ddd5', '#ff9f7d', '#573345'], phosphor: ['Phosphor', '#1f6b2d', '#d9ecd9', '#5df075', '#153a1d'] },
  boards: { slate: ['Slate', '#e6e4da', '#8a9ea9', '#c9b458'], walnut: ['Walnut', '#ecd9b9', '#ae8463', '#cdc04e'], green: ['Green', '#ebecd3', '#7a9a5b', '#e8d94a'], blue: ['Blue', '#dfe6ec', '#7592b3', '#9fc05a'], olive: ['Olive', '#e3dfc4', '#96905f', '#7fa6b8'], rose: ['Rose', '#f1e2df', '#b98a8b', '#d0b04a'], mono: ['Paper', '#f4f4f2', '#b9bcba', '#e0cb62'], night: ['Night', '#8b98a1', '#4a5963', '#b59f45'], frost: ['Frost', '#eaf2fa', '#8db0d3', '#ffd45e'], dusk: ['Dusk', '#b7b1d2', '#6a628c', '#86d49b'], club: ['Club', '#ebecd0', '#739552', '#f2ea55'], parchment: ['Parchment', '#f0e0bf', '#b98d5f', '#d8b13c'], petal: ['Petal', '#fdeff3', '#d993ab', '#b9d17a'], sea: ['Sea', '#d3e4ea', '#4e87a0', '#f0c75a'], moss: ['Moss', '#e2e6cf', '#5f8160', '#e0c14f'], dune: ['Dune', '#f6dfcd', '#b9737c', '#f2c45c'], crt: ['Phosphor', '#9cc7a2', '#3f7a4c', '#e3e86b'] },
  themes: { system: ['System'], light: ['Light', '#eff1f0', '#fafbfa'], dark: ['Dark', '#16191a', '#1e2223'], black: ['Black', '#000', '#0d0f10'], glass: ['Liquid glass', 'linear-gradient(135deg, #9fcdfb, #f3c3d9 55%, #aee9da)', '#ffffffa6'], glassdark: ['Dark glass', 'linear-gradient(135deg, #1f5fae, #83305f 55%, #14655f)', '#ffffff30'], linux: ['Linux desktop', 'linear-gradient(135deg, #1d3347, #3a2c63)', '#1b1925'], club: ['Chess site', '#302e2b', '#262522'],
    parchment: ['Parchment', '#efe6d3', '#f8f2e4'], blossom: ['Blossom', '#fbeef2', '#fffafb'], ocean: ['Ocean', 'linear-gradient(135deg, #0e2136, #14506a)', '#13263c'], forest: ['Forest', '#141d17', '#1c2820'], walnut: ['Walnut', '#2a1d15', '#35261c'], sunset: ['Sunset', 'linear-gradient(135deg, #43306e, #2b1a3d 45%, #74383f)', '#ffffff24'], terminal: ['Terminal', '#050a06', '#0a130c'] },
  /** accent and board that belong to a theme */
  match: { glass: ['aqua', 'frost'], glassdark: ['aqua', 'frost'], linux: ['violet', 'dusk'], club: ['lime', 'club'],
    parchment: ['sepia', 'parchment'], blossom: ['rose', 'petal'], ocean: ['teal', 'sea'], forest: ['forest', 'moss'], walnut: ['ochre', 'walnut'], sunset: ['coral', 'dune'], terminal: ['phosphor', 'crt'] },
  /** all others are dark */
  lights: ['light', 'glass', 'parchment', 'blossom'],
};
const page = (title, ...kids) => h('section', { class: 'page' }, title && h('h1', null, title), kids);
const p = (t, cls = 'muted') => h('p', { class: cls }, t);
const h2 = t => h('h2', null, t);
const num = n => n.toLocaleString('en');
const cells = (tag, cls, xs, props) => h(tag, { class: cls, ...props }, xs.map(x => h('span', null, x)));
const item = (cols, xs, fn, dim = false) => cells('button', 'it ' + cols + (dim ? ' dim' : ''), xs, { type: 'button', onclick: fn });
/** Name with a check mark: green when all is learned, grey when a part is. */
const ticked = (text, n, all = 1) => [h('i', { class: 'tick' + (n >= all && n ? ' all' : n ? ' part' : ''), ...(n ? { role: 'img', 'aria-label': n >= all ? 'Learned' : 'Started' } : {}) }), text];
/** Tabs; the chosen one is remembered per page while the app is open. */
const chosen = {};
function tabs(id, list) {
  const box = h('div'), btns = list.map(([t], i) => h('button', { type: 'button', role: 'tab', onclick: () => open(i) }, t));
  const open = i => { chosen[id] = i; btns.forEach((b, k) => b.setAttribute('aria-selected', k === i)); box.replaceChildren(...[list[i][1]()].flat()); };
  open(chosen[id] || 0);
  return [h('div', { class: 'tabs', role: 'tablist' }, btns), box];
}
export const openTab = (id, i) => { chosen[id] = i; };
const fold = (head, fill, open = false) => {
  const d = h('details', { ontoggle: () => { if (d.open && !d.done) { d.done = true; d.append(...fill()); } } }, cells('summary', '', head));
  if (open) { d.open = true; d.done = true; d.append(...fill()); }
  return d;
};
/** A list that is only drawn as far as needed. */
const long = (rows, make, step = 150) => {
  const box = h('div', { class: 'list' }); let n = 0;
  const more = button('Show more', () => add()), add = () => { box.append(...rows.slice(n, n += step).map(make)); more.hidden = n >= rows.length; };
  add(); return [box, more];
};

const card = (title, ...rows) => h('section', { class: 'card' }, title && h2(title), rows);

/** Card for an exercise: title, a few words, level or note, a tick when done, and a position if there is one. */
function exercise(o) {
  const lvl = o.level && h('span', { class: 'lvl' + (o.near === false ? ' far' : '') }, o.level), tick = o.done && h('i', { class: 'tick all', role: 'img', 'aria-label': 'Done' });
  if (!o.pos) return h('button', { type: 'button', class: o.icon ? 'tile big' : 'tile', onclick: o.fn }, o.icon && icon(o.icon), h('b', null, o.title), tick || o.note && h('small', null, o.note), o.text && h('span', null, o.text));
  const pic = h('i', { class: 'board mini', 'aria-hidden': true }); pic.draw = () => mini(o.pos(), o.flip); drawer.observe(pic);
  return h('button', { type: 'button', class: 'open ex' + (o.done ? ' done' : ''), title: o.text, onclick: o.fn }, pic, h('span', { class: 'what' }, h('b', null, o.title), h('span', { class: 'line' }, o.text), h('span', { class: 'foot' }, lvl, h('span', null, o.note))));
}
const shelf = (title, kids, cls = '') => h('section', null, title && h('h2', null, title), h('div', { class: 'shelf ' + cls }, kids));
/** Everything at a glance: what comes next, the day's goal, and a way into every kind of training. */
export function dashboard(app) {
  const s = app.store, due = s.due().length, mine = s.courses(), list = mine.length ? mine.slice(0, 4) : app.suggestions();
  const top = list.find(c => app.nextLine(c)) || list[0], line = app.nextLine(top), [dn] = app.progressOf(top);
  const demo = new Board(); demo.loud = false; demo.setFlip(top.side === 'b');
  const path = line ? play(line.uci).path() : [new Pos()]; let i = 0; demo.show(path[i]);
  if (conf.speed && !conf.light && s.get('motion') && !matchMedia('(prefers-reduced-motion: reduce)').matches && line) app.every(1500, () => { i = i + 1 < path.length ? i + 1 : 0; demo.show(path[i]); });
  const hero = h('div', { class: 'hero' }, h('div', { class: 'demo' }, demo.el), h('div', null, h('p', null, dn ? 'Go on here' : 'Start here'), h('h2', { class: 'big' }, top.title),
    h('p', null, line ? app.course(top).chapters.find(x => x.lines.includes(line)).title : 'Every line learned.'), h('p', { class: 'mono' }, line ? names.sanLine(line.san.slice(0, 10)) : ''),
    row(button(dn ? 'Continue' : 'Start lesson', () => app.nextLesson(top), 'primary'), button('See the course', () => app.openCourse(top)))));
  const xp = s.xpOn(day()), goal = s.get('goal'), st = s.streak(), week = [...Array(7).keys()].map(k => shift(k - 6)), max = Math.max(goal, ...week.map(d => s.xpOn(day(d)))), pr = app.principles[Math.floor(Date.now() / 864e5) % app.principles.length];
  const mark = h('i', { class: 'logo' }); mark.innerHTML = LOGO;
  const aim = card('Daily goal', p(`${xp} of ${goal} points${xp >= goal ? ', done' : ''}`), bar(Math.min(1, xp / goal)),
    h('div', { class: 'week', role: 'img', 'aria-label': 'Points in the last seven days: ' + week.map(d => s.xpOn(day(d))).join(', ') }, week.map(d => { const v = s.xpOn(day(d)); return h('div', null, h('b', null, v || ''), h('i', { class: v >= goal ? 'full' : '', style: `height:${Math.round(64 * v / max) + 2}px` }), h('span', null, d.toLocaleDateString('en', { weekday: 'short' }))); })));
  const tiles = shelf('Practise', [
    exercise({ icon: 'review', title: 'Review', text: due ? `${due} position${due === 1 ? '' : 's'} to repeat` : 'Nothing is due', fn: () => due ? app.review() : app.go('openings') }),
    exercise({ icon: 'puzzles', title: 'Puzzles', text: `Your level: ${names.show(s.get('puzzle_rating'))}`, fn: () => app.puzzle('', 'Mixed puzzles') }),
    exercise({ icon: 'middlegame', title: 'Guess the move', text: 'Think like a master', fn: () => app.guess() }),
    exercise({ icon: 'play', title: 'Play', text: `Stockfish: ${strength(s.get('level'))}`, fn: () => app.go('play') })], 'four');
  const courses = card(!mine.length ? 'Also for you' : mine.length > 1 ? 'Your other courses' : 'More courses', !mine.length && p(`These suit your level: ${names.show(app.elo)}.`),
    list.filter(c => c !== top).map(c => { const [d, n] = app.progressOf(c), b = bar(n ? d / n : 0); return h('div', { class: 'mine' }, h('div', null, link(c.title, () => app.openCourse(c)), h('span', { class: 'muted' }, `${SIDE[c.side]}, ${d} of ${n} lines`), b), button(d ? 'Continue' : 'Start', () => app.nextLesson(c), '', { 'aria-label': `${d ? 'Continue' : 'Start'} ${c.title}` })); }),
    link('All openings', () => app.go('openings')));
  const numbers = card('So far', h('dl', { class: 'nums' }, [[s.cardCount(), 'positions learned'], [s.puzzleStats()[0], 'puzzles solved'], [s.xpTotal(), 'points in total'], [names.show(app.elo), 'your level']].map(([n, t]) => h('div', null, h('dd', null, typeof n === 'number' ? num(n) : n), h('dt', null, t)))),
    h2('Principle of the day'), link(pr[3], () => app.showPrinciple(pr[0])));
  return h('section', { class: 'page dash' }, h('header', { class: 'brand' }, mark, h('div', null, h('h1', null, 'Ouverture'), p(new Date().toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }) + (st ? `, ${st} day${st === 1 ? '' : 's'} in a row` : '')))),
    h('div', { class: 'cards' }, hero, aim, tiles, courses, numbers));
}

// ---------------------------------------------------------------- openings

export function openings(app) {
  return h('section', { class: 'page' }, h('div', { class: 'head' }, h('h1', null, 'Openings'), button('Free board', () => app.explore([], 'Explorer', false, 'openings'))),
    tabs('openings', [['Courses', () => courses(app)], ['All variations', () => directory(app)], ['Your own books', () => own(app)]]));
}
const MOVE = /^(o-o(-o)?|[kqrbn]?[a-h]?[1-8]?x?[a-h][1-8](=[qrbn])?)[+#]?$/;
const FIRST = { e4: [0, 1], d4: [2, 3], other: [4] };       // first move -> groups of courses
const firstOf = a => { const m = a.lines[0].split(' ')[0]; return FIRST[m] ? m : 'other'; };
/** The boards of the cards are drawn when they come near the screen. */
const drawer = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { drawer.unobserve(e.target); e.target.append(...e.target.draw()); } }, { rootMargin: '600px' });
function courseCard(app, c) {
  const [d, n] = app.progressOf(c), info = app.byId[c.id], line = info ? [c.line, info.via?.length && app.content.courses.some(x => x !== info && x.line === info.line) ? info.via[0] : ''].filter(Boolean).join(' ') : '';
  const pic = h('i', { class: 'board mini', 'aria-hidden': true });
  pic.draw = () => mini(info ? playSan(line) : play(c.root || []), c.side === 'b'); drawer.observe(pic);
  return h('button', { type: 'button', class: 'open' + (d && d >= n ? ' done' : ''), onclick: () => app.openCourse(c) }, pic, h('span', { class: 'what' }, h('b', null, c.title), h('span', { class: 'line' }, line && names.sanLine(line.split(' '))),
    h('span', { class: 'foot' }, info && h('span', { class: 'lvl' + (!names.fits(c.level, app.elo) ? ' far' : '') }, names.show(c.level)), h('i', { class: 'disc ' + c.side, role: 'img', 'aria-label': SIDE[c.side], title: SIDE[c.side] }), h('span', null, d ? `${d} / ${n}` : `${n} line${n === 1 ? '' : 's'}`)), d > 0 && bar(d / n)));
}
function courses(app) {
  const s = app.store, box = h('div', { class: 'shelves' }), elo = app.elo, f = app.wanted ??= { q: '', side: '', first: '', foe: null }, low = t => t.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f'’]/g, '');
  const fill = () => {
    const typed = low(f.q).replace(/\b\d+\.+\s*/g, '').split(/\s+/).filter(Boolean), asMoves = typed.length && typed.every(w => MOVE.test(w)) ? typed.map(w => w.replace(/[+#]$/, '')) : null, words = asMoves || typed.flatMap(w => w.split('-')).filter(Boolean), by = s.get('group_by'), mineOnly = s.get('only_mine'),
      hit = c => { if (!asMoves) return words.every(w => low(c.title).replace(/-/g, ' ').includes(w)); const own = (c.line || '').toLowerCase().replace(/[+#]/g, '').split(' '), n = Math.min(own.length, words.length); return own.slice(0, n).every((m, i) => m === words[i]) && (words.length <= own.length || n > 1); },
      ok = c => (!f.sharp || app.content.gambits.includes(c.id)) && (!f.old || app.content.historical.includes(c.id)) && (!f.side || c.side === f.side) && (!f.first || FIRST[f.first].includes(app.content.groups.indexOf(c.group))) && (!f.foe || c.side === f.foe.side && f.foe.courses.includes(c.id)) && (words.length ? hit(c) : !mineOnly || names.fits(c.level, elo) && names.tier(c.level) >= names.tier(elo) - 1), list = app.content.courses.filter(ok);
    const mine = s.courses(), own = f.first || f.foe || f.sharp || f.old ? [] : mine.filter(c => !app.byId[c.id] && (!f.side || c.side === f.side) && (!words.length || hit(c))), groups = own.length ? [['Your own courses', own]] : [];
    if (!words.length && !f.side && !f.first && !f.foe && !f.sharp && !f.old && !mineOnly) groups.push(['Keep going', mine.map(c => app.byId[c.id]).filter(c => c && (([d, n]) => d < n)(app.progressOf(c))).slice(0, 3)]);
    if (by) names.TIERS.forEach((_, i) => groups.push([names.tierName(i), list.filter(c => names.tier(c.level) === i).sort((a, b) => a.level - b.level)]));
    else for (const g of app.content.groups) groups.push([g, list.filter(c => c.group === g)]);
    drawer.disconnect();
    const on = [f.first, f.foe, f.sharp, f.old, mineOnly].filter(Boolean).length; filter.textContent = on ? `Filter (${on})` : 'Filter'; wipe.hidden = !on;
    const more = f.foe ? [p(link(`See all variations: ${f.foe.name}`, () => app.showDirectory(playSan(f.foe.lines[0]).line().map(uci).join(' '), f.foe.name)))] : [];
    if (!groups.some(g => g[1].length)) return box.replaceChildren(p(f.foe && !f.foe.courses.length ? 'There is no course against this opening yet. You can study its variations:' : words.length ? 'No course with this name. Try the tab All variations.' : 'No course fits this choice.'), ...more);
    box.replaceChildren(...more, ...groups.filter(g => g[1].length).map(([g, cs]) => h('section', null, h('h2', null, g, ' ', h('small', null, cs.length)), h('div', { class: 'shelf' }, cs.map(c => courseCard(app, c))))));
  };
  const chip = (id, text, on, fn, title) => h('button', { type: 'button', class: 'chip', id, title, 'aria-pressed': String(!!on), onclick: e => fn(e.currentTarget) }, text);
  const flip = (b, v) => b.setAttribute('aria-pressed', v);
  const foes = h('select', { id: 'against', 'aria-label': 'Against an opening', onchange: () => { f.foe = app.content.against.find(a => a.side + a.id === foes.value) || null; if (f.foe && f.first && f.first !== firstOf(f.foe)) f.first = ''; sync(); } });
  const sides = [['', 'Both colors', 'Every course'], ['w', 'White', 'Only openings you play with White'], ['b', 'Black', 'Only openings you play with Black']].map(([v, t, tip]) => [v, chip('side' + v, t, false, () => { f.side = v; if (f.foe && v && f.foe.side !== v) f.foe = null; sync(); }, tip)]);
  const firsts = [['e4', '1.e4', 'Openings after 1.e4'], ['d4', '1.d4', 'Openings after 1.d4'], ['other', 'Other', 'All other first moves']].map(([v, t, tip]) => [v, chip('first' + v, t, false, () => { f.first = f.first === v ? '' : v; if (f.foe && f.first && f.first !== firstOf(f.foe)) f.foe = null; sync(); }, tip)]);
  const show = () => {
    for (const [v, b] of sides) flip(b, f.side === v);
    for (const [v, b] of firsts) flip(b, f.first === v);
    foes.replaceChildren(h('option', { value: '' }, 'Against any opening'), ...[['w', 'You play White'], ['b', 'You play Black']].filter(([s]) => !f.side || f.side === s).map(([s, t]) => h('optgroup', { label: t }, app.content.against.filter(a => a.side === s).map(a => h('option', { value: s + a.id }, 'Against ' + a.name)))));
    foes.value = f.foe ? f.foe.side + f.foe.id : '';
  };
  const sync = () => { show(); fill(); };
  const kinds = [chip('sharp', 'Gambits', f.sharp, b => { flip(b, f.sharp = !f.sharp); fill(); }, 'Only openings that offer material'), chip('old', 'Historical', f.old, b => { flip(b, f.old = !f.old); fill(); }, 'Openings of earlier times that are rarely played today'),
    chip('fit', 'My level', s.get('only_mine'), b => { const v = !s.get('only_mine'); s.set('only_mine', v); flip(b, v); fill(); }, `Only what suits your level: ${names.show(elo)}`)];
  const wipe = link('Reset', () => { Object.assign(f, { first: '', foe: null, sharp: false, old: false }); s.set('only_mine', false); for (const b of kinds) flip(b, false); sync(); });
  const filter = chip('filter', 'Filter', f.more, b => { f.more = !f.more; flip(b, f.more); sheet.hidden = !f.more; }, 'First move, opponent, kind and level');
  const sheet = h('div', { class: 'card filters', hidden: !f.more }, h('div', { class: 'chips' }, firsts.map(x => x[1]), h('i', { class: 'gap' }), kinds), h('div', { class: 'find' }, foes, select('by', [['By first move', 0], ['By level', 1]], s.get('group_by'), v => { s.set('group_by', v); fill(); }, 'Group courses'), wipe));
  show();
  fill();
  return [h('div', { class: 'find' }, h('input', { type: 'search', id: 'findcourse', value: f.q, placeholder: 'Find an opening: name or moves, like gambit or e4 c5', 'aria-label': 'Search courses', oninput: e => { f.q = e.target.value; fill(); } }), h('div', { class: 'chips' }, sides.map(x => x[1]), filter)), sheet, box];
}
const leaf = (app, n, text) => item('c4', [text, names.show(n.level), n.eco, names.sanLine(app.book.sans(n.line.split(' ')))], () => { const l = n.line.split(' '); app.explore(l, names.pretty(n.name), l.length % 2 === 0, 'openings'); }, !names.fits(n.level, app.elo));
function directory(app) {
  const f = app.filter ??= { q: '', tier: null, prefix: '', title: '' }, box = h('div'), plural = n => `${num(n)} variation${n === 1 ? '' : 's'}`;
  const branch = (title, rows, depth) => fold([title, names.show(rows.reduce((a, r) => r.line.length < a.line.length ? r : a).level), plural(rows.length)], () => {
    const subs = new Map();
    for (const r of rows) { const k = depth ? r.line : names.split(r.name)[1]; subs.has(k) ? subs.get(k).push(r) : subs.set(k, [r]); }
    return [...subs].sort((a, b) => (a[0] !== '') - (b[0] !== '') || b[1].length - a[1].length || (a[0] < b[0] ? -1 : 1)).flatMap(([k, rs]) => !depth && k && rs.length > 1 ? [branch(k, rs, 1)]
      : rs.map(r => { const [fam, v, sub] = names.split(r.name); return leaf(app, r, depth ? sub || 'Main position' : [v, sub].filter(Boolean).join(', ') || fam); }));
  });
  const fill = () => {
    if (!f.q && !f.prefix) {
      const fams = new Map(), all = app.book.search('', 1e6, '', f.tier);
      for (const r of all) { const k = names.split(r.name)[0]; fams.has(k) ? fams.get(k).push(r) : fams.set(k, [r]); }
      return box.replaceChildren(p(`${num(all.length)} named variations in ${num(fams.size)} openings`), ...long([...fams].sort((a, b) => b[1].length - a[1].length || (a[0] < b[0] ? -1 : 1)), ([k, rs]) => branch(k, rs, 0), 60));
    }
    const hits = app.book.search(f.q, 5000, f.prefix, f.tier);
    box.replaceChildren(...(f.prefix ? [h('p', null, `Only variations of ${f.title}. `, link('Show all', () => { f.prefix = ''; fill(); }))] : []), p(plural(hits.length)), ...long(hits, r => leaf(app, r, names.pretty(r.name))));
  };
  fill(); let t;
  return [row(h('input', { type: 'search', id: 'find', value: f.q, placeholder: 'Name or ECO code, like Najdorf or B90', 'aria-label': 'Search variations', oninput: e => { f.q = e.target.value; clearTimeout(t); t = setTimeout(fill, 160); } }),
    select('tier', [['All levels', null], ...names.TIERS.map((_, i) => [names.tierName(i), i])], f.tier, v => { f.tier = v; fill(); }, 'Level')), box];
}
/** Text field and file button for PGN. */
function pgnInput(id, act, fn) {
  const area = h('textarea', { id, rows: 4, placeholder: 'Paste PGN here', 'aria-label': 'PGN text' });
  const run = async (text, name) => { if (!text.trim()) return toast('Paste some PGN first.'); if (await fn(text, name)) area.value = ''; };
  const file = h('input', { type: 'file', accept: '.pgn,text/plain', class: 'sr', id: id + 'file', onchange: async e => { const f = e.target.files[0]; if (!f) return; const b = await f.arrayBuffer(); let t; try { t = new TextDecoder('utf-8', { fatal: true }).decode(b); } catch { t = new TextDecoder('latin1').decode(b); } e.target.value = ''; run(t, f.name.replace(/\.\w+$/, '')); } });
  return h('div', { class: 'pgn' }, area, row(button(act, () => run(area.value, ''), 'primary'), h('label', { class: 'btn' }, 'Choose a file', file)));
}
function own(app) {
  const s = app.store, box = h('div'), fill = () => box.replaceChildren(h('div', { class: 'list' }, s.own().map(([id, o]) => h('div', { class: 'pair' }, item('c3', [o.title, `${num(o.edges.length)} moves`, day(new Date(o.t))], () => app.explore(o.root, o.title, false, 'openings')),
    button('Remove', async () => { if (await confirmBox('Remove book', `Remove “${o.title}” and its moves from your book?`, 'Remove')) { s.dropOwn(id); app.fresh(); fill(); } }, '', { 'aria-label': 'Remove ' + o.title })))));
  fill();
  const add = (text, name) => {
    const games = pgn.parse(text), b = pgn.toBook(games);
    if (!b.edges.length) { toast('No games here that begin at the starting position.'); return false; }
    s.addOwn(name || games[0].tags.Event || 'My book', b.root, b.edges); app.fresh(); fill(); toast(`${num(b.edges.length)} moves from ${num(b.games)} game${b.games === 1 ? '' : 's'} added.`); return true;
  };
  return [p('Read in PGN from books, Lichess studies or courses. All variations and comments join your book. Open it on the board and choose Train to learn it like any other course.'), pgnInput('book', 'Add to my book', add), box,
    h2('Free online'), h('ul', { class: 'links' }, app.content.freeBooks.map(([t, u]) => h('li', null, out(t, u)))), h2('Further reading'), h('ul', { class: 'links' }, app.content.generalBooks.map(t => h('li', null, t)))];
}

const STATES = ['', 'learned', 'solid', 'mastered'];
/** The lines of a chapter as dots. states: for each line 0 open, 1 learned, 2 now */
export const dots = states => h('span', { class: 'dots', role: 'img', 'aria-label': `${states.filter(x => x === 1).length} of ${states.length} lines learned` }, states.map(x => h('i', { class: ['', 'ok', 'now'][x] })));
const unfolded = new Map();          // course -> the chapters that are open
export function course(app, c) {
  const { lines, chapters } = app.course(c), done = app.store.lessons(c.id), elo = app.elo, info = app.byId[c.id], m = names.movesIn, open = app.nextLine(c), next = open || lines.reduce((a, l) => !a || (done[l.id]?.n || 0) < (done[a.id]?.n || 0) ? l : a, null);
  const start = lines[0]?.start || 0, first = lines[0] ? lines[0].san.slice(0, start) : [], prefix = lines[0] ? lines[0].uci.slice(0, start) : [], here = open ? chapters.findIndex(x => x.lines.includes(open)) : -1, who = c.side === 'w' ? 'Black' : 'White';
  const known = lines.filter(l => done[l.id]).length, ready = chapters.filter(x => x.lines.every(l => done[l.id])).length, seen = unfolded.get(c.id) || { here: -1, set: new Set() };
  if (seen.here !== here) { seen.set.delete(seen.here); seen.set.add(here); seen.here = here; unfolded.set(c.id, seen); }     // the chapter where it goes on is open
  const row1 = (l, now) => h('button', { type: 'button', class: 'step' + (now ? ' now' : '') + (names.fits(l.level, elo) ? '' : ' far'), title: names.sanLine(l.san), 'aria-current': now ? 'step' : null, onclick: () => app.lesson(c, l, 'course') },
    h('i', { class: 'spot' + (done[l.id] ? ' ok' : '') }), h('span', null, h('b', null, l.title), h('small', null, names.sanLine(l.san.slice(l.at), l.at))), h('small', null, done[l.id] ? STATES[done[l.id].n].replace(/^./, x => x.toUpperCase()) : names.show(l.level)));
  const stop = (x, i) => {
    const n = x.lines.filter(l => done[l.id]).length, all = x.lines.length, k = x.uci.length, now = i === here, pic = h('i', { class: 'board mini', 'aria-hidden': true }), box = h('div', { class: 'steps-in', id: 'way' + i });
    pic.draw = () => mini(play(x.uci), c.side === 'b'); drawer.observe(pic);
    const fill = () => box.childElementCount || box.append(...x.lines.map(l => row1(l, l === open)), row(button('Learn this variation', () => app.lesson(c, app.nextLine(c, null, [x]) || x.lines.reduce((a, l) => done[l.id].n < done[a.id].n ? l : a), 'course'), 'primary'), button('Open on the board', () => app.explore(x.uci, `${c.title}: ${x.title}`, c.side === 'b', 'course'))));
    const flip = on => { on ? seen.set.add(i) : seen.set.delete(i); if (on) fill(); box.hidden = !on; head.setAttribute('aria-expanded', String(on)); };
    const text = k ? `${x.rest ? 'After' : `${who} plays`} ${names.sanLine(x.san.slice(-1), k - 1)}` + (k - 1 > start ? `  ·  ${names.sanLine(x.san.slice(start), start)}` : '') : 'From the first move';
    const head = h('button', { type: 'button', class: 'open ex', 'aria-controls': 'way' + i, onclick: () => flip(box.hidden) }, pic, h('span', { class: 'what' }, h('b', null, x.title), h('span', { class: 'line' }, text),
      h('span', { class: 'foot' }, h('span', { class: 'lvl' + (names.fits(x.level, elo) ? '' : ' far') }, names.show(x.level)), dots(x.lines.map(l => done[l.id] ? 1 : l === open ? 2 : 0)), h('span', null, n ? `${n} / ${all}` : `${all} line${all === 1 ? '' : 's'}`))));
    flip(seen.set.has(i));
    return h('li', { class: n === all ? 'ok' : now ? 'now' : '' }, h('i', { class: 'num', style: `--part:${n / all}turn`, 'aria-hidden': true }, h('span', null, n === all ? '' : String(i + 1))), head, box);
  };
  const games = h('p'), block = (t, xs) => xs?.length ? [h2(t), xs.length > 1 ? h('ul', { class: 'links' }, xs.map(x => h('li', null, x))) : h('p', null, xs)] : [], far = lines.filter(l => !names.fits(l.level, elo) && !done[l.id]).length;
  if (prefix.length) app.masterGames().then(gs => { const line = prefix.join(' ') + ' ', n = gs.filter(g => (g[5] + ' ').startsWith(line)).length; if (n) games.append(link(`${num(n)} master game${n === 1 ? '' : 's'} in this opening`, () => app.showGames(line, c.title))); }).catch(() => {});
  const demo = h('i', { class: 'board mini', role: 'img', 'aria-label': names.sanLine(first) }, mini(play(prefix), c.side === 'b'));
  const again = known > 0 && link('Reset course', async () => { if (await confirmBox('Reset course', `Delete your progress in “${c.title}”? Your review positions are kept.`, 'Reset')) { app.store.dropCourse(c.id); app.go('openings'); } });
  return h('section', { class: 'page' }, h('div', { class: 'ends' }, link('‹ All openings', () => app.go('openings')), again),
    h('section', { class: 'card about' }, demo, h('div', null, h('h1', null, c.title), p([SIDE[c.side], info && names.show(info.level), names.sanLine(first)].filter(Boolean).join('  ·  ')), info && h('p', null, m(info.idea)), bar(lines.length ? known / lines.length : 0), p(`${known} of ${lines.length} lines  ·  ${ready} of ${chapters.length} variations`),
      h('p', { class: 'ahead' }, open ? `Next: ${chapters[here].title}` + (open.title === 'Main line' ? '' : `, ${open.title}`) : 'You know every line of this course.'),
      row(button(open ? known ? 'Continue' : 'Start course' : 'Practise again', () => next && app.lesson(c, next, 'course'), 'primary', { disabled: !next }), chapters.length > 1 && button('Tour of the variations', () => app.tour(c)), button('Open on the board', () => app.explore(prefix, c.title, c.side === 'b', 'course'))))),
    h('div', { class: 'cols course' }, h('div', null, h2('The variations'), h('ol', { class: 'way' }, chapters.map(stop)), far > 0 && p(`${far} line${far === 1 ? ' is' : 's are'} above your level (${names.show(elo)}). They come at the end, but you can start them at any time.`)),
      h('section', { class: 'card' }, info && [block('Plans', info.plans.map(m)), block('Watch out', [m(info.watch)]), block('Books', info.books.length ? info.books : app.content.generalBooks.slice(0, 2))],
        h2('Videos'), h('ul', { class: 'links' }, [...(info?.videos || []).map(([t, u]) => out(t, u)), out('Search YouTube for more', 'https://www.youtube.com/results?search_query=' + encodeURIComponent('chess opening ' + c.title))].map(x => h('li', null, x))), games)));
}

// ---------------------------------------------------------------- practice

export const principles = app => { const known = app.store.get('principles'); return page('Principles', p('You make the moves yourself and learn why they are played.' + (known.length ? `  ·  ${known.length} of ${app.principles.length} done` : '')),
  h('div', { class: 'shelves' }, app.content.principleGroups.map(g => shelf(g, app.principles.filter(x => x[1] === g).map(x => exercise({ title: x[3], text: names.movesIn(x[4].split('. ')[0].replace(/\.$/, '') + '.'), done: known.includes(x[0]), note: names.fits(x[2], app.elo) ? '' : names.show(x[2]), fn: () => app.showPrinciple(x[0]) })))))); };
export const puzzles = app => { const [ok, n] = app.store.puzzleStats(), c = app.content; return page('Puzzles',
  card('Mixed puzzles', p(`Your level: ${names.show(app.store.get('puzzle_rating'))}${n ? `  ·  ${ok} of ${n} solved` : ''}. The puzzles get harder as you improve.`), button('Solve puzzles', () => app.puzzle('', 'Mixed puzzles'), 'primary')),
  h('div', { class: 'shelves' }, c.puzzleGroups.map(([g, list]) => shelf(g, list.filter(([k]) => c.counts[k]).map(([k, t]) => exercise({ title: t, note: num(c.counts[k]), fn: () => app.puzzle(k, t) })), 'small')))); };
export const middlegame = app => page('Middlegame',
  h('div', { class: 'shelf wide' }, card('Guess the move', p('Eight positions from a master game. Find the winner’s moves.'), button('Draw a game', () => app.guess(), 'primary')), card('Middlegame puzzles', p('Tactics from the middle of real games.'), button('Solve puzzles', () => app.puzzle('middlegame', 'Middlegame')))),
  h2('Typical structures'), p('Play one on against Stockfish. The coach rates every move and helps with hints.'),
  h('div', { class: 'shelf' }, app.content.structures.slice().sort((a, b) => a[2] - b[2]).map(s => exercise({ title: s[0], text: names.movesIn(s[4]), pos: () => playSan(s[3]), flip: s[1] === 'b', level: names.show(s[2]), near: names.fits(s[2], app.elo), note: SIDE[s[1]], fn: () => app.structure(s[0], 'middlegame') }))));
export function endgame(app) {
  const done = app.store.d.endgames, all = app.content.endgames, n = all.filter(e => done[e[1]]).length;
  return page('Endgame', p('Win or hold these positions against Stockfish at full strength.' + (n ? `  ·  ${n} of ${all.length} done` : '')), h('div', { class: 'shelves' }, [...new Set(all.map(e => e[0]))].map(g => shelf(g, all.filter(e => e[0] === g).map(e => exercise({ title: e[1], text: names.movesIn(e[5]), pos: () => new Pos(e[3]), flip: !new Pos(e[3]).white, level: names.show(e[2]), near: names.fits(e[2], app.elo), note: `Goal: ${e[4] === 'win' ? 'win' : 'draw'}`, done: !!done[e[1]], fn: () => app.endgame(e[1], 'endgame') }))))));
}
const FULL = 'Full strength';
export const strength = v => v >= 3000 ? FULL : names.show(v);
const field = (id, text, ...x) => h('div', { class: 'field' }, h('label', { for: id }, text), h('div', null, x));
/** One of a few, as a row of buttons. */
const choice = (id, name, opts, value, fn) => { const bs = opts.map(([t, v]) => h('button', { type: 'button', class: 'chip', 'aria-pressed': String(v === value), onclick: () => { el.set(v); fn(v); } }, t)), el = h('div', { class: 'chips', id, role: 'group', 'aria-label': name }, bs); el.set = v => bs.forEach((b, i) => b.setAttribute('aria-pressed', String(opts[i][1] === v))); return el; };
export function playPage(app) {
  const s = app.store, demo = new Board(); let side = 'w', id = ''; demo.loud = false;
  const at = () => id ? playSan(app.byId[id].line) : new Pos(), look = () => { demo.setFlip(side === 'b'); demo.show(at()); };
  const color = choice('color', 'Your color', [['White', 'w'], ['Black', 'b'], ['Random', 'r']], side, v => { side = v; look(); });
  const start = () => { const c = app.byId[id]; app.play({ pos: at(), side: side === 'r' ? 'wb'[Math.floor(Math.random() * 2)] : side, title: c ? c.title : 'Game against Stockfish', text: c ? names.movesIn(c.idea) : '', elo: s.get('level'), back: 'play' }); };
  look();
  return page('Play', p('A game against Stockfish. The coach rates and explains each of your moves.'), h('section', { class: 'card setup' }, h('div', null,
    h('h3', null, 'Strength'), choice('level', 'Strength', [...names.OWN.map((x, i) => [names.tierName(i), x]), [FULL, 3000]], s.get('level') >= 3000 ? 3000 : names.OWN[names.tier(s.get('level'))], v => s.set('level', v)),
    h('h3', null, 'Your color'), color,
    h('h3', null, 'Opening'), select('from', [['Starting position', ''], ...app.content.courses.map(c => [`${c.title} (${SIDE[c.side]}, ${names.show(c.level)})`, c.id])], '', v => { id = v; if (v) color.set(side = app.byId[v].side); look(); }, 'Opening'),
    row(button('Start game', start, 'primary'))), h('div', { class: 'demo' }, demo.el)));
}

const WHEN = [['All games', null], ['Historical games', true], ['Before 1900', [0, 1899]], ['1900 to 1949', [1900, 1949]], ['1950 to 1999', [1950, 1999]], ['2000 to 2020', [2000, 2020]], ['Games of today', false]];
export function gamesPage(app) { return page('Game library', tabs('games', [['Master games', () => masters(app)], ['My games', () => mine(app)]])); }
function masters(app) {
  const f = app.gameFilter ??= { q: '', prefix: '', title: '', old: null }, box = h('div', null, p('Loading games …')); let all, t;
  const fill = () => {
    if (!all) return;
    const ws = f.q.toLowerCase().split(/\s+/).filter(Boolean), hits = all.filter(g => (f.old === null || !!g[6] === !!f.old && (!Array.isArray(f.old) || parseInt(g[3]) >= f.old[0] && parseInt(g[3]) <= f.old[1])) && (!f.prefix || (g[5] + ' ').startsWith(f.prefix)) && ws.every(w => (g.hay ??= `${g[0]} ${g[1]} ${g[4]} ${g[3]}`.toLowerCase()).includes(w)));
    if (f.old) hits.sort((a, b) => (parseInt(a[3]) < 100 ? 9999 : +a[3]) - (parseInt(b[3]) < 100 ? 9999 : +b[3])); else if (f.prefix || ws.length) hits.sort((a, b) => b[6] - a[6]);
    box.replaceChildren(...(f.prefix ? [h('p', null, `Only ${f.title}. `, link('Show all', () => { f.prefix = ''; fill(); }))] : []), p(`${num(hits.length)} game${hits.length === 1 ? '' : 's'}`),
      ...long(hits, g => item('gm', [g[0], g[1], ['1–0', '½–½', '0–1'][g[2]], g[3], g[4]], () => app.explore(g[5].split(' '), `${g[0]} – ${g[1]}, ${g[3]}`, false, 'games', { at: 0 })), 100));
  };
  app.masterGames().then(g => { all = g; fill(); }).catch(() => box.replaceChildren(p('The games could not be loaded. Check your connection and open this page again.')));
  return [row(h('input', { type: 'search', id: 'gq', value: f.q, placeholder: 'Player, event or year, like Morphy 1858', 'aria-label': 'Search games', oninput: e => { f.q = e.target.value; clearTimeout(t); t = setTimeout(fill, 160); } }), select('gwhen', WHEN, f.old, v => { f.old = v; fill(); }, 'Which games')), box];
}
async function online(site, user) {
  const get = async (u, o) => { const r = await fetch(u, o); if (!r.ok) throw new Error(r.status === 404 ? 'There is no player with this name.' : r.status === 429 ? 'Too many requests. Wait a minute and try again.' : `The site answered with error ${r.status}.`); return r; };
  const u = encodeURIComponent(user);
  if (site === 'lichess') return (await get(`https://lichess.org/api/games/user/${u}?max=100&perfType=bullet,blitz,rapid,classical`, { headers: { Accept: 'application/x-chess-pgn' } })).text();
  const { archives } = await (await get(`https://api.chess.com/pub/player/${u.toLowerCase()}/games/archives`)).json();
  let text = '', n = 0;
  for (const a of archives.reverse().slice(0, 6)) { const { games } = await (await get(a)).json(); for (const g of games.reverse()) if (g.rules === 'chess' && g.pgn && n < 100) { text += g.pgn + '\n\n'; n++; } if (n >= 100) break; }
  return text;
}
function mine(app) {
  const s = app.store, box = h('div'), framed = window.top !== window;
  const fill = () => { const gs = Object.values(s.d.mygames).filter(g => g.moves).sort((a, b) => a.date < b.date ? 1 : -1); box.replaceChildren(...long(gs, g => {
    const mv = g.moves.split(' '), nm = app.book.nameFor(play(mv.slice(0, 24))), dev = app.book.deviation(mv, g.side);
    return item('my', [g.side === 'w' ? g.black : g.white, SIDE[g.side], g.result.replaceAll('1/2', '½').replace('-', '–'), nm ? names.pretty(nm.name) : '', dev === null ? 'opponent left the book' : `you left the book at move ${(dev >> 1) + 1}`], () => app.explore(mv, `${g.white} – ${g.black}`, g.side === 'b', 'games', { at: dev ?? 0 }));
  }, 50)); };
  const user = h('input', { type: 'text', id: 'user', value: s.get('lichess'), placeholder: 'Your user name', 'aria-label': 'User name', autocomplete: 'off' }); let site = 'lichess';
  const add = text => { const gs = pgn.toGames(pgn.parse(text), user.value.trim(), site); gs.slice(0, 500).forEach(g => s.addGame(g)); if (gs.length) s.save('mygames'); fill(); toast(gs.length ? `${Math.min(500, gs.length)} game${gs.length === 1 ? '' : 's'} added.` : 'No suitable games found.'); return gs.length > 0; };
  const get = button('Fetch games', async () => { const u = user.value.trim(); if (!u) return toast('Enter your user name first.'); s.set(site, u); get.disabled = true; try { add(await online(site, u)); } catch (e) { toast(e instanceof TypeError ? 'No connection to the site.' : e.message); } get.disabled = false; });
  fill();
  return [p(framed ? 'Add your games as PGN and see where you leave the book yourself. Lichess and chess.com both offer this file on your profile. Your user name tells the page which side was yours.' : 'Fetch your last 100 games, or add them as PGN, and see where you leave the book yourself. Only the user name is sent.'),
    row(!framed && select('site', [['Lichess', 'lichess'], ['chess.com', 'chesscom']], site, v => { site = v; user.value = s.get(v); }, 'Site'), user, !framed && get), pgnInput('games', 'Add games', add), box];
}

// ---------------------------------------------------------------- options

const EVENTS = { move: 'Your move', opponent: 'Opponent’s move', capture: 'Capture', castle: 'Castling', check: 'Check', promote: 'Promotion', illegal: 'Illegal move', start: 'Game start', correct: 'Right answer', wrong: 'Wrong answer', finish: 'Win or lesson done', end: 'Loss', mate: 'Checkmate', draw: 'Draw', hint: 'Hint', undo: 'Take back', streak: 'Five in a row', goal: 'Daily goal', snort: 'Coach snorts' };
const LISTEN = { move: 'Move', capture: 'Capture', castle: 'Castling', check: 'Check', mate: 'Checkmate', correct: 'Right', wrong: 'Wrong', streak: 'In a row', hint: 'Hint', finish: 'Win', goal: 'Goal', snort: 'Coach' };
/** One file per event; several files at once are matched by their names. */
function ownSounds() {
  const box = h('div', { class: 'own' });
  const pick = (id, text, multiple, fn) => h('label', { class: 'btn' }, text, h('input', { type: 'file', accept: 'audio/*', class: 'sr', id, multiple, onchange: async e => { const fs = [...e.target.files]; e.target.value = ''; if (fs.length) { await fn(fs); fill(); } } }));
  const say = (n, odd, res) => toast([n && `${n} sound${n === 1 ? '' : 's'} added.`, odd.length && `Not used: ${odd.join(', ')}.`, res.includes('session') && 'This browser cannot store them, so they last until you close the page.'].filter(Boolean).join(' '));
  const fill = () => box.replaceChildren(p('Choose your own sound files, such as MP3, WAV or OGG. They stay in this browser and are not uploaded. Events without a file use Wood.'),
    row(pick('ownall', 'Choose several files', true, async fs => { const odd = [], res = []; for (const f of fs) { const ev = sound.guess(f.name), r = ev && await sound.setOwn(ev, f); r ? res.push(r) : odd.push(f.name); } say(res.length, odd, res); }), h('span', { class: 'muted' }, 'Matched by name, like capture.mp3 or castle.mp3')),
    h('div', { class: 'list' }, sound.NAMES.map(ev => h('div', { class: 'ownrow' }, h('span', null, EVENTS[ev]), h('span', { class: 'muted' }, sound.own.get(ev)?.name || 'Wood'),
      button('Play', () => sound.play(ev), '', { 'aria-label': 'Play ' + EVENTS[ev] }), pick('own_' + ev, 'Choose', false, async ([f]) => { const r = await sound.setOwn(ev, f); say(r ? 1 : 0, r ? [] : [f.name], [r]); if (r) sound.play(ev); }),
      sound.own.has(ev) ? button('Remove', async () => { await sound.dropOwn(ev); fill(); }, '', { 'aria-label': 'Remove ' + EVENTS[ev] }) : null))));
  fill(); sound.ready.then(fill);
  return box;
}

export function options(app) {
  const s = app.store, set = k => v => { s.set(k, v); app.apply(); }, sel = (k, t, o, after) => field('o_' + k, t, select('o_' + k, o, s.get(k), v => { set(k)(v); after?.(); }));
  const picker = (k, t, opts, draw) => h('fieldset', { class: 'pick p-' + k }, h('legend', null, t), opts.map(([name, v]) => h('label', null, h('input', { type: 'radio', name: k, value: v, checked: s.get(k) === v, onchange: k !== 'theme' && (() => { set(k)(v); demo?.redraw(); }) }), draw(v), h('span', null, name))));
  let demo = null;
  const say = p(''), about = () => { say.textContent = `${names.ABOUT[names.tier(app.elo)]} Your level decides which openings and lines are offered first.`; }, own = field('elo', 'Your level', select('elo', names.OWN.map((x, i) => [names.tierName(i), x]), names.OWN[names.tier(app.elo)], v => { s.set('elo', v); about(); })); about();
  const theme = () => { const f = picker('theme', 'Theme', Object.entries(LOOKS.themes).map(([k, v]) => [v[0], k]), k => { const m = LOOKS.match[k] || ['ink', 'slate'], b = LOOKS.boards[m[1]], [, bg, pane] = LOOKS.themes[k === 'system' ? matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light' : k];
    return h('i', { style: `--w:${bg};--v:${pane};--a:${b[1]};--b:${b[2]}` }, h('s'), h('s', null, h('u'))); });
    for (const i of f.querySelectorAll('input')) i.onchange = () => { const at = scrollY, turn = () => { app.theme(i.value); app.go('options'); scrollTo(0, at); document.querySelector('.p-theme :checked')?.focus({ preventScroll: true }); };
      if (conf.motion && !conf.light && document.startViewTransition) document.startViewTransition(turn); else turn(); };
    return f; };
  const look = () => [theme(), !s.get('theme').startsWith('glass') ? '' : field('clear', 'Glass transparency', h('input', { type: 'range', id: 'clear', min: '0', max: '100', value: String(s.get('clear')), oninput: e => set('clear')(+e.target.value) })), picker('accent', 'Accent', Object.entries(LOOKS.accents).map(([k, v]) => [v[0], k]), k => h('i', { style: `--l:${LOOKS.accents[k][1]};--k:${LOOKS.accents[k][3]}` })),
    sel('scale', 'Text size', [['Small', .9], ['Normal', 1], ['Large', 1.15], ['Very large', 1.3]]),
    field('', 'Animations', check('o_motion', 'Animate pages, bars and the coach', s.get('motion'), set('motion'))),
    sel('power', 'Performance', [['Automatic', 'auto'], ['Everything on', 'full'], ['Spare the device', 'low']], () => spare()), saving];
  const saving = p(''), spare = () => { saving.textContent = conf.light ? 'This device is spared now: no blur, fewer animations, less memory for Stockfish.' : 'Everything is on. Choose “Spare the device” if the page is slow.'; }; spare();
  const board = () => {
    demo = new Board(m => { demo.show(demo.pos.push(m)); demo.badge(m.to, 'best'); }); demo.free = true;
    demo.redraw = () => { demo.men_.replaceChildren(); demo.men.clear(); demo.show(demo.pos); demo.setFlip(false); };
    demo.show(playSan('e4 e5 Nf3 Nc6 Bc4 Nf6'));
    const o = (k, t) => check('o_' + k, t, s.get(k), v => { set(k)(v); demo.redraw(); });
    /** Légal's mate: White gives the queen. */
    const brilliant = () => {
      const before = playSan('e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6'), m = before.legal().find(x => before.san(x) === 'Nxe5');
      demo.show(before); setTimeout(() => { if (demo.pos === before) { demo.show(before.push(m)); demo.badge(m.to, 'brilliant'); } }, 350);
    };
    return [picker('pieces', 'Pieces', app.content.pieces, k => h('i', null, ['wN', 'bQ'].map(c => h('img', { src: `pieces/${k}/${c}.svg`, alt: '', loading: 'lazy' })))),
      picker('board', 'Board', Object.entries(LOOKS.boards).map(([k, v]) => [v[0], k]), k => h('i', { style: `--a:${LOOKS.boards[k][1]};--b:${LOOKS.boards[k][2]}` })),
      field('boardsize', 'Board size', h('input', { type: 'range', id: 'boardsize', min: '40', max: '100', step: '5', value: String(s.get('boardsize')), oninput: e => set('boardsize')(+e.target.value) })), sel('speed', 'Piece animation', [['Off', 0], ['Fast', 110], ['Normal', 190], ['Slow', 380]]), field('', 'Show', o('coords', 'Coordinates'), o('dots', 'Legal moves'), o('evalbar', 'Evaluation bar')),
      sel('notation', 'Notation', [['English (N, B, R, Q, K)', 'en'], ['Figurines (♘ ♗ ♖ ♕ ♔)', 'fig'], ['German (S, L, T, D, K)', 'de']]), h2('Try it'), h('div', { class: 'try' }, demo.el), row(button('Show a brilliant move', brilliant))];
  };
  const sounds = () => {
    const mine = ownSounds(); mine.hidden = s.get('sound') !== 'own';
    return [sel('sound', 'Sounds', sound.SETS, () => { mine.hidden = s.get('sound') !== 'own'; sound.play('capture'); }), mine, field('volume', 'Volume', h('input', { type: 'range', id: 'volume', min: '0', max: '100', value: String(s.get('volume')), oninput: e => { s.set('volume', +e.target.value); app.apply(); }, onchange: () => sound.play('move') })),
      field('', 'Coach', check('o_coachsound', 'The coach snorts at repeated mistakes', s.get('coachsound'), set('coachsound'))), field('', 'Listen', ...Object.entries(LISTEN).map(([ev, t]) => button(t, () => sound.play(ev))))];
  };
  const coach = () => [own, say, sel('coach', 'Coach explains', [['In full, with the rules behind the moves', 'full'], ['Briefly', 'brief'], ['Only the rating of the move', 'off']]),
    sel('goal', 'Daily goal', [20, 40, 60, 100, 150].map(n => [`${n} points`, n]))];
  const data = () => { const c = app.content, m = c.meta, area = h('textarea', { id: 'backup', rows: 4, 'aria-label': 'Backup text', placeholder: 'Your backup appears here. To restore one, paste it and press Restore.' }); return [
    sel('think', 'Thinking time per move', [['Fast (0.2 s)', .2], ['Normal (0.4 s)', .4], ['Thorough (1 s)', 1], ['Very thorough (3 s)', 3]]), p({ ready: 'Stockfish 19 runs in your browser.', loading: 'Stockfish is starting.', failed: 'Stockfish could not start in this browser. Lessons, puzzles and the book work without it.' }[app.engine.state]),
    h2('Your progress'), p(s.remote ? 'Saved in this browser and in your private storage for this page, so it follows you to your other devices.' : 'Saved in this browser. To take it to another one, copy the backup text and restore it there.'), area,
    row(button('Show backup', () => { area.value = s.dump(); area.select(); navigator.clipboard?.writeText(area.value).then(() => toast('Backup copied.'), () => toast('Copy the marked text to keep it.')); }), button('Restore', () => { try { s.restore(area.value); app.fresh(); app.apply(); toast('Progress restored.'); } catch { toast('This is not a Ouverture backup.'); } })),
    h2('About the data'), p(`The opening book holds ${num(c.variations)} named variations and ${num(c.positions)} positions. Its statistics come from ${num(+m.games_scanned)} master games and ${num(+m.lichess_games)} Lichess games of experienced players. There are ${num(c.puzzles)} puzzles and ${num(c.games)} master games to replay.`),
    p('Levels are set by hand for each opening and refined with Lichess games of players of every strength. They are a guide, not a rule.'), p('Sources: lichess-org/chess-openings (CC0), eco.json (MIT), old chess books from Project Gutenberg (public domain), Lichess broadcasts (CC BY-SA 4.0), database.lichess.org (CC0), Wikibooks (CC BY-SA 4.0). Stockfish and this page: GPL-3.0-or-later.'),
    h('p', null, out('Licences and sources', 'licenses/README.md'), ' · ', out('Piece sets', 'pieces/LICENSES.md'))]; };
  return page('Settings', tabs('options', [['Look', look], ['Board', board], ['Sound', sounds], ['Coach and training', coach], ['Engine and data', data]]));
}

export function welcome(app) {
  let own = 0; const about = h('p', { class: 'small' });
  const chips = names.TIERS.map(([, t], i) => button(t, () => { own = i; mark(); })), mark = () => { chips.forEach((b, i) => b.setAttribute('aria-pressed', i === own)); about.textContent = names.ABOUT[own]; }; mark();
  const demo = new Board(); demo.loud = false; const path = playSan('e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O').path(); let i = 5; demo.show(path[i]);
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) app.every(1500, () => { i = (i + 1) % path.length; demo.show(path[i]); });
  const go = () => { const s = app.store; for (const k of ['elo', 'level', 'puzzle_rating']) s.set(k, names.OWN[own]); app.go('dashboard'); };
  return h('section', { class: 'page first' }, h('div', { class: 'hero' }, h('div', { class: 'demo' }, demo.el), h('div', null, h('h1', null, 'Learn openings one move at a time'),
    h('p', null, `${app.content.courses.length} courses, a coach that explains every move, ${num(app.content.puzzles)} puzzles and Stockfish to play against.`), h('p', { id: 'ask' }, 'How strong do you play?'), h('div', { class: 'row chips', role: 'group', 'aria-labelledby': 'ask' }, chips), about, row(button('Start', go, 'primary')), h('p', { class: 'small' }, 'Your level decides which openings come first. You can change it at any time.'))));
}
