"""Progress and settings in ~/.local/share/ouverture/user.sqlite."""
import datetime as dt
import json
import os
import sqlite3

from . import paths

SCHEMA = '''
create table if not exists kv(k text primary key, v text);
create table if not exists day(d text primary key, xp int default 0);
create table if not exists lesson(course text, line text, level int, acc real, primary key(course, line));
create table if not exists started(course text primary key, title text, side text, root text, at text);
create table if not exists card(key int, side text, uci text, line text, due text, ivl real, ease real, reps int, lapses int, primary key(key, side));
create table if not exists course_cache(k text primary key, v blob);
create table if not exists override(key int, side text, uci text, primary key(key, side));
create table if not exists import(id integer primary key, title text, side text, root text, at text);
create table if not exists uedge(parent int, uci text, san text, child int, comment text, import_id int, primary key(parent, uci));
create table if not exists puzzle(id text primary key, ok int, at text);
create table if not exists endgame(title text primary key, ok int);
create table if not exists mygame(id text primary key, white text, black text, result text, date text, side text, moves text, dev int, src text);
'''
DEFAULTS = {'goal': 40, 'theme': 'system', 'accent': 'ink', 'board': 'slate', 'pieces': 'cburnett', 'scale': 1.0, 'notation': 'en',
            'engine': '', 'think': 0.4, 'level': 1200, 'puzzle_rating': 1200, 'coach': 'full',
            'power': 'auto', 'speed': 190, 'motion': True, 'sound': 'wood', 'coachsound': True, 'volume': 60, 'evalbar': True, 'coords': True, 'dots': True,
            'group_by': 0, 'only_mine': False, 'lichess': '', 'chesscom': '', 'autoupdate': True, 'clear': 80, 'boardsize': 100, 'principles': []}


def today():
    return dt.date.today()


class Store:
    def __init__(self, path=None):
        if path is None:
            os.makedirs(paths.data(), exist_ok=True)
            path = os.path.join(paths.data(), 'user.sqlite')
        self.path = path
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)
        self._kv = {k: json.loads(v) for k, v in self.db.execute('select k, v from kv')}

    def get(self, k):
        return self._kv.get(k, DEFAULTS.get(k))

    # --- courses that have been worked out before
    def cached(self, k):
        r = self.db.execute('select v from course_cache where k=?', (k,)).fetchone()
        return r and r[0]

    def keep(self, k, v):
        with self.db:
            self.db.execute('insert or replace into course_cache values (?, ?)', (k, v))

    def forget(self, but=None):
        """Drop the worked-out courses, or only those of another book or version."""
        with self.db:
            self.db.execute('delete from course_cache' + ('' if but is None else ' where substr(k, 1, ?) != ?'), () if but is None else (len(but), but))

    def set(self, k, v):
        self._kv[k] = v
        self.db.execute('replace into kv values(?,?)', (k, json.dumps(v)))
        self.db.commit()

    # --- points and streak
    on_goal = None              # called when the points of the day reach the goal

    def add_xp(self, n):
        d, before, goal = today().isoformat(), self.xp_on(today()), self.get('goal')
        self.db.execute('insert into day values(?,?) on conflict(d) do update set xp = xp + ?', (d, n, n))
        self.db.commit()
        if before < goal <= before + n and self.on_goal:
            self.on_goal()

    def xp_on(self, day):
        r = self.db.execute('select xp from day where d=?', (day.isoformat(),)).fetchone()
        return r[0] if r else 0

    def xp_total(self):
        return self.db.execute('select coalesce(sum(xp),0) from day').fetchone()[0]

    def streak(self):
        d, n = today(), 0
        if not self.xp_on(d):
            d -= dt.timedelta(1)
        while self.xp_on(d):
            n += 1
            d -= dt.timedelta(1)
        return n

    # --- courses
    def start_course(self, cid, title, side, root):
        self.db.execute('insert or ignore into started values(?,?,?,?,?)', (cid, title, side, ' '.join(root), dt.datetime.now().isoformat()))
        self.db.execute('update started set at=? where course=?', (dt.datetime.now().isoformat(), cid))
        self.db.commit()

    def drop_course(self, cid):
        self.db.execute('delete from started where course=?', (cid,))
        self.db.execute('delete from lesson where course=?', (cid,))
        self.db.commit()

    def courses(self):
        return self.db.execute('select course, title, side, root from started order by at desc').fetchall()

    def lessons(self, cid):
        return {l: (lv, a) for l, lv, a in self.db.execute('select line, level, acc from lesson where course=?', (cid,))}

    def finish_lesson(self, cid, line, acc):
        self.db.execute('insert into lesson values(?,?,1,?) on conflict(course, line) do update set level=min(3, level+1), acc=max(acc, excluded.acc)', (cid, line, acc))
        self.db.commit()

    # --- spaced repetition (simplified SM-2)
    def card(self, key, side):
        return self.db.execute('select uci, due, ivl, ease, reps, lapses from card where key=? and side=?', (key, side)).fetchone()

    def grade(self, key, side, uci, line, ok):
        c = self.card(key, side)
        ivl, ease, reps, lapses = c[2:] if c and c[0] == uci else (0, 2.4, 0, 0)
        if c and c[0] == uci and ok and c[1] > today().isoformat():
            return                                  # practised early: do not stretch the interval
        if ok:
            reps += 1
            ivl = {1: 1, 2: 3}.get(reps, max(4, ivl * ease))
        else:
            reps, ivl, lapses, ease = 0, 0, lapses + 1, max(1.4, ease - 0.2)
        due = (today() + dt.timedelta(days=round(min(ivl, 365)))).isoformat()
        self.db.execute('replace into card values(?,?,?,?,?,?,?,?,?)', (key, side, uci, line, due, ivl, ease, reps, lapses))
        self.db.commit()

    def due(self, limit=20):
        return self.db.execute('select key, side, uci, line from card where due<=? order by lapses desc, due limit ?', (today().isoformat(), limit)).fetchall()

    def due_count(self):
        return self.db.execute('select count(*) from card where due<=?', (today().isoformat(),)).fetchone()[0]

    def card_count(self):
        return self.db.execute('select count(*) from card').fetchone()[0]

    # --- own repertoire and imports
    def override(self, key, side):
        r = self.db.execute('select uci from override where key=? and side=?', (key, side)).fetchone()
        return r and r[0]

    def set_override(self, key, side, uci):
        self.db.execute('replace into override values(?,?,?)', (key, side, uci))
        self.db.execute('delete from card where key=? and side=? and uci<>?', (key, side, uci))
        self.db.commit()

    def user_edges(self, key):
        return self.db.execute('select uci, san, child, comment from uedge where parent=?', (key,)).fetchall()

    # --- exercises
    def puzzle_done(self, pid, ok):
        self.db.execute('replace into puzzle values(?,?,?)', (pid, int(ok), dt.datetime.now().isoformat()))
        self.db.commit()

    def puzzles_seen(self):
        return {r[0] for r in self.db.execute('select id from puzzle where ok=1')}

    def puzzle_stats(self):
        return self.db.execute('select count(*), coalesce(sum(ok),0) from puzzle').fetchone()

    def endgames(self):
        return dict(self.db.execute('select title, ok from endgame'))

    def endgame_done(self, title, ok):
        self.db.execute('insert into endgame values(?,?) on conflict(title) do update set ok=max(ok, excluded.ok)', (title, int(ok)))
        self.db.commit()
