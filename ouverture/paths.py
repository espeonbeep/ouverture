"""Where Ouverture keeps its files on Linux, Windows and macOS."""
import os
import sys

WINDOWS = sys.platform == 'win32'


OLD = 'tabiya'                  # the name of the folder before the new name
_data = None


def data():
    """Folder for progress, downloads and engines."""
    global _data
    if _data is None:
        base = os.environ.get('XDG_DATA_HOME')
        if not base:
            base = os.environ.get('LOCALAPPDATA') if WINDOWS else os.path.expanduser('~/Library/Application Support') if sys.platform == 'darwin' else None
        _data = _folder(base or os.path.expanduser('~/.local/share'))
    return _data


def _folder(base, here=os.path.abspath(__file__), windows=WINDOWS):
    """The folder in base. One with the old name is renamed, everything in it stays."""
    old, new = os.path.join(base, OLD), os.path.join(base, 'ouverture')
    inside = here.startswith(old + os.sep)      # started by an older installation, which looks for this version under the old name
    try:
        if os.path.isdir(old) and not os.path.lexists(new):
            if inside and windows:              # no links there without an administrator: the new installer comes first
                return old
            os.rename(old, new)
            if inside:
                try:
                    os.symlink(new, old)
                except OSError:
                    os.rename(new, old)
                    return old
        elif os.path.islink(old) and not inside and not os.path.realpath(here).startswith(os.path.realpath(new) + os.sep):
            os.unlink(old)                  # a new installation needs no link
    except OSError:                         # in use or not allowed: the next start tries again
        if not os.path.isdir(new) and os.path.isdir(old):
            return old
    return new


def start(args, env=None):
    """Run python with these arguments in place of this process. Windows cannot replace a process, there a new one takes over."""
    if not WINDOWS:
        os.execve(sys.executable, [sys.executable, *args], env or dict(os.environ))
    import subprocess
    return subprocess.Popen([sys.executable, *args], env=env, close_fds=True).pid
