"""Fetch Wikibooks "Chess Opening Theory" (CC BY-SA 4.0) for the most played positions. Can be resumed.
Usage: fetch_wikibooks.py book.sqlite output.json [COUNT]"""
import json, os, sqlite3, sys, time, urllib.error, urllib.parse, urllib.request
import chess
db, out, N = sqlite3.connect(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1500
pages = json.load(open(out)) if os.path.exists(out) else {}

root = db.execute('select key from pos where ply=0').fetchone()[0]
cand, stack, seen = [], [(root, 0, 'Chess Opening Theory')], {root}
while stack:
    k, ply, title = stack.pop()
    for uci, san, child, w, d, l, li in db.execute('select uci, san, child, w, d, l, li from edge where parent=? order by w+d+l+li*8 desc', (k,)).fetchall():
        n = w + d + l + li * 8
        if child in seen or ply > 12 or (n < 300 and ply > 1):
            continue
        seen.add(child)
        t = f"{title}/{ply // 2 + 1}{'...' if ply % 2 else '. '}{san}"
        cand.append((n * 1.6 ** -ply if ply > 6 else n, t))
        stack.append((child, ply + 1, t))
todo = [t for _, t in sorted(cand, reverse=True)[:N] if t not in pages]
print(len(cand), 'candidates,', len(todo), 'to do', flush=True)


def get(titles):
    q = urllib.parse.urlencode(dict(format='json', formatversion=2, action='query', prop='revisions', rvprop='content', rvslots='main', redirects=1, titles='|'.join(titles))).encode()
    for i in range(10):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikibooks.org/w/api.php', q, {'User-Agent': 'ouverture-build/1.0'}), timeout=40))
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            r = e.headers.get('Retry-After', '')
            print('429, waiting', r, flush=True)
            time.sleep(max(15 * (i + 1), int(r) if r.isdigit() else 0))
    raise SystemExit('Wikibooks is not accepting requests right now')


for i in range(0, len(todo), 50):
    d = get(todo[i:i + 50])
    for p in d['query']['pages']:
        if 'revisions' in p:
            pages[p['title']] = p['revisions'][0]['slots']['main']['content']
    for t in todo[i:i + 50]:
        pages.setdefault(t, '')
    json.dump(pages, open(out, 'w'), ensure_ascii=False)
    print(i, sum(map(bool, pages.values())), flush=True)
    time.sleep(8)
print('done', flush=True)
