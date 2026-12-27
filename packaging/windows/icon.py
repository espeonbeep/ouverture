"""Draw the logo in the sizes Windows wants and put them into one .ico file. Usage: icon.py OUTPUT"""
import os
import struct
import sys

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PyQt6.QtCore import QBuffer, QRectF, Qt  # noqa: E402
from PyQt6.QtGui import QGuiApplication, QImage, QPainter  # noqa: E402
from PyQt6.QtSvg import QSvgRenderer  # noqa: E402

app = QGuiApplication([])
svg = QSvgRenderer(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ouverture', 'icons', 'logo.svg'))
pics = []
for n in (16, 24, 32, 48, 64, 128, 256):
    im = QImage(n, n, QImage.Format.Format_ARGB32)
    im.fill(Qt.GlobalColor.transparent)
    p = QPainter(im)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    svg.render(p, QRectF(0, 0, n, n))
    p.end()
    b = QBuffer()
    b.open(QBuffer.OpenModeFlag.WriteOnly)
    im.save(b, 'PNG')
    pics.append((n, bytes(b.data())))
at = 6 + 16 * len(pics)
head = struct.pack('<HHH', 0, 1, len(pics))
for n, d in pics:
    head += struct.pack('<BBBBHHII', n % 256, n % 256, 0, 0, 1, 32, len(d), at)
    at += len(d)
with open(sys.argv[1], 'wb') as f:
    f.write(head + b''.join(d for _, d in pics))
