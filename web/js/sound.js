// Sound effects, decoded once and played through Web Audio.
export const SETS = [['Wood', 'wood'], ['Felt', 'felt'], ['Stone', 'stone'], ['Marimba', 'marimba'], ['Piano', 'piano'], ['Hand drum', 'drum'], ['Glass', 'glass'], ['Arcade', 'arcade'], ['My own', 'own'], ['Off', '']];
export const NAMES = ['move', 'opponent', 'capture', 'castle', 'check', 'promote', 'illegal', 'start', 'correct', 'wrong', 'finish', 'end', 'mate', 'draw', 'hint', 'undo', 'streak', 'goal', 'snort'];
let set = 'wood', volume = .6, coach = true, ctx = null, last = {};
const buffers = new Map();
export function setup(name, vol, horse = true) { set = name; volume = vol / 100; coach = horse; warm(); }
const wake = () => { try { if (!ctx) { ctx = new AudioContext({ latencyHint: 'interactive' }); warm(); } if (ctx.state === 'suspended') ctx.resume(); } catch { /* no audio */ } };
for (const e of ['pointerdown', 'keydown']) addEventListener(e, wake, true);

// --- the learner's own files: kept in this browser only, never uploaded
export const own = new Map();
const store = (mode, fn, db = 'ouverture-sounds') => new Promise((done, fail) => {
  const open = indexedDB.open(db, 1);
  open.onupgradeneeded = () => open.result.createObjectStore('files');
  open.onerror = () => fail(open.error);
  open.onsuccess = () => { const t = open.result.transaction('files', mode), r = fn(t.objectStore('files')); t.oncomplete = () => { open.result.close(); done(r.result); }; t.onerror = t.onabort = () => { open.result.close(); fail(t.error); }; };
});
/** Before the new name the files were in a database of another name. */
async function move() {
  const old = 'tabiya-sounds';
  if (!(await indexedDB.databases?.())?.some(d => d.name === old)) return;
  const files = await store('readonly', s => s.getAll(), old), keys = await store('readonly', s => s.getAllKeys(), old);
  await store('readwrite', s => { files.forEach((f, i) => s.keyPath ? s.put(f) : s.put(f, keys[i])); return s.count(); });
  indexedDB.deleteDatabase(old);
}
export const ready = (async () => { try { await move(); } catch { /* the next visit tries again */ } try { for (const { event, name, bytes } of await store('readonly', s => s.getAll())) own.set(event, { name, bytes }); } catch { /* no storage here: own sounds last until the page is closed */ } for (const k of [...buffers.keys()]) if (k.startsWith('own/')) buffers.delete(k); warm(); })();
/** Which event does a file name belong to? */
export function guess(file) {
  const n = file.toLowerCase().replace(/\.\w+$/, '');
  return [[/illegal/, 'illegal'], [/stale|draw|remis/, 'draw'], [/mate|matt/, 'mate'], [/hint|tipp/, 'hint'], [/undo|back/, 'undo'], [/streak|row|combo/, 'streak'], [/goal|ziel|daily/, 'goal'], [/snort|horse|coach|pferd/, 'snort'], [/promot/, 'promote'], [/castl|rochade/, 'castle'], [/captur|take|schlag/, 'capture'], [/check|schach/, 'check'], [/oppon|gegner/, 'opponent'], [/start|begin/, 'start'], [/incorrect|wrong|fals/, 'wrong'], [/correct|right|richtig/, 'correct'], [/win|victory|finish|sieg/, 'finish'], [/end|lose|loss|draw/, 'end'], [/move|zug/, 'move']].find(([re]) => re.test(n))?.[1];
}
/** Returns 'saved', 'session' (could not be stored) or null (not a sound file). */
export async function setOwn(event, file) {
  const bytes = await file.arrayBuffer();
  wake();
  try { await ctx.decodeAudioData(bytes.slice(0)); } catch { return null; }
  own.set(event, { name: file.name, bytes }); buffers.delete('own/' + event);
  try { await store('readwrite', s => s.put({ event, name: file.name, bytes }, event)); return 'saved'; } catch { return 'session'; }
}
export async function dropOwn(event) { own.delete(event); buffers.delete('own/' + event); try { await store('readwrite', s => s.delete(event)); } catch { /* was never stored */ } }

function load(name) {
  if (set === 'own' && own.has(name)) {
    const k = 'own/' + name;
    if (!buffers.has(k)) buffers.set(k, ctx.decodeAudioData(own.get(name).bytes.slice(0)).catch(() => null));
    return buffers.get(k);
  }
  const f = `sounds/${set === 'own' ? 'wood' : set}/${name}.wav`;
  if (!buffers.has(f)) buffers.set(f, fetch(f).then(r => r.arrayBuffer()).then(b => ctx.decodeAudioData(b)).catch(() => null));
  return buffers.get(f);
}
/** Decode the whole set ahead, so that the first move already sounds without delay. */
const warm = () => { if (ctx && set) for (const n of NAMES) load(n); };
/** delay in seconds, for a signal that follows the sound of a move */
export async function play(name, delay = 0, rate = 0) {
  if (!ctx || !set || !volume || performance.now() - (last[name] || 0) < 60) return;
  last[name] = performance.now();
  const b = await load(name);
  if (!b) return;
  const src = ctx.createBufferSource(), gain = ctx.createGain();
  src.buffer = b; gain.gain.value = volume;
  if (set !== 'own' && ['move', 'opponent', 'capture', 'castle'].includes(name)) src.playbackRate.value = .97 + Math.random() * .06;      // no two pieces land alike
  if (rate && set !== 'own') src.playbackRate.value = rate;
  src.connect(gain).connect(ctx.destination); src.start(delay ? ctx.currentTime + delay : 0);
}
/** The signal for a right move climbs a note with every one in a row. */
export const right = (streak, delay = .13) => { play('correct', delay, 2 ** ([0, 2, 4, 7, 9, 12][Math.max(0, Math.min(5, streak - 1))] / 12)); if (streak && streak % 5 === 0) play('streak', delay + .26); };
/** The coach has had enough: from the second mistake on. */
export const snort = level => { if (coach && level >= 2) play('snort', .3); };
/** own: did the learner make this move? */
export const forMove = (before, m, after, own = true) => after.mate() ? 'mate' : after.check() ? 'check' : m.promo ? 'promote' : before.isCastling(m) ? 'castle' : before.isCapture(m) ? 'capture' : own ? 'move' : 'opponent';
