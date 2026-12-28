"""Stockfish in a thread of its own. Jobs run one after another, results arrive by signal."""
import hashlib
import os
import platform
import queue
import random
import shutil
import sys
import tarfile
import tempfile
import urllib.request
import zipfile

import chess
import chess.engine
from PyQt6.QtCore import QThread, pyqtSignal

from . import paths
from .rating import MATE

PLACES = (os.path.join(paths.data(), 'engine', 'stockfish.exe' if paths.WINDOWS else 'stockfish'), '/usr/bin/stockfish', '/usr/games/stockfish', '/usr/local/bin/stockfish', '/usr/games/bin/stockfish')


def find_engine(configured=''):
    for p in (configured, shutil.which('stockfish'), *PLACES):
        if p and os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


# The official build of the Stockfish project; every other source is refused by its checksum.
RELEASE = 'https://github.com/official-stockfish/Stockfish/releases/download/sf_17.1/'
BUILDS = {'win32': ('stockfish-windows-x86-64.zip', '8b5c6ebd90684ea0900729d955eb9a426557b5f88fa05772404ac7bbe8e9b5cb'),
          'linux': ('stockfish-ubuntu-x86-64.tar', '4dafdd04f71e70755a327b5be258937b281e60ba87bc0a5801399908240d4a73')}


def downloadable():
    return sys.platform in BUILDS and platform.machine().lower() in ('x86_64', 'amd64')


def download(progress=lambda share: None):
    """Fetch Stockfish into the user's folder and return its path."""
    name, sha = BUILDS[sys.platform]
    target = PLACES[0]
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with tempfile.TemporaryDirectory(dir=os.path.dirname(target)) as tmp:
        arc, h, n = os.path.join(tmp, name), hashlib.sha256(), 0
        with urllib.request.urlopen(urllib.request.Request(RELEASE + name, headers={'User-Agent': 'ouverture'}), timeout=30) as r, open(arc, 'wb') as f:
            total = int(r.headers.get('Content-Length') or 0)
            while part := r.read(1 << 18):
                h.update(part); f.write(part)
                n += len(part)
                progress(n / total if total else 0)
        if h.hexdigest() != sha:
            raise ValueError('checksum does not match')
        exe = os.path.join(tmp, 'engine')
        if name.endswith('.zip'):
            with zipfile.ZipFile(arc) as z, open(exe, 'wb') as f:
                shutil.copyfileobj(z.open(next(x for x in z.namelist() if x.endswith('.exe'))), f)
        else:
            with tarfile.open(arc) as t, open(exe, 'wb') as f:
                shutil.copyfileobj(t.extractfile(next(x for x in t.getmembers() if x.isfile() and os.path.basename(x.name) == name[:-4])), f)
        os.chmod(exe, 0o755)
        os.replace(exe, target)
    return target


class Info:
    """Evaluation from White's view: cp, main line, second-best score."""
    __slots__ = ('cp', 'pv', 'second', 'depth')

    def __init__(self, cp, pv=(), second=None, depth=0):
        self.cp, self.pv, self.second, self.depth = cp, list(pv), second, depth

    @property
    def best(self):
        return self.pv[0] if self.pv else None


def terminal(board):
    if board.is_checkmate():
        return Info(-MATE if board.turn else MATE)
    if board.is_stalemate() or board.is_insufficient_material() or board.is_repetition(3) or board.halfmove_clock >= 100:
        return Info(0)
    return None


class Engine(QThread):
    done = pyqtSignal(int, object)
    failed = pyqtSignal(str)

    def __init__(self, path, parent=None, light=False):
        """light: one thread and little memory, for weak computers"""
        super().__init__(parent)
        self.light = light
        self.path, self.jobs, self.calls, self.n = path, queue.Queue(), {}, 0
        self.done.connect(self._deliver)

    @property
    def ok(self):
        return bool(self.path) and self.isRunning()

    def ask(self, board, fn, time=0.4, multipv=2, owner=None):
        """Evaluate a position; fn(Info) is called in the GUI thread."""
        return self._put(('eval', board.copy(), time, multipv), fn, owner)

    def play(self, board, elo, fn, owner=None):
        """Find a move at the given strength, fn(Move)."""
        return self._put(('play', board.copy(), elo, 0), fn, owner)

    def _put(self, job, fn, owner):
        if not self.ok:
            return None
        self.n += 1
        self.calls[self.n] = (fn, owner)
        self.jobs.put((self.n, job))
        return self.n

    def cancel(self, owner):
        for i in [i for i, c in self.calls.items() if c[1] is owner]:
            del self.calls[i]

    def _deliver(self, i, res):
        c = self.calls.pop(i, None)
        if c and res is not None:
            c[0](res)

    def stop(self):
        self.jobs.put(None)
        self.wait(4000)

    def run(self):
        try:
            eng = chess.engine.SimpleEngine.popen_uci(self.path, timeout=20, **({'creationflags': 0x08000000 | 0x00004000} if paths.WINDOWS else {}))      # no console window, below normal priority
            if not paths.WINDOWS:       # the interface goes first when the processor is busy
                try:
                    os.setpriority(os.PRIO_PROCESS, eng.transport.get_pid(), 5)
                except (OSError, AttributeError):
                    pass
            eng.configure({'Threads': 1 if self.light else max(1, min(4, paths.cores() - 1)), 'Hash': 16 if self.light else 128 if (paths.memory() or 8) >= 6 else 64})
        except Exception as e:
            self.failed.emit(str(e))
            return
        while True:
            job = self.jobs.get()
            if job is None:
                break
            i, (kind, b, a, mpv) = job
            if i not in self.calls:         # cancelled in the meantime
                continue
            try:
                res = self._eval(eng, b, a, mpv) if kind == 'eval' else self._play(eng, b, a)
            except chess.engine.EngineTerminatedError as e:
                self.failed.emit(str(e))
                return
            except Exception:
                res = None
            self.done.emit(i, res)
        eng.quit()

    @staticmethod
    def _eval(eng, b, time, mpv):
        t = terminal(b)
        if t:
            return t
        r = eng.analyse(b, chess.engine.Limit(time=time), multipv=min(mpv, b.legal_moves.count()))
        cps = [x['score'].white().score(mate_score=MATE) for x in r]
        return Info(cps[0], r[0].get('pv', []), cps[1] if len(cps) > 1 else None, r[0].get('depth', 0))

    @staticmethod
    def _play(eng, b, elo):
        if b.is_game_over():
            return None
        lo = eng.options['UCI_Elo'].min if 'UCI_Elo' in eng.options else 1320
        if elo >= 3000 or 'UCI_Elo' not in eng.options:
            return eng.play(b, chess.engine.Limit(time=0.5)).move
        if elo < lo:                        # weaker than Stockfish can play by itself
            if random.random() < (lo - elo) / 2600:
                return random.choice(list(b.legal_moves))
            elo = lo
        return eng.play(b, chess.engine.Limit(time=0.15), options={'UCI_LimitStrength': True, 'UCI_Elo': int(elo)}).move
