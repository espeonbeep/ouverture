"""Start the newest version: the installed one or a later download (see update.py)."""
import os
import sys


def main():
    from . import paths, update
    if '--version' in sys.argv:
        from . import __version__
        vs = update.installed() if 'OUVERTURE_VERSION' not in os.environ else []
        return print('Ouverture', update.shown(vs[0]) if vs else __version__)
    if 'OUVERTURE_VERSION' not in os.environ and '--selftest' not in sys.argv:
        try:
            v = update.choose()
            if v:
                pid = paths.start(['-P', '-m', 'ouverture', *sys.argv[1:]], update.environment(v))
                return update.mark(v, pid)      # only Windows gets here
        except OSError as e:
            print('Update:', e, file=sys.stderr)
    from .app import main as run
    run()
