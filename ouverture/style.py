"""Colours and style sheet. The model is a printed score sheet: paper grey, thin rules, one ink colour."""
import os
import re

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QGuiApplication, QLinearGradient, QPalette, QRadialGradient

LIGHT = dict(bg='#eff1f0', surface='#fafbfa', ink='#1c2120', muted='#5f6865', line='#d3d8d5', hover='#e5e9e7', on='#ffffff', good='#47793a', bad='#b23a2e')
DARK = dict(bg='#16191a', surface='#1e2223', ink='#e3e6e4', muted='#8f9995', line='#31373a', hover='#282d2f', on='#10161c', good='#8fbf7c', bad='#e0776a')
BLACK = dict(DARK, bg='#000000', surface='#0d0f10', line='#25292b', hover='#1a1d1f')
# translucent colours are written #AARRGGBB
GLASS = dict(bg='#e8eef7', surface='#80ffffff', ink='#142030', muted='#43516a', line='#38405a80', hover='#8cffffff', on='#ffffff', good='#28692f', bad='#a82c25',
             base='transparent', sep='#28405a80', pop='#f5f9fe', r='13')
GLASS_DARK = dict(bg='#161c2e', surface='#1fffffff', ink='#f1f5fc', muted='#b9c4d8', line='#36ffffff', hover='#30ffffff', on='#0b1626', good='#8fdc9a', bad='#ff9d94',
                  base='transparent', sep='#1cffffff', pop='#252d44', r='13')
LINUX = dict(bg='#1b1925', surface='#24212f', ink='#dedbec', muted='#a19cba', line='#403b57', hover='#312d42', on='#17151f', good='#98d18a', bad='#ef8a8a',
             base='transparent', r='2')
CLUB = dict(bg='#302e2b', surface='#262522', ink='#f1f1ef', muted='#b5b3ae', line='#46433f', hover='#3d3a37', on='#ffffff', good='#8fcb57', bad='#fa7466', r='6')
PARCHMENT = dict(bg='#efe6d3', surface='#f8f2e4', ink='#33261a', muted='#6b5a45', line='#d9cbb0', hover='#e6dac1', on='#ffffff', good='#4b6b2c', bad='#a33a24', r='3')
BLOSSOM = dict(bg='#fbeef2', surface='#fffafb', ink='#33202a', muted='#755c68', line='#edd3dc', hover='#f7e0e8', good='#3d7046', on='#ffffff', bad='#b02a2a', r='12')
OCEAN = dict(bg='#0c1a2b', surface='#13263c', ink='#e2edf6', muted='#9ab0c6', line='#28465f', hover='#1c3651', on='#06131f', good='#7fd1a0', bad='#ff8f86',
             base='transparent', r='8')
FOREST = dict(bg='#141d17', surface='#1c2820', ink='#e4ebe2', muted='#9aab9c', line='#2f4034', hover='#26352b', on='#0e1710', good='#9ad37c', bad='#f08d7c', r='8')
WALNUT = dict(bg='#2a1d15', surface='#35261c', ink='#f3e8da', muted='#c0aa93', line='#523d2e', hover='#443226', on='#20130b', good='#a9cf7c', bad='#f59480')
SUNSET = dict(bg='#2b1b38', surface='#1cffffff', ink='#fbeee9', muted='#dac3cc', line='#36ffffff', hover='#30ffffff', on='#2a1120', good='#a5dd9a', bad='#ffaaa0',
              base='transparent', sep='#1cffffff', pop='#3a2846', r='10')
TERMINAL = dict(bg='#050a06', surface='#0a130c', ink='#b9f5c0', muted='#74b57f', line='#1f4027', hover='#112617', on='#031006', good='#7dff8f', bad='#ff7b6b', r='0')
LIGHTS = ('light', 'glass', 'parchment', 'blossom')     # all others are dark
THEMES = [('System', 'system'), ('Light', 'light'), ('Dark', 'dark'), ('Black', 'black'), ('Liquid glass', 'glass'), ('Dark glass', 'glassdark'),
          ('Linux desktop', 'linux'), ('Chess site', 'club'),
          ('Parchment', 'parchment'), ('Blossom', 'blossom'), ('Ocean', 'ocean'), ('Forest', 'forest'), ('Walnut', 'walnut'), ('Sunset', 'sunset'), ('Terminal', 'terminal')]
