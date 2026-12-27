"""Unpack the parts of Python and Qt that Ouverture uses. Usage: collect.py PYTHON.nupkg TARGET WHEEL..."""
import os
import re
import sys
import zipfile

PYTHON = re.compile(r'tools/(?!include/|libs/|Lib/(test|idlelib|tkinter|turtledemo|ensurepip|venv|site-packages)/|DLLs/(_tkinter|_test|_ctypes_test|tcl|tk))')
PYQT = re.compile(r'''(?x)PyQt6/(
    __init__\.py | sip\..*\.pyd | (QtCore|QtGui|QtWidgets|QtSvg|QtMultimedia|QtNetwork)\.pyd
    | Qt6/bin/(Qt6(Core|Gui|Widgets|Svg|Multimedia|Network)|msvcp140.*|vcruntime140.*|concrt140)\.dll
    | Qt6/plugins/(platforms|styles|iconengines)/.*\.dll
    | Qt6/plugins/imageformats/q(svg|jpeg|ico|webp|gif)\.dll
    | Qt6/plugins/multimedia/windows.*\.dll)$|PyQt6.*\.dist-info/.*(LICENSE|METADATA).*''')


def take(archive, keep, target, cut=''):
    with zipfile.ZipFile(archive) as z:
        for n in z.namelist():
            if n.endswith('/') or '..' in n or not keep.match(n):
                continue
            path = os.path.join(target, *n[len(cut):].split('/'))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as f:
                f.write(z.read(n))


if __name__ == '__main__':
    take(sys.argv[1], PYTHON, sys.argv[2], 'tools/')
    site = os.path.join(sys.argv[2], 'Lib', 'site-packages')
    for w in sys.argv[3:]:
        take(w, PYQT, site)
    with open(os.path.join(site, 'ouverture.pth'), 'w') as f:      # the app lies next to the folder python
        f.write('..\\..\\..\n')
