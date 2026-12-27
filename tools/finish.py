"""Last step: store the size of every course so that the list appears at once, then compact the file.
Usage: finish.py book.sqlite"""
import os, sqlite3, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import ouverture  # noqa
from ouverture.book import Book
from ouverture.content import COURSES
from ouverture.store import Store
bk = Book(Store(':memory:'), sys.argv[1])
n = {c['id']: len(bk.course(c['line'].split(), c['side'], via=c['via'])) for c in COURSES}
bk.db.close()
db = sqlite3.connect(sys.argv[1])
db.executemany('replace into meta values(?,?)', [('course:' + k, str(v)) for k, v in n.items()])
db.commit()
db.execute('vacuum')
print(len(n), 'courses', sum(n.values()), 'lines')