LOOKS = {'light': LIGHT, 'dark': DARK, 'black': BLACK, 'glass': GLASS, 'glassdark': GLASS_DARK, 'linux': LINUX, 'club': CLUB,
         'parchment': PARCHMENT, 'blossom': BLOSSOM, 'ocean': OCEAN, 'forest': FOREST, 'walnut': WALNUT, 'sunset': SUNSET, 'terminal': TERMINAL}
MATCH = {'glass': ('aqua', 'frost'), 'glassdark': ('aqua', 'frost'), 'linux': ('violet', 'dusk'), 'club': ('lime', 'club'),
         'parchment': ('sepia', 'parchment'), 'blossom': ('rose', 'petal'), 'ocean': ('teal', 'sea'), 'forest': ('forest', 'moss'), 'walnut': ('ochre', 'walnut'),
         'sunset': ('coral', 'dune'), 'terminal': ('phosphor', 'crt')}      # accent and board that belong to a theme
#          key: name, on light (accent, soft), on dark (accent, soft)
ACCENTS = {
    'ink': ('Ink blue', '#26507f', '#dde6ef', '#8db4dc', '#26333f'),
    'forest': ('Forest', '#2f6b4a', '#dbe9e1', '#86c29f', '#21352b'),
    'wine': ('Wine', '#8a2f45', '#f1dfe3', '#dd8fa2', '#3b252b'),
    'ochre': ('Ochre', '#8a5a14', '#efe5d3', '#d9b06c', '#392f1f'),
    'plum': ('Plum', '#5e4387', '#e6dfee', '#b9a0dd', '#302939'),
    'graphite': ('Graphite', '#3c4543', '#dfe3e1', '#c3cbc8', '#2f3537'),
    'aqua': ('Aqua', '#0a5cb0', '#cfe3f8', '#86c5ff', '#2a4a6b'),
    'violet': ('Violet', '#54487a', '#e2ddf0', '#b5a3f5', '#3b3459'),
    'lime': ('Lime', '#4a7523', '#e0edd2', '#8cc255', '#41502f'),
    'sepia': ('Sepia', '#7a3b1d', '#ecd9c2', '#dda37c', '#3d2c20'),
    'rose': ('Rose', '#ad3566', '#f8dbe6', '#f29bbd', '#432838'),
    'teal': ('Teal', '#0d6b70', '#d0e9e8', '#5fd0cf', '#1a4450'),
    'coral': ('Coral', '#b0432a', '#f7ddd5', '#ff9f7d', '#573345'),
    'phosphor': ('Phosphor', '#1f6b2d', '#d9ecd9', '#5df075', '#153a1d'),
}
#          key: name, light squares, dark squares, last-move colour
BOARDS = {
    'slate': ('Slate', '#e6e4da', '#8a9ea9', '#c9b458'),
    'walnut': ('Walnut', '#ecd9b9', '#ae8463', '#cdc04e'),
    'green': ('Green', '#ebecd3', '#7a9a5b', '#e8d94a'),
    'blue': ('Blue', '#dfe6ec', '#7592b3', '#9fc05a'),
    'olive': ('Olive', '#e3dfc4', '#96905f', '#7fa6b8'),
    'rose': ('Rose', '#f1e2df', '#b98a8b', '#d0b04a'),
    'mono': ('Paper', '#f4f4f2', '#b9bcba', '#e0cb62'),
    'night': ('Night', '#8b98a1', '#4a5963', '#b59f45'),
    'frost': ('Frost', '#eaf2fa', '#8db0d3', '#ffd45e'),
    'dusk': ('Dusk', '#b7b1d2', '#6a628c', '#86d49b'),
    'club': ('Club', '#ebecd0', '#739552', '#f2ea55'),
    'parchment': ('Parchment', '#f0e0bf', '#b98d5f', '#d8b13c'),
    'petal': ('Petal', '#fdeff3', '#d993ab', '#b9d17a'),
    'sea': ('Sea', '#d3e4ea', '#4e87a0', '#f0c75a'),
    'moss': ('Moss', '#e2e6cf', '#5f8160', '#e0c14f'),
    'dune': ('Dune', '#f6dfcd', '#b9737c', '#f2c45c'),
    'crt': ('Phosphor', '#9cc7a2', '#3f7a4c', '#e3e86b'),
}
T = {}
SCALE = 1.0
THEME = 'system'
_dark = None
CLEAR = .7            # how much the glass themes let through


