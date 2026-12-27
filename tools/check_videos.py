"""Check that the video links still exist and show title and channel."""
import concurrent.futures as cf, json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import ouverture  # noqa
from ouverture.content import COURSES


def chk(v):
    try:
        r = urllib.request.urlopen('https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote(v[2], safe=''), timeout=20)
        d = json.load(r)
        return v, d['title'], d['author_name']
    except Exception as e:
        return v, 'ERROR', str(e)


with cf.ThreadPoolExecutor(6) as p:
    for (cid, n, u), t, a in p.map(chk, [(c['id'], n, u) for c in COURSES for n, u in c['videos']]):
        print(cid, '|', n, '|', t, '|', a, '|', u if t == 'ERROR' else '')
