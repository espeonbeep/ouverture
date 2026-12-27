"""Automatic updates.

ouverture/channel.txt holds the address of the release folder; without that file nothing is ever fetched.
A new version is downloaded in the background, compared with its checksum, tried once without a window and then
kept in ~/.local/share/ouverture/app (Windows: %LOCALAPPDATA%\\ouverture\\app). The launcher starts the newest version it finds there or in the system.
A version that does not come up is removed on the next start, and the one before it runs again.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import urllib.parse
import urllib.request

from . import __version__, paths

EVERY = 6 * 3600                # seconds between two checks while the app is open
LIMIT = 200 * 1024 * 1024
HERE = os.path.dirname(os.path.abspath(__file__))


def folder():
    return os.path.join(paths.data(), 'app')


def channel():
    try:
        with open(os.path.join(HERE, 'channel.txt'), encoding='utf-8') as f:
            u = f.read().strip()
    except OSError:
        return ''
    return u.rstrip('/') + '/' if u.startswith('https://') or os.environ.get('OUVERTURE_TEST') else ''


ERA = '2.'                      # numbering began anew with 1.1; this puts it after everything that came before


def order(version):
    """The number versions are compared by, in latest.json and in the names of the folders."""
    return ERA + version


def shown(v):
    """The version a learner sees for this number."""
    return v.removeprefix(ERA)


def num(v):
    return tuple(map(int, v.split('.'))) if re.fullmatch(r'\d+(\.\d+){1,3}', v or '') else (0,)


# --- versions in the user's folder
def _bad():
    try:
        with open(os.path.join(folder(), 'bad.json'), encoding='utf-8') as f:
            return set(json.load(f))
    except (OSError, ValueError):
        return set()


def reject(v):
    bad = _bad() | {v}
    os.makedirs(folder(), exist_ok=True)
    with open(os.path.join(folder(), 'bad.json'), 'w', encoding='utf-8') as f:
        json.dump(sorted(bad), f)
    shutil.rmtree(os.path.join(folder(), v), ignore_errors=True)


def installed():
    """Downloaded versions that are newer than this one, newest first."""
    try:
        vs = os.listdir(folder())
    except OSError:
        return []
    bad = _bad()
    vs = [v for v in vs if num(v) > num(order(__version__)) and v not in bad and os.path.isfile(os.path.join(folder(), v, 'ouverture', '__init__.py'))]
    return sorted(vs, key=num, reverse=True)


def _mark():
    return os.path.join(folder(), 'starting')


def _alive(pid):
    if paths.WINDOWS:                       # os.kill would end the process there
        import ctypes
        k = ctypes.windll.kernel32
        k.OpenProcess.restype = ctypes.c_void_p
        h, code = k.OpenProcess(0x1000, False, pid), ctypes.c_ulong()
        if not h:
            return False
        k.GetExitCodeProcess(ctypes.c_void_p(h), ctypes.byref(code))
        k.CloseHandle(ctypes.c_void_p(h))
        return code.value == 259
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except OSError:
        return True


def choose():
    """The downloaded version to start instead of this one, or None."""
    try:
        with open(_mark(), encoding='utf-8') as f:
            v, pid = f.read().split()
        if not _alive(int(pid)):            # the last start never got as far as a window
            os.remove(_mark())
            reject(v)
    except (OSError, ValueError):
        pass
    vs = installed()
    if not vs:
        return None
    mark(vs[0], os.getpid())
    return vs[0]


def mark(v, pid):
    with open(_mark(), 'w', encoding='utf-8') as f:
        f.write(f'{v} {pid}')


def environment(v):
    """Environment in which python runs the downloaded version v."""
    old = os.environ.get('PYTHONPATH')
    return dict(os.environ, PYTHONPATH=os.path.join(folder(), v) + (os.pathsep + old if old else ''), OUVERTURE_VERSION=v)


def started():
    """The window is up: this version is fine, older downloads can go."""
    try:
        os.remove(_mark())
    except OSError:
        pass
    try:
        for v in os.listdir(folder()):
            if num(v) != (0,) and num(v) < num(order(__version__)) or v.startswith('.new'):
                shutil.rmtree(os.path.join(folder(), v), ignore_errors=True)
    except OSError:
        pass


# --- download
def _get(url, timeout=30):
    if not url.startswith('https://') and not os.environ.get('OUVERTURE_TEST'):
        raise ValueError('not https')
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'ouverture'}), timeout=timeout)


def latest():
    with _get(channel() + 'latest.json') as r:
        d = json.loads(r.read(65536))
    if num(d['version']) == (0,) or not re.fullmatch(r'[\w.-]+', d['file']) or not re.fullmatch(r'[0-9a-f]{64}', d['sha256']):
        raise ValueError('unexpected answer')
    return d


def fetch():
    """Look for a newer version and get it ready. Returns its number, or None if this is the newest."""
    if not channel():
        return None
    d = latest()
    v = d['version']
    if num(v) <= num(order(__version__)) or v in _bad():
        return None
    if v in installed():
        return v
    os.makedirs(folder(), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='.new', dir=folder())
    try:
        arc, h, n = os.path.join(tmp, 'archive'), hashlib.sha256(), 0
        with _get(urllib.parse.urljoin(channel(), d['file'])) as r, open(arc, 'wb') as f:
            while part := r.read(1 << 18):
                n += len(part)
                if n > LIMIT:
                    raise ValueError('archive too large')
                h.update(part); f.write(part)
        if h.hexdigest() != d['sha256']:
            raise ValueError('checksum does not match')
        with tarfile.open(arc) as t:
            t.extractall(tmp, filter='data')
        os.remove(arc)
        if not os.path.isfile(os.path.join(tmp, 'ouverture', '__init__.py')):
            raise ValueError('archive is incomplete')
        # a dry run with an empty profile, so that a broken version never replaces a working one
        with tempfile.TemporaryDirectory() as home:
            env = dict(environment(v), PYTHONPATH=tmp, XDG_DATA_HOME=home, QT_QPA_PLATFORM='offscreen')
            r = subprocess.run([sys.executable, '-P', '-m', 'ouverture', '--selftest'], env=env, cwd=home, timeout=120, capture_output=True, text=True,
                               creationflags=0x08000000 if paths.WINDOWS else 0)      # no console window
        if r.returncode:
            reject(v)
            raise ValueError('the new version does not start: ' + r.stderr.strip()[-300:])
        os.rename(tmp, os.path.join(folder(), v))
        return v
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def in_background(done):
    """done(version or None, error text) is called from the other thread."""
    def run():
        try:
            done(fetch(), '')
        except Exception as e:              # offline, full disk, broken answer: just try again later
            done(None, str(e) or type(e).__name__)
    threading.Thread(target=run, daemon=True).start()