def dark(theme):
    if theme != 'system':
        return theme not in LIGHTS
    h = QGuiApplication.styleHints()
    if hasattr(h, 'colorScheme'):
        return h.colorScheme() == Qt.ColorScheme.Dark
    global _dark                # Qt 6.4 (Debian 12, Ubuntu 24.04): the palette the desktop gave us, before we change it
    if _dark is None:
        _dark = QGuiApplication.palette().window().color().lightness() < 128
    return _dark


def colours(theme, accent=None, board=None):
    """All colours of a theme; without accent and board those that belong to it."""
    own = MATCH.get(theme, ('ink', 'slate'))
    d = dark(theme)
    a, b = ACCENTS.get(accent or own[0], ACCENTS['ink']), BOARDS.get(board or own[1], BOARDS['slate'])
    c = dict(LOOKS.get(theme) or (DARK if d else LIGHT))
    c.update(accent=a[3 if d else 1], soft=a[4 if d else 2], sq_l=b[1], sq_d=b[2], mark=b[3])
    glassy = len(c['surface']) == 9         # translucent
    for k, v in (('well', c['surface'] if glassy else c['bg']), ('pane', 'transparent' if theme.startswith('glass') else c['surface']), ('base', c['bg']), ('sep', c['bg']), ('pop', c['surface']), ('r', '4')):
        c.setdefault(k, v)
    c['fill'] = c['edge'] = c['accent']
    k = {'club': ('#45423e', '#524e49', '#1f1e1b')}.get(theme)
    c['face'], c['face_on'] = k[:2] if k else (blend(c['surface'], c['ink'], t).name(QColor.NameFormat.HexArgb) for t in (.08, .16))
    c['under'] = k[2] if k else QColor(blend(c['face'], '#000000', .28)).name(QColor.NameFormat.HexArgb)
    c['low'], c['fill_on'] = blend(c['accent'], '#000000', .38).name(), blend(c['accent'], '#ffffff', .1).name()
    if theme == 'club':                     # solid buttons that stand out from the page
        c['fill'], c['edge'] = QColor(c['accent']).darker(138).name(), QColor(c['accent']).darker(210).name()
        c['low'], c['fill_on'], c['on'] = c['edge'], c['accent'], '#ffffff'
    return c


def choose(theme='system', accent='ink', board='slate', scale=1.0, clear=80):
    global SCALE, THEME, CLEAR
    CLEAR = max(0, min(100, clear)) / 100
    T.clear()
    T.update(colours(theme, accent, board))
    SCALE, THEME = float(scale), theme


def match(store, theme):
    """Switch the theme. Special themes bring their own accent and board; going back restores the learner's choice."""
    old = store.get('theme')
    if theme in MATCH:
        if old not in MATCH:
            store.set('plain', [store.get('accent'), store.get('board')])
        pair = MATCH[theme]
    else:
        pair = (store.get('plain') or ('ink', 'slate')) if old in MATCH else (store.get('accent'), store.get('board'))
    for k, v in zip(('theme', 'accent', 'board'), (theme, *pair)):
        store.set(k, v)


def blend(a, b, t):
    """The colour between a and b, also of translucent ones."""
    a, b = QColor(a), QColor(b)
    return QColor(*(round(x + (y - x) * t) for x, y in zip(a.getRgb(), b.getRgb())))


def solid(c):
    """A colour for places that know no translucency."""
    c = QColor(c)
    return blend(T['bg'], c.name(), c.alphaF()).name()


