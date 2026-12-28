"""An installation from before the new name keeps its old entry in the menu when it updates itself. This gives the entry the new name.
Needs no administrator: an entry of the user goes before one of the system."""
import glob
import os
import re
import shutil

from . import paths

ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons', 'logo.svg')
MARK = 'X-Ouverture-Renamed=true'
OLD = 'tabiya.desktop'
NEW = 'ouverture.desktop'


def _read(f):
    try:
        with open(f, encoding='utf-8') as h:
            return h.read()
    except (OSError, ValueError):
        return ''


def _write(f, text):
    if _read(f) != text:
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, 'w', encoding='utf-8') as h:
            h.write(text)


def _set(text, key, value):
    """Sets a key in the main section of the entry."""
    main, sep, rest = text.partition('\n[Desktop Action')
    line = f'{key}={value}'
    main, n = re.subn(rf'(?m)^{key}=.*$', lambda _: line, main, count=1)
    return main.rstrip('\n') + ('' if n else '\n' + line) + ('' if sep else '\n') + sep + rest


def _named(text, icon):
    text = re.sub(r'(?m)^Name\[.*\n?', '', text)
    return _set(_set(text, 'Name', 'Ouverture'), 'Icon', icon)


def linux(home, system, copies=()):
    """home: folder for the data of the user, system: those of the system, copies: entries on the desktop and in panels."""
    mine = os.path.join(home, 'applications')
    old, new = os.path.join(mine, OLD), os.path.join(mine, NEW)
    shared = lambda name: next((t for d in system if (t := _read(os.path.join(d, 'applications', name)))), '')
    copies = [f for f in copies if re.search(r'(?mi)^Name=Tabiya\s*$', _read(f))]
    if MARK in _read(new) and shared(NEW):          # installed anew: its own entry is enough
        os.remove(new)
        if MARK in _read(old) and not shared(OLD):
            os.remove(old)
    text = _read(old) or shared(OLD)
    if not text and not copies:
        return
    folder = paths.data()
    icon = os.path.join(folder, 'ouverture.svg')
    _write(icon, _read(ICON))
    if text and MARK not in _read(old):
        cmd = re.search(r'(?m)^Exec=("[^"]+"|\S+)', text)
        start = os.path.join(folder, 'start.sh')      # also right after a new installation, when the old command is gone
        _write(start, '#!/bin/sh\nfor p in ouverture "$HOME/.local/bin/ouverture" %s; do\n\tif command -v "$p" >/dev/null 2>&1; then exec "$p" "$@"; fi\ndone\n' % (cmd[1] if cmd else 'tabiya'))
        os.chmod(start, 0o755)
        text = _set(_set(_named(text, icon), 'Exec', f'"{start}"'), *MARK.split('='))
        if not _read(new) and not shared(NEW):
            _write(new, text)
        _write(old, _set(text, 'NoDisplay', 'true'))        # still there for a panel that points to it
    for f in copies:
        _write(f, _named(_read(f), icon))


def windows(folders):
    for d in folders:
        old, new = os.path.join(d, 'Tabiya.lnk'), os.path.join(d, 'Ouverture.lnk')
        if os.path.isfile(old):
            if os.path.exists(new):
                os.remove(old)
            else:
                os.rename(old, new)


def rename(desktop):
    """desktop: the folder with the icons on the desktop"""
    try:
        if paths.WINDOWS:
            windows([desktop, os.path.join(os.environ.get('APPDATA', ''), 'Microsoft', 'Windows', 'Start Menu', 'Programs')])
        elif shutil.which('sh') and os.path.isdir('/usr/share'):
            home = os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share')
            conf = os.environ.get('XDG_CONFIG_HOME') or os.path.expanduser('~/.config')
            system = (os.environ.get('XDG_DATA_DIRS') or '/usr/local/share:/usr/share').split(':')
            linux(home, [d for d in system if d], glob.glob(os.path.join(glob.escape(desktop), '*.desktop')) + glob.glob(os.path.join(glob.escape(conf), 'xfce4', 'panel', 'launcher-*', '*.desktop')))
    except OSError:                 # not allowed: the old name stays
        pass
