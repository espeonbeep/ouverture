"""Sound effects. Qt Multimedia if it is installed, otherwise the command line player of PipeWire, PulseAudio or ALSA."""
import os
import shutil
import subprocess
import time

HOME = os.path.join(os.path.dirname(__file__), 'data', 'sounds')
SETS = [('Wood', 'wood'), ('Felt', 'felt'), ('Stone', 'stone'), ('Marimba', 'marimba'), ('Piano', 'piano'), ('Hand drum', 'drum'), ('Glass', 'glass'), ('Arcade', 'arcade'), ('Off', '')]
NAMES = ('move', 'capture', 'castle', 'check', 'promote', 'opponent', 'illegal', 'start', 'correct', 'wrong', 'finish', 'end',
         'mate', 'draw', 'hint', 'undo', 'streak', 'goal', 'snort')

_set, _volume, _effects, _procs, _last = 'wood', 60, {}, [], {}
_player = None
coach = True                # may the coach be heard?


def _backend():
    global _player
    if _player is None:
        try:
            from PyQt6.QtMultimedia import QMediaDevices, QSoundEffect  # noqa: F401
            qt = bool(QMediaDevices.audioOutputs())
        except ImportError:
            qt = False
        _player = 'qt' if qt else next((p for p in ('pw-play', 'paplay', 'aplay') if shutil.which(p)), '')
    return _player


def available():
    return bool(_backend())


def setup(name, volume):
    global _set, _volume
    if name != _set:
        _effects.clear()
    _set, _volume = name, max(0, min(100, int(volume)))
    for e in _effects.values():
        e.setVolume(_volume / 100)


def play(name, wait=0):
    """wait: milliseconds, for a signal that follows another one"""
    if wait:
        from PyQt6.QtCore import QTimer
        return QTimer.singleShot(wait, lambda: play(name))
    if not _set or not _volume or not _backend():
        return
    now = time.monotonic()
    if now - _last.get(name, 0) < .06:
        return
    _last[name] = now
    path = os.path.join(HOME, _set, name + '.wav')
    if _player == 'qt':
        from PyQt6.QtCore import QUrl
        from PyQt6.QtMultimedia import QSoundEffect
        e = _effects.get(name)
        if e is None:
            e = _effects[name] = QSoundEffect()
            e.setSource(QUrl.fromLocalFile(path))
            e.setVolume(_volume / 100)
        e.play()
        return
    _procs[:] = [p for p in _procs if p.poll() is None]
    if len(_procs) > 4:
        return
    vol = {'pw-play': [f'--volume={_volume / 100}'], 'paplay': [f'--volume={int(65536 * _volume / 100)}'], 'aplay': ['-q']}[_player]
    try:
        _procs.append(subprocess.Popen([_player, *vol, path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    except OSError:
        pass


def right(streak):
    """The signal for a right move climbs a note with every one in a row."""
    play(f'correct{min(streak, 6)}' if streak > 1 else 'correct')
    if streak and streak % 5 == 0:
        play('streak', 260)


def snort(level):
    """The coach has had enough: from the second mistake on."""
    if coach and level >= 2:
        play('snort', 230)


def for_move(before, move, after):
    if after.is_checkmate():
        return 'mate'
    if after.is_check():
        return 'check'
    if move.promotion:
        return 'promote'
    if before.is_castling(move):
        return 'castle'
    return 'capture' if before.is_capture(move) else 'move'