def wallpaper(p, theme, r, c=None, alpha=1.0):
    """What lies under everything."""
    c = c or T
    grounds = {
        'glass': (('#d5e5fa', '#efe3f6'), ((.12, .1, .5, '#8fc6ff'), (.92, .16, .45, '#ffbfd8'), (.75, .95, .55, '#a3ead9'), (.2, .95, .45, '#c5b6ff'))),
        'glassdark': (('#10172b', '#1d1633'), ((.1, .08, .5, '#1f5fae'), (.95, .2, .45, '#83305f'), (.75, 1, .55, '#14655f'), (.15, 1, .45, '#4b379c'))),
        'linux': (('#191428', '#0f1119'), ((.95, .05, .6, '#3a2c63'), (.05, 1, .5, '#1d3347'))),
        'ocean': (('#0e2136', '#091422'), ((.9, .02, .55, '#14506a'), (.05, .95, .5, '#123a5c'))),
        'sunset': (('#2b1a3d', '#3b2038'), ((.88, .98, .6, '#74383f'), (.1, .02, .5, '#43306e')))}
    if theme not in grounds:
        p.fillRect(r, QColor(c['bg']))
        return
    ends, blobs = grounds[theme]

    def ink(x, a=1.0):
        q = QColor(x)
        q.setAlphaF(a)
        return q
    g = QLinearGradient(QPointF(r.left(), r.top()), QPointF(r.right(), r.bottom()))
    g.setColorAt(0, ink(ends[0], alpha)); g.setColorAt(1, ink(ends[1], alpha))
    p.fillRect(r, g)
    for x, y, size, col in blobs:
        g = QRadialGradient(QPointF(r.left() + x * r.width(), r.top() + y * r.height()), size * max(r.width(), r.height()))
        g.setColorAt(0, ink(col, .85 * alpha)); g.setColorAt(1, ink(col, 0))
        p.fillRect(r, g)


def palette():
    """For everything Qt draws itself, so that nothing keeps the colours of the desktop."""
    p, R = QPalette(), QPalette.ColorRole
    for r, k in ((R.Window, 'bg'), (R.Base, 'pop'), (R.AlternateBase, 'hover'), (R.Button, 'pop'), (R.ToolTipBase, 'pop'), (R.WindowText, 'ink'),
                 (R.Text, 'ink'), (R.ButtonText, 'ink'), (R.ToolTipText, 'ink'), (R.PlaceholderText, 'muted'), (R.Highlight, 'accent'), (R.HighlightedText, 'on'),
                 (R.Link, 'accent'), (R.LinkVisited, 'accent'), (R.Light, 'hover'), (R.Midlight, 'hover'), (R.Mid, 'line'), (R.Dark, 'muted')):
        p.setColor(r, QColor(T[k]))
    for r in (R.WindowText, R.Text, R.ButtonText):
        p.setColor(QPalette.ColorGroup.Disabled, r, QColor(T['muted']))
    return p


def pane():
    """The panes of the glass themes; the clearer the glass, the thinner they are."""
    light, k = THEME == 'glass', 1.15 - CLEAR
    a = lambda v: f'#{max(4, min(255, round(v * k))):02x}ffffff'
    return PANE % (dict(hi=a(200), lo=a(120), mid=a(150), rim='#d9ffffff', knob='#ccffffff') if light else dict(hi=a(64), lo=a(24), mid=a(38), rim='#4dffffff', knob='#40ffffff'))


def tint():
    """How much of its own colour the ground keeps in front of the desktop."""
    return 1 - CLEAR * (.96 if THEME == 'glass' else .88)


