# Licences and sources

Ouverture is free software under the GNU General Public License, version 3 or later (`GPL-3.0.txt`).
Source code: https://github.com/espeonbeep/ouverture

The full text of every licence named here is in this folder.

## Software

| Part | Author | Licence |
|---|---|---|
| python-chess (`ouverture/vendor/chess`) | Niklas Fiekas | GPL-3.0-or-later |
| Stockfish, run as a separate program | the Stockfish developers, https://github.com/official-stockfish/Stockfish | GPL-3.0 |
| Stockfish.js (website only) | Chess.com, LLC, Nathan Rugg and the Stockfish developers, source: https://github.com/nmrugg/stockfish.js | GPL-3.0 |
| Schibsted Grotesk (website only) | The Schibsted-Grotesk Project Authors | SIL Open Font License 1.1, see `fonts/LICENSE.txt` of the website |

The Windows installer also contains these unchanged parts:

| Part | Author | Licence |
|---|---|---|
| Python | Python Software Foundation, https://www.python.org | PSF License, `python/LICENSE.txt` in the program folder |
| PyQt6 | Riverbank Computing, source: https://pypi.org/project/PyQt6/#files | GPL-3.0 |
| PyQt6-sip | Riverbank Computing, source: https://pypi.org/project/PyQt6-sip/#files | BSD-2-Clause, in `python/Lib/site-packages/pyqt6_sip-*.dist-info` |
| Qt 6 | The Qt Company, source: https://download.qt.io/archive/qt/ | LGPL-3.0, in `python/Lib/site-packages/PyQt6_Qt6-*.dist-info` |

## Data

| Source | Used for | Licence |
|---|---|---|
| Lichess broadcasts, https://database.lichess.org/#broadcasts | statistics of the master games, games to replay | CC BY-SA 4.0 |
| Wikibooks, Chess Opening Theory, https://en.wikibooks.org/wiki/Chess_Opening_Theory, by its contributors | notes in the explorer | CC BY-SA 4.0 |
| Lichess games and puzzles, https://database.lichess.org | statistics of club players, levels, puzzles | CC0 1.0 |
| Project Gutenberg, https://www.gutenberg.org: The Blue Book of Chess (#16377), Edward Lasker, Chess Strategy (#5614) and Chess and Checkers (#4913), J. R. Capablanca, Chess Fundamentals (#33870) | historical games: moves, players, results | public domain in the USA; only the moves and facts were taken, no text |
| Own selection of famous games and of the decided games of world championship matches, `tools/historic/famous.txt`; the moves were looked up in https://github.com/Dragjon/chessdatabase (MIT, from PGN Mentor) and https://github.com/pychess/pychess (GPL-3.0-or-later) | historical games: moves, players, results | the moves of a game are facts and free to use; no comments were taken |
| lichess-org/chess-openings, https://github.com/lichess-org/chess-openings | names and ECO codes | CC0 1.0 |
| eco.json, https://github.com/JeffML/eco.json | more named variations | MIT, Copyright (c) 2017 Ömür Yanıkoğlu, `MIT-eco.json.txt` |

What was changed: from the broadcasts, games of strong players were counted move by move, and a selection was stored
without clock times and comments. The Wikibooks pages were shortened and stripped of their formatting; each note links to its page.
The games, the statistics made from the broadcasts and the notes may be passed on under CC BY-SA 4.0.

## Pictures and sounds

Piece sets: see `ouverture/pieces/LICENSES.md` (on the website `pieces/LICENSES.md`).
The coach and the sounds were made for Ouverture with the scripts in `tools/` and are under GPL-3.0-or-later.
The logo uses the outline of the knight by Colin M. L. Burnett (GPL-2.0-or-later) on a new background.

Ouverture has no connection to Lichess, chess.com, Wikibooks or the players and events named in the games.
