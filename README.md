# Ouverture

A chess trainer for Linux, Windows, iPhone and iPad. You learn openings in short lessons, train the middlegame and the endgame, and a coach tells you why every move is played.
It works offline and needs no account.

> **Note:** This app has a new name. An older installation updates itself, and your progress and settings stay.

## Install

### Gentoo

As root (`su`):

```bash
wget -qO- https://raw.githubusercontent.com/espeonbeep/ouverture/dist/install-gentoo.sh | bash
```

This adds Ouverture's package server for `emerge --getbinpkg` and installs ready-made packages, about 90 MB. Qt, PyQt6 and Stockfish come from Gentoo's own server.
An installation from before the new name is replaced.
It writes `/etc/portage/binrepos.conf/ouverture.conf` and, if PyQt6 is missing, its USE flags to `/etc/portage/package.use/ouverture`.

### Arch Linux

```bash
mkdir -p ouverture && cd ouverture && curl -LO https://raw.githubusercontent.com/espeonbeep/ouverture/dist/PKGBUILD && makepkg -si
```

Stockfish is in the AUR (`yay -S stockfish`).

### Windows 10 and 11

Download [OuvertureSetup.exe](https://raw.githubusercontent.com/espeonbeep/ouverture/dist/OuvertureSetup.exe) (36 MB) and open it. It needs no administrator and brings everything along; Stockfish is fetched from its project page at the first start (65 MB).
The installer is not signed, so Windows may warn about an unknown publisher: “More info”, then “Run anyway”.

### iPhone and iPad

[Ouverture.ipa](https://raw.githubusercontent.com/espeonbeep/ouverture/ios/Ouverture.ipa) runs on iOS 15.4 and newer and works offline. It is not in the App Store and not signed, so a computer signs it with your own Apple ID (a free one will do):

1. Install [iLoader](https://github.com/nab138/iloader) on the computer (Linux, Windows or macOS; Linux also needs `usbmuxd`) and connect the iPhone with a cable.
2. In iLoader, sign in and install SideStore on the iPhone. If the iPhone refuses to open it, trust your Apple ID under Settings, General, VPN & Device Management, and switch on Developer Mode under Settings, Privacy & Security (iOS 16 and newer).
3. In SideStore, add the source `https://raw.githubusercontent.com/espeonbeep/ouverture/ios/altstore.json` and install Ouverture. New versions appear there as updates.

With a free Apple ID an app runs for seven days, then SideStore has to refresh it. Your progress stays.
To build it yourself on a Mac: `brew install xcodegen`, then `cd ios && xcodegen && open Ouverture.xcodeproj`.

### Ubuntu, Debian, Mint, Fedora, openSUSE and others

As your normal user:

```bash
curl -fsSL https://raw.githubusercontent.com/espeonbeep/ouverture/dist/install-linux.sh | bash
```

PyQt6 and Stockfish come from your distribution if it has them (this asks for the administrator password), otherwise from PyPI and the Stockfish project. Ouverture goes to `~/.local`. It needs Python 3.11 or newer.
Remove it with the same command and `bash -s remove` at the end; your progress stays.

### Updates

The app looks for a new version when it starts and every six hours. It downloads it in the background, checks it and offers a restart.
Switch this off under Settings, Engine and data. On Gentoo the system package can be updated as well:

```bash
emerge --getbinpkg --update games-board/ouverture
```

### Without installing

With PyQt6 (including QtSvg) on the system this is enough:

```bash
./ouverture.sh
```

## What is in it

- **Openings**: 219 courses for White and Black, among them many gambits and 79 historical openings that are rarely played today, found by name, moves or ECO code, filtered by color, first move or the opening you want to meet, with ideas, plans, traps, book tips and videos.
- **Guided courses**: every course is a way through its variations, ordered by what the opponent plays, each with its position and your progress. The coach introduces a variation, tells you where the opponent leaves the line you know, and shows only the moves that are new.
  The tour plays the first moves of all variations one after the other.
  Missed moves come back at the end of a lesson and are repeated at growing intervals.
- **A level for everything**: every course, every line and all 12,323 named variations carry a level: Beginner, Intermediate, Advanced or Master.
  Ouverture offers what suits your level first and greys out the rest.
- **Coach**: explains the idea of a move, the principle behind it, what goes wrong with a mistake, what was better, and the plan.
  Its 28 principles can be opened from any comment, each with an example you play yourself, move by move, with the reason for each move.
- **The board first**: it takes the full height of the window, with one panel beside it for the coach, the moves and the buttons. In a game you see what each side has captured and who is ahead. Click any move in the list to go back to it.
- **Move ratings**: Brilliant, Great, Best, Excellent, Good, Book, Forced, Inaccuracy, Miss, Mistake, Blunder.
- **Puzzles**: 60,000 puzzles by theme (tactics, checkmates, endgames) that get harder as you improve.
- **Middlegame**: 16 typical structures against the engine, guess the master's move, with hints that mark the piece, then show the move.
- **Endgame**: 27 theoretical positions to win or hold.
- **Explorer**: how often masters and Lichess players choose a move, whether it was played in historical games, how it scores, and its evaluation. Any position can become a course.
- **Games**: replay 18,553 master games of today from the Lichess broadcasts and 662 historical games from 1475 to 2020, among them the decided games of the world championship matches, fetch your own from Lichess or chess.com and see where you leave theory.
- **Your own books**: import a PGN with variations and comments and train it like a course.

After a game a closing screen shows the result, your accuracy and your best move.

On a computer with little power the app does less by itself: no blur, fewer animations, one core for Stockfish. You can also choose this under **Settings**, Look, Performance.

Under **Settings** you can change the theme (system, light, dark, black, liquid glass, dark glass, Linux desktop, chess site, parchment, blossom, ocean, forest, walnut, sunset, terminal), accent color, 12 piece sets, 17 boards, text size, notation,
animation speed, sounds (wood, felt, stone, marimba, piano, hand drum, glass, arcade, off), volume, how clear the glass themes are, and how much the coach says.

Keys: arrows step through moves, `F` flips the board, Space continues, `Esc` goes back, `Ctrl+1` to `Ctrl+9` switch pages, `Ctrl` with `+` or `-` changes the size of the board.

## How moves are rated

Stockfish scores are turned into expected points. What counts is how much of that a move costs:
only the engine's first choice is Best. Up to 2 % is Excellent, 5 % Good, 10 % Inaccuracy, 20 % Mistake, above that Blunder.
Great is the only good move, Brilliant a sound sacrifice. The thresholds follow the model chess.com has published.
Its exact rules are not public, so single verdicts can differ.

## How levels are set

Each opening has a base level set by hand: how much theory it needs, how sharp it is, and how much a slip costs.
Within an opening, 554,875 Lichess games of all ratings show how common a line is and who plays it. Rare and deep lines move up.
Take the levels as a guide, not a rule.

## Data

| Source | Used for | License |
|---|---|---|
| lichess-org/chess-openings | names and ECO codes | CC0 |
| eco.json | more named variations | MIT |
| Lichess broadcasts | statistics of the master games, games to replay | CC BY-SA 4.0 |
| database.lichess.org | statistics, levels, puzzles | CC0 |
| Wikibooks, Chess Opening Theory | notes in the explorer | CC BY-SA 4.0 |
| Project Gutenberg: old chess books | historical games | public domain |
| lichess-org/lila | piece sets | see `ouverture/pieces/LICENSES.md` |

All authors, sources and full licence texts are in [ouverture/licenses](ouverture/licenses/README.md).

Books and videos are recommendations. No text from copyrighted books is included. The sounds were made for this app with `tools/make_sounds.py`.

To rebuild the database, run the scripts in `tools/` in this order: `scan_games`, `build_book`, `add_games`, `scan_lichess`,
`fetch_wikibooks`, `add_sources`, `eval_book`, `deepen`, `extend`, `scan_elo`, `build_levels`, `finish`, `add_historic` (its games come from `read_old_books`). `swap_games` exchanges only the master games of a finished book. `build_puzzles` stands on its own.

Tests:

```bash
python3 -m unittest discover tests
```

Your progress: `~/.local/share/ouverture/user.sqlite`

License: GPL-3.0-or-later. Contains python-chess (GPL-3.0-or-later).

## Website

`web/` is the same trainer as a static website. It has no server part, so any web space will do. To run it locally:

```bash
python3 -m http.server -d web 8000
```

Then open http://localhost:8000. Stockfish runs in the browser as WebAssembly. Progress stays in the browser; Settings, Engine and data has a backup text for moving it.
`python3 tools/build_web.py <unpacked npm package stockfish>` exports the data from the desktop app again. The website is GPL-3.0-or-later like the app. The font Schibsted Grotesk is under the OFL (`web/fonts/LICENSE.txt`).

## Release a new version

`tools/release.sh VERSION CHANNEL_URL HOME_URL OUTPUT_DIR GENTOO_ROOT` runs the tests and builds everything users download.
The content of `OUTPUT_DIR` goes to the branch `dist`, which holds only the newest release. As soon as `latest.json` is there, every installed app fetches the new version.
`GENTOO_ROOT` is an unpacked `stage3-amd64-desktop-openrc` with the package tree in `var/db/repos/gentoo`; run the script as root.