PANE = '''
#window, #nav { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 %(hi)s, stop:.45 %(lo)s, stop:1 %(mid)s); border: 1px solid %(rim)s; border-radius: 22px; }
#nav QPushButton { margin: 1px 10px; padding: 9px 12px; border: 1px solid transparent; border-radius: 13px; }
#nav QPushButton:checked { background: %(knob)s; border: 1px solid %(rim)s; }
QPushButton { border-color: %(rim)s; background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 %(knob)s, stop:1 %(lo)s); }
QTreeWidget, QListWidget, QTextBrowser, #card { border-color: %(rim)s; }
'''
SERIF = '''
QLabel[role="h1"], QLabel[role="h2"], QLabel[role="num"], #nav #home { font-family: "Georgia", "Noto Serif", "Liberation Serif", "DejaVu Serif", serif; }
'''
SOLID = '''
QLabel[role="h3"], QLabel[role="num"] { font-weight: 700; }
#nav QPushButton { font-weight: 600; font-size: 15px; padding: 10px 18px; color: %(ink)s; border-radius: 0; }
#nav QPushButton:checked { background: %(hover)s; font-weight: 700; }
QPushButton { border: 1px solid transparent; border-radius: 7px; font-weight: 600; padding: 7px 14px 10px; background: KEY(%(face)s,%(under)s); }
QPushButton:hover { background: KEY(%(face_on)s,%(under)s); }
QPushButton:focus { border-color: %(accent)s; }
QPushButton:pressed { background: %(face)s; padding-top: 9px; padding-bottom: 8px; }
QPushButton:disabled { background: %(hover)s; color: %(muted)s; }
QPushButton[role="primary"] { background: KEY(%(fill)s,%(low)s); border-color: transparent; font-weight: 700; padding: 9px 20px 12px; }
QPushButton[role="primary"]:hover { background: KEY(%(fill_on)s,%(low)s); }
QPushButton[role="primary"]:focus { border-color: %(ink)s; }
QPushButton[role="primary"]:pressed { background: %(fill)s; padding-top: 11px; padding-bottom: 10px; }
QPushButton[role="primary"]:disabled { background: %(hover)s; color: %(muted)s; border-color: transparent; }
#deck QPushButton[role="primary"] { padding-top: 11px; padding-bottom: 15px; }
#deck QPushButton[role="primary"]:pressed { padding-top: 14px; padding-bottom: 12px; }
QPushButton[role="chip"] { padding: 4px 13px 7px; font-weight: 500; }
QPushButton[role="chip"]:checked { background: KEY(%(fill)s,%(low)s); color: %(on)s; border-color: transparent; font-weight: 600; }
QPushButton[role="chip"]:checked:focus { border-color: %(ink)s; }
QPushButton[role="step"] { padding: 0 0 2px; }
QPushButton[role="tab"] { background: transparent; border: none; border-bottom: 2px solid transparent; border-radius: 0; padding: 7px 4px; color: %(muted)s; }
QPushButton[role="tab"]:checked { color: %(ink)s; }
QPushButton[role="tab"]:focus { color: %(accent)s; }
QPushButton[role="link"] { background: transparent; border: none; border-radius: 0; padding: 2px 0; color: %(accent)s; }
'''
EXTRA = {
    'linux': '''
* { font-family: "JetBrains Mono", "Fira Code", "Hack", "DejaVu Sans Mono", "Liberation Mono", monospace; }
QWidget { font-size: 13px; }
QLabel[role="h1"] { font-size: 21px; } QLabel[role="h2"] { font-size: 15px; } QLabel[role="num"] { font-size: 21px; }
#panel { background: #14121c; }
#panel QPushButton { background: transparent; border: none; border-radius: 0; padding: 4px 10px; color: %(muted)s; }
#panel QPushButton:hover { background: %(hover)s; }
#panel QPushButton:checked { background: %(accent)s; color: %(on)s; font-weight: 600; }
#window { background: %(bg)s; border: 2px solid %(accent)s; }
#nav { background: %(bg)s; border: 2px solid %(line)s; }
#titlebar { background: %(surface)s; color: %(muted)s; padding: 4px 10px; border-bottom: 1px solid %(line)s; font-size: 12px; }
#nav QPushButton { padding: 7px 14px; }
#nav QPushButton:checked { color: %(accent)s; }
''',
    'parchment': SERIF, 'walnut': SERIF,
    'blossom': '''
#nav QPushButton:checked { background: %(soft)s; }
''',
    'ocean': '''
#nav QPushButton:checked { background: %(soft)s; }
''',
    'terminal': '''
* { font-family: "JetBrains Mono", "Fira Code", "Hack", "DejaVu Sans Mono", "Liberation Mono", "Consolas", monospace; }
QWidget { font-size: 13px; }
QLabel[role="h1"] { font-size: 21px; } QLabel[role="h2"] { font-size: 15px; } QLabel[role="num"] { font-size: 21px; }
#nav QPushButton:checked { color: %(accent)s; }
QPushButton { background: transparent; border-color: %(muted)s; }
''',
    'club': '''
#nav { border: none; }
''',
}


def key(m):
    """A solid button: its lower edge is part of the background, so it follows the round corners."""
    return f'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {m[1]}, stop:.91 {m[1]}, stop:.915 {m[2]}, stop:1 {m[2]})'


