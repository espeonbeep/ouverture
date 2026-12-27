"""What the desktop knows about transparency: a running compositor, blur behind windows, the picture on the desktop."""
import ctypes
from ctypes import POINTER, byref, c_char_p, c_int, c_long, c_uint, c_ulong, c_void_p

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication, QImage

_x = _d = _quiet = _seen = None


class XImage(ctypes.Structure):
    _fields_ = [('width', c_int), ('height', c_int), ('xoffset', c_int), ('format', c_int), ('data', c_void_p), ('byte_order', c_int), ('bitmap_unit', c_int),
                ('bitmap_bit_order', c_int), ('bitmap_pad', c_int), ('depth', c_int), ('bytes_per_line', c_int), ('bits_per_pixel', c_int)]


def _open():
    """Connection of our own; None where there is no X11."""
    global _x, _d, _quiet
    if _d is None and QGuiApplication.platformName() == 'xcb':
        try:
            _x = x = ctypes.CDLL('libX11.so.6')
            for name, back, args in (
                    ('XOpenDisplay', c_void_p, [c_char_p]), ('XInternAtom', c_ulong, [c_void_p, c_char_p, c_int]), ('XDefaultScreen', c_int, [c_void_p]),
                    ('XDefaultRootWindow', c_ulong, [c_void_p]), ('XGetSelectionOwner', c_ulong, [c_void_p, c_ulong]), ('XFlush', c_int, [c_void_p]), ('XFree', c_int, [c_void_p]),
                    ('XChangeProperty', c_int, [c_void_p, c_ulong, c_ulong, c_ulong, c_int, c_int, c_void_p, c_int]), ('XDeleteProperty', c_int, [c_void_p, c_ulong, c_ulong]),
                    ('XGetWindowProperty', c_int, [c_void_p, c_ulong, c_ulong, c_long, c_long, c_int, c_ulong, POINTER(c_ulong), POINTER(c_int), POINTER(c_ulong), POINTER(c_ulong), POINTER(c_void_p)]),
                    ('XGetGeometry', c_int, [c_void_p, c_ulong, POINTER(c_ulong), POINTER(c_int), POINTER(c_int), POINTER(c_uint), POINTER(c_uint), POINTER(c_uint), POINTER(c_uint)]),
                    ('XGetImage', POINTER(XImage), [c_void_p, c_ulong, c_int, c_int, c_uint, c_uint, c_ulong, c_int])):
                f = getattr(x, name)
                f.restype, f.argtypes = back, args
            kind = ctypes.CFUNCTYPE(c_int, c_void_p, c_void_p)
            _quiet = kind(lambda d, e: 0)       # the picture may vanish at any time; that must not end the app
            x.XSetErrorHandler.argtypes = [kind]
            x.XSetErrorHandler(_quiet)
            _d = x.XOpenDisplay(None)
        except (OSError, AttributeError):
            _d = None
    return _d


def composited():
    """Can windows be translucent here? On Wayland always, on X11 while a compositor runs."""
    if QGuiApplication.platformName() != 'xcb':
        return QGuiApplication.platformName().startswith('wayland')
    d = _open()
    return bool(d and _x.XGetSelectionOwner(d, _x.XInternAtom(d, b'_NET_WM_CM_S%d' % _x.XDefaultScreen(d), 0)))


def blur_behind(window, on):
    """Ask KWin, and others that know its property, to blur what lies behind the window."""
    d = _open()
    if d:
        atom = _x.XInternAtom(d, b'_KDE_NET_WM_BLUR_BEHIND_REGION', 0)
        if on:
            _x.XChangeProperty(d, window, atom, 6, 32, 0, None, 0)      # 6: CARDINAL, no rectangles: all of it
        else:
            _x.XDeleteProperty(d, window, atom)
        _x.XFlush(d)


def look():
    """Without a compositor: remember what is on the screen before the window opens, for desktops that leave no picture of their own."""
    global _seen
    s = QGuiApplication.primaryScreen()
    if QGuiApplication.platformName() == 'xcb' and s and not composited():
        q = s.grabWindow(0).toImage().convertToFormat(QImage.Format.Format_RGB32)
        few = q.scaled(24, 16)
        if not q.isNull() and len({few.pixel(x, y) for x in range(24) for y in range(16)}) > 1:      # not just one colour
            q.setDevicePixelRatio(1)
            _seen = soften(q)


def desktop():
    return _picture() or _seen


def _picture():
    """The desktop's picture, softened, as programs like feh and nitrogen leave it; None if there is none."""
    if QGuiApplication.platformName() == 'windows':
        return _windows()
    d = _open()
    if not d:
        return None
    root = _x.XDefaultRootWindow(d)
    kind, fmt, n, rest, data = c_ulong(), c_int(), c_ulong(), c_ulong(), c_void_p()
    for name in (b'_XROOTPMAP_ID', b'ESETROOT_PMAP_ID'):
        _x.XGetWindowProperty(d, root, _x.XInternAtom(d, name, 0), 0, 1, 0, 20, byref(kind), byref(fmt), byref(n), byref(rest), byref(data))      # 20: PIXMAP
        pm = ctypes.cast(data, POINTER(c_ulong))[0] if data and n.value else 0
        if data:
            _x.XFree(data)
        if pm:
            break
    else:
        return None
    r, a, b, w, h, e, f = c_ulong(), c_int(), c_int(), c_uint(), c_uint(), c_uint(), c_uint()
    if not _x.XGetGeometry(d, pm, byref(r), byref(a), byref(b), byref(w), byref(h), byref(e), byref(f)) or w.value < 64 or h.value < 64:
        return None
    im = _x.XGetImage(d, pm, 0, 0, w.value, h.value, c_ulong(-1).value, 2)
    if not im:
        return None
    i = im.contents
    q = None
    if i.bits_per_pixel == 32 and i.data:
        q = QImage(ctypes.string_at(i.data, i.bytes_per_line * i.height), i.width, i.height, i.bytes_per_line, QImage.Format.Format_RGB32).copy()
        q = soften(q)
    _x.XDestroyImage.argtypes = [c_void_p]
    _x.XDestroyImage(ctypes.cast(im, c_void_p))
    return q


def _windows():
    """Windows makes framed windows opaque, so the glass shows the wallpaper itself."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Control Panel\Desktop') as k:
            pic = QImage(winreg.QueryValueEx(k, 'WallPaper')[0])
    except OSError:
        return None
    s = QGuiApplication.primaryScreen()
    if pic.isNull() or not s:
        return None
    w, h = round(s.geometry().width() * s.devicePixelRatio()), round(s.geometry().height() * s.devicePixelRatio())
    pic = pic.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
    return soften(pic.copy((pic.width() - w) // 2, (pic.height() - h) // 2, w, h).convertToFormat(QImage.Format.Format_RGB32))


def soften(q, by=9):
    smooth, whole = Qt.TransformationMode.SmoothTransformation, Qt.AspectRatioMode.IgnoreAspectRatio
    return q.scaled(max(1, q.width() // by), max(1, q.height() // by), whole, smooth).scaled(q.width(), q.height(), whole, smooth)