def sheet():
    icons = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons').replace(os.sep, '/')
    return re.sub(r'font-size: (\d+)px', lambda m: f'font-size: {round(int(m[1]) * SCALE)}px', ('''
* { outline: none; }
QWidget { background: %(base)s; color: %(ink)s; font-size: 14px; }
QMainWindow { background: transparent; }
QDialog { background: %(bg)s; }
QMenu { background: %(pop)s; border: 1px solid %(line)s; }
QLabel { background: transparent; }
QLabel[role="h1"] { font-size: 26px; font-weight: 800; }
QLabel[role="h2"] { font-size: 17px; font-weight: 700; }
QLabel[role="h3"] { font-size: 14px; font-weight: 600; }
QLabel[role="muted"] { color: %(muted)s; }
QLabel[role="good"] { color: %(good)s; font-weight: 600; }
QLabel[role="bad"] { color: %(bad)s; font-weight: 600; }
QLabel[role="run"] { background: #f2c14e; color: #2b2008; border-radius: 9px; padding: 2px 9px; font-size: 12px; font-weight: 600; }
QLabel[role="num"] { font-size: 25px; font-weight: 600; }
#nav { background: %(surface)s; border-right: 1px solid %(line)s; }
#nav QLabel { background: transparent; }
#nav QLabel[role="group"] { color: %(muted)s; font-size: 12px; font-weight: 600; padding: 12px 18px 4px 20px; }
#sheet { background: transparent; border: none; }
QLabel[role="win"] { font-size: 30px; font-weight: 700; }
#nav QPushButton { text-align: left; padding: 9px 18px; border: none; border-left: 3px solid transparent; border-radius: 0; background: transparent; font-weight: 400; }
#nav QPushButton:hover { background: %(hover)s; }
#nav QPushButton:focus { background: %(hover)s; }
#nav #home { font-size: 17px; font-weight: 700; padding-top: 10px; padding-bottom: 10px; }
#nav QPushButton:checked { background: %(hover)s; font-weight: 600; }
QPushButton { background: %(surface)s; border: 1px solid %(line)s; border-radius: %(r)spx; padding: 7px 14px; }
QPushButton:hover { background: %(hover)s; }
QPushButton:pressed { background: %(line)s; }
QPushButton:focus { border-color: %(accent)s; }
QPushButton:disabled { color: %(muted)s; background: %(base)s; }
QPushButton[role="primary"] { background: %(fill)s; color: %(on)s; border-color: %(edge)s; font-weight: 600; }
QPushButton[role="primary"]:focus { border-color: %(ink)s; }
QPushButton[role="primary"]:disabled { background: %(line)s; color: %(muted)s; border-color: %(line)s; }
QPushButton[role="tab"] { border: none; border-bottom: 2px solid transparent; border-radius: 0; background: transparent; padding: 7px 4px; margin-right: 16px; color: %(muted)s; }
QPushButton[role="tab"]:checked { color: %(ink)s; font-weight: 600; }
QPushButton[role="tab"]:focus { color: %(accent)s; }
QPushButton[role="step"] { padding: 0; min-width: 28px; max-width: 28px; min-height: 26px; max-height: 26px; font-size: 16px; }
QPushButton[role="chip"] { padding: 5px 13px; font-weight: 400; }
#said QPushButton[role="ask"] { background: transparent; color: %(accent)s; border: 1px solid %(accent)s; border-radius: 13px; padding: 4px 11px; font-weight: 500; }
#said QPushButton[role="ask"]:hover, #said QPushButton[role="ask"]:focus { background: %(accent)s; color: %(on)s; }
QPushButton[role="chip"]:checked { background: %(fill)s; color: %(on)s; border-color: %(edge)s; font-weight: 600; }
QPushButton[role="link"] { border: none; background: transparent; color: %(accent)s; padding: 2px 0; text-align: left; }
QPushButton[role="link"]:hover, QPushButton[role="link"]:focus { text-decoration: underline; }
QLineEdit { background: %(surface)s; border: 1px solid %(line)s; border-radius: %(r)spx; padding: 7px 9px; selection-background-color: %(accent)s; selection-color: %(on)s; }
QLineEdit:focus { border-color: %(accent)s; }
QComboBox, QSpinBox { background: %(surface)s; border: 1px solid %(line)s; border-radius: %(r)spx; padding: 6px 9px; selection-background-color: %(accent)s; selection-color: %(on)s; }
QComboBox:hover { background: %(hover)s; }
QComboBox:focus, QSpinBox:focus { border-color: %(accent)s; }
QComboBox::drop-down { border: none; width: 28px; }
QComboBox::down-arrow { image: url("%(icons)s/down.svg"); width: 16px; height: 16px; }
QSpinBox { padding-right: 28px; }
QSpinBox::up-button, QSpinBox::down-button { subcontrol-origin: border; border: none; background: transparent; width: 26px; }
QSpinBox::up-button { subcontrol-position: top right; margin-top: 2px; }
QSpinBox::down-button { subcontrol-position: bottom right; margin-bottom: 2px; }
QSpinBox::up-button:hover, QSpinBox::down-button:hover { background: %(hover)s; }
QSpinBox::up-arrow { image: url("%(icons)s/up.svg"); width: 14px; height: 14px; }
QSpinBox::down-arrow { image: url("%(icons)s/down.svg"); width: 14px; height: 14px; }
QComboBox QAbstractItemView { background: %(pop)s; border: 1px solid %(line)s; selection-background-color: %(soft)s; selection-color: %(ink)s; }
QTreeWidget, QListWidget, QTextBrowser { background: %(surface)s; border: 1px solid %(line)s; border-radius: %(r)spx; }
QTreeWidget::item, QListWidget::item { padding: 6px 4px; border-bottom: 1px solid %(sep)s; }
QTreeWidget::item:hover, QListWidget::item:hover { background: %(hover)s; }
QTreeWidget::item:selected, QListWidget::item:selected { background: %(soft)s; color: %(ink)s; }
QListWidget#picker { background: transparent; border: none; }
QListWidget#picker::item { border: 2px solid transparent; border-radius: %(r)spx; padding: 4px; }
QListWidget#picker::item:selected { border-color: %(accent)s; background: %(soft)s; }
QHeaderView { background: transparent; }
QHeaderView::section { background: transparent; color: %(muted)s; border: none; border-bottom: 1px solid %(line)s; padding: 6px 4px; }
QTextBrowser { padding: 6px; }
QScrollArea { border: none; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 0; }
QScrollBar::handle:vertical { background: %(line)s; border-radius: 5px; min-height: 30px; }
QScrollBar:horizontal { background: transparent; height: 10px; }
QScrollBar::handle:horizontal { background: %(line)s; border-radius: 5px; min-width: 30px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QSlider { background: transparent; min-height: 22px; }
QSlider::groove:horizontal { height: 4px; background: %(line)s; border-radius: 2px; }
QSlider::handle:horizontal { width: 16px; height: 16px; margin: -6px 0; border-radius: 8px; background: %(accent)s; }
QCheckBox { spacing: 8px; background: transparent; }
QCheckBox::indicator { width: 16px; height: 16px; border: 1px solid %(muted)s; border-radius: 3px; background: %(surface)s; }
QCheckBox::indicator:hover, QCheckBox:focus::indicator { border-color: %(accent)s; }
QCheckBox::indicator:checked { background: %(accent)s; border-color: %(accent)s; image: url("%(icons)s/check-%(tick)s.svg"); }
QCheckBox:focus::indicator:checked { border-color: %(ink)s; }
QToolTip { background: %(pop)s; color: %(ink)s; border: 1px solid %(line)s; padding: 4px; }
#rule { background: %(line)s; }
#bubble { background: transparent; border: none; }
#bubble QWidget { background: transparent; }
#card { background: %(surface)s; border: 1px solid %(line)s; border-radius: %(card)spx; }
#plain, #said { background: transparent; }
#pane { background: %(pane)s; border: 1px solid %(line)s; border-radius: 10px; }
#deck { background: %(well)s; border: none; border-top: 1px solid %(line)s; border-bottom-left-radius: 9px; border-bottom-right-radius: 9px; }
#deck QPushButton { padding-left: 6px; padding-right: 6px; }
#deck QPushButton[role="primary"] { font-size: 18px; font-weight: 800; padding-top: 11px; padding-bottom: 14px; }
#panel, #titlebar { background: transparent; }
''' + (pane() if THEME.startswith('glass') else re.sub(r'KEY\((%\(\w+\)s),(%\(\w+\)s)\)', key, ('' if THEME in ('linux', 'terminal') else SOLID) + EXTRA.get(THEME, '')))) % dict(T, icons=icons, tick='light' if T['on'] == '#ffffff' else 'dark', card=max(4, round(int(T['r']) * 1.4))))
