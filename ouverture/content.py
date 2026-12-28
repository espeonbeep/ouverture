"""Opening courses: ideas, plans, pitfalls, reading tips and videos, all in our own words.

Fields: id, level, group, title, side (w/b), starting position (SAN), idea, plans, watch out, books, videos,
via (key moves from the starting position on, which a course teaches even if another move is more popular).
The lines themselves come from book.sqlite. Books are reading tips; their text is not included.
"""
import chess

Y = 'https://www.youtube.com/watch?v='
P = 'https://www.youtube.com/playlist?list='

FREE_BOOKS = [
    ('Wikibooks: Chess Opening Theory (built into the explorer)', 'https://en.wikibooks.org/wiki/Chess_Opening_Theory'),
    ('J. R. Capablanca: Chess Fundamentals (1921)', 'https://www.gutenberg.org/ebooks/33870'),
    ('Edward Lasker: Chess Strategy (1915)', 'https://www.gutenberg.org/ebooks/5614'),
    ('The Blue Book of Chess (after Staunton)', 'https://www.gutenberg.org/ebooks/16377'),
]
GENERAL_BOOKS = [
    'Paul van der Sterren: Fundamental Chess Openings (2009)',
    'John Watson: Mastering the Chess Openings, volumes 1–4 (2006–2010)',
    'Reuben Fine: The Ideas Behind the Chess Openings (1943)',
    'John Emms: Discovering Chess Openings (2006)',
    'Nick de Firmian: Modern Chess Openings, 15th edition (2008)',
]
E4, E4B, D4, D4B, FL = GROUPS = ['White: 1.e4', 'Black against 1.e4', 'White: 1.d4', 'Black against 1.d4', 'Flank openings']
COURSES = []


def c(id, level, group, title, side, line, idea, plans, watch, books=(), videos=(), via=(), after=None):
    at = next(i for i, x in enumerate(COURSES) if x['id'] == after) + 1 if after else len(COURSES)
    COURSES.insert(at, dict(id=id, level=level, group=group, title=title, side=side, line=line, idea=idea, plans=plans, watch=watch,
                            books=list(books), videos=list(videos), via=list(via)))


c('italian', 400, E4, 'Italian Game', 'w', 'e4 e5 Nf3 Nc6 Bc4',
  'The bishop aims at f7, the weakest square in Black’s camp. White develops fast and prepares d4 with c3.',
  ['Quiet: c3, d3, O-O, Nbd2–f1–g3, d4 later', 'Sharp: c3 and d4 at once to open the center', 'Space on the queenside with a4 or b4'],
  'After 3…Nf6 4.Ng5 d5 5.exd5, the capture 5…Nxd5 is risky because of 6.Nxf7. Black does better with 5…Na5.',
  ['Jan Pinski: Italian Game and Evans Gambit (2005)'],
  [('Italian Game – Key Ideas, Main Lines', Y + '0g0mrGTGe-E'), ('Secrets of the Giuoco Piano', Y + 'kfNRpQogV5Q'), ('Italian Game (playlist)', P + 'PL9plvGjsxRk9Dhq0bBuVqdNRuVIG1sOAz')])
c('ruy', 1200, E4, 'Ruy Lopez', 'w', 'e4 e5 Nf3 Nc6 Bb5',
  'White presses the c6 knight that guards e5. It rarely wins a pawn at once, but the pressure lasts all game.',
  ['c3 and d4 with a strong pawn center', 'The knight tour Nbd2–f1–g3 towards the king', 'The a4 lever against the pawns on a6 and b5'],
  '4.Bxc6 dxc6 5.Nxe5 does not win a pawn: 5…Qd4 gets it back.',
  ['S. Johnsen, L. Johannessen: The Ruy Lopez – A Guide for Black (2007)'],
  [('The Ruy Lopez explained by GM Nils Grandelius', Y + 'tN5QElOOjfw'), ('Grandmaster Explains the Ruy Lopez', Y + 'wNtT5YvdESU'), ('How to Play the Spanish', Y + 'obBbD1zgrrk')])
c('scotch', 800, E4, 'Scotch Game', 'w', 'e4 e5 Nf3 Nc6 d4',
  'White opens the center right away. The pieces come out quickly and much of Black’s theory never appears.',
  ['Mieses: Nxc6 and e5, gaining space', 'Be3 and c3 against …Bc5', 'Scotch Gambit with Bc4'],
  'The queen on d4 is easily attacked. Develop first, move her later.',
  ['Vladimir Barsky: The Scotch Game for White (2009)'],
  [('The Scotch Game – Chess Openings Explained', Y + 'Y-c3WDEIQvw'), ('How to Play the Scotch Game', Y + '5WrAZ5B5pm8')])
c('vienna', 800, E4, 'Vienna Game', 'w', 'e4 e5 Nc3',
  'The knight covers e4 and the f-pawn stays free. White can play f4 as in the King’s Gambit, but better prepared.',
  ['Bc4 and d3 with a calm set-up, the main line of this course', 'g3 and Bg2 for a positional game', 'f4 against …Nf6: see the course Vienna Gambit'],
  'After 2…Nf6 3.f4, taking with 3…exf4? is bad because of 4.e5. The right move is 3…d5!',
  ['Gary Lane: The Vienna Game (2000)'],
  [('The Vienna Game', Y + '6QQ5sw-SgNw'), ('The Vienna Game Opening (GM Gustafsson)', Y + 'Y0Rw1FPCp98')])
c('kg', 1000, E4, 'King’s Gambit', 'w', 'e4 e5 f4',
  'White gives the f-pawn for the center and the open f-file. The white king gets a little draughty too.',
  ['Nf3 stops …Qh4+', 'Bc4 and O-O with pressure on f7', 'd4 and Bxf4 to win the pawn back'],
  'Without 3.Nf3 Black has 3…Qh4+. After 4.Kf1 White needs to know what they are doing.',
  ['John Shaw: The King’s Gambit (2013)'],
  [('Chess Openings Explained: the King’s Gambit', Y + 'Qm4W2Xymn4Q'), ('Learn the King’s Gambit', Y + 'qQMNs1Zu3QU')])
c('fourkn', 600, E4, 'Four Knights Game', 'w', 'e4 e5 Nf3 Nc6 Nc3 Nf6',
  'Both sides bring out the knights first. Solid and easy to learn, with a few venomous side lines.',
  ['Spanish: Bb5', 'Scotch: d4', 'Quiet: g3 and Bg2'],
  'After 4.Bc4? Black has the strong 4…Nxe4!, because 5.Nxe4 d5 wins the piece back.',
  [],
  [('Four Knights Game – Chess Openings Explained', Y + '432VtltHVaA')])
c('bishop', 700, E4, 'Bishop’s Opening', 'w', 'e4 e5 Bc4',
  'White develops the bishop before the knight and so avoids the Petrov. It often turns into an Italian.',
  ['d3, Nf3 and c3, reaching the Giuoco Pianissimo', 'f4 at the right moment'],
  'The Scholar’s Mate with Qh5 only works against careless opponents.',
  [],
  [('Bishop’s Opening Explained in 15 Minutes', Y + 'CmZKgWY--L8')])
c('centre', 800, E4, 'Center Game', 'w', 'e4 e5 d4 exd4',
  'White opens the center at once and takes back with the queen. She goes to e3, and White castles long.',
  ['Qxd4, Qe3, Nc3, Bd2 and O-O-O', 'A pawn storm on the kingside', 'For the gambit 3.c3 see the course Danish Gambit'],
  'The queen comes out early. Black develops with …Nc6 and gains time.',
  [],
  [], via=['Qxd4'])
c('ponziani', 1000, E4, 'Ponziani Opening', 'w', 'e4 e5 Nf3 Nc6 c3',
  'White prepares d4 directly. The price is that the b1 knight loses its best square.',
  ['d4 and d5, gaining space', 'Qa4 against …d5'],
  'With 3…d5 or 3…Nf6 Black is equal.',
  [],
  [('A Beginner Lesson in the Ponziani Opening (Eric Rosen)', Y + 'tqZLFyZbfDk')])
c('opensic', 1400, E4, 'Against the Sicilian: Open lines', 'w', 'e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3',
  'White trades a center pawn for the c-pawn and gets a lead in development and an attack.',
  ['English Attack: Be3, f3, Qd2, O-O-O, g4', 'Bg5 and f4 with direct pressure', 'Quiet: Be2 and O-O'],
  'Tempo counts. With castling on opposite sides, the slower player gets mated first.',
  ['John Nunn, Joe Gallagher: Beating the Sicilian 3 (1995)'],
  [('Najdorf with the Classical Variation', Y + '80vDy7-KDUU'), ('Sicilian Defense: ALL Variations in 15 Minutes', Y + '2miolLK8DiI')])
c('alapin', 1000, E4, 'Against the Sicilian: Alapin (2.c3)', 'w', 'e4 c5 c3',
  'White wants a full center with d4. This saves a great deal of theory.',
  ['d4, and after …cxd4 recapture with cxd4', 'Play with or against the isolated d-pawn'],
  'After 2…d5 3.exd5 Qxd5 White cannot hit the queen with Nc3: the square is taken by a pawn.',
  ['Evgeny Sveshnikov: The Complete c3 Sicilian (2010)'],
  [('The Alapin – Sicilian Defense Theory (Hanging Pawns)', Y + 'VGP0qWscORM')])
c('closedsic', 1000, E4, 'Against the Sicilian: Closed', 'w', 'e4 c5 Nc3',
  'White keeps the center closed, puts the bishop on g2 and prepares a slow attack on the king.',
  ['g3, Bg2, d3 and Be3', 'f4 and Nf3, then f5 or g4', 'Qd2 and Bh6 to trade the bishop on g7'],
  'Black is quick on the queenside with …b5–b4.',
  [],
  [], via=['Nc6 g3', 'd6 g3', 'e6 g3', 'g6 g3', 'a6 g3'])
c('grandprix', 1000, E4, 'Against the Sicilian: Grand Prix Attack', 'w', 'e4 c5 Nc3',
  'White plays f4 early and aims everything at the black king. The plan is easy to remember and dangerous at club level.',
  ['f4, Nf3 and Bb5 or Bc4', 'O-O, d3, Qe1–h4', 'f5 to open lines, even as a pawn sacrifice'],
  'Against …e6 the bishop on c4 runs into …d5. Then Bb5 is the better square.',
  [],
  [('How to Win with the Grand Prix Attack', Y + 'o3NPgdOSGck'), ('How to Play the Grand Prix Attack (Eric Rosen)', Y + 'lj930-Mz7tc')],
  via=['Nc6 f4', 'd6 f4', 'e6 f4', 'g6 f4', 'a6 f4'])
c('morra', 1200, E4, 'Against the Sicilian: Smith-Morra Gambit', 'w', 'e4 c5 d4 cxd4 c3',
  'White gives a pawn for two open files and fast development.',
  ['Nxc3, Nf3, Bc4, O-O, Qe2, Rd1', 'Pressure on the c- and d-files, sacrifices on e6 or d5'],
  'Black can decline with 3…Nf6 or 3…d5 and steer into Alapin positions.',
  [],
  [('Smith-Morra Gambit: Interesting Ideas & Plans', Y + 'YY2SiQkvbAE')])
c('vfrench', 1000, E4, 'Against the French', 'w', 'e4 e6 d4 d5',
  'White has more space. The key decision comes on move three: Nc3, Nd2, e5 or the exchange.',
  ['e5 with the chain d4–e5 and play on the kingside', 'Nc3 with a sharp fight', 'Nd2 to avoid the pin with …Bb4'],
  'A bishop on d3 must not cut the queen off from d4: …Qb6 and …cxd4 may win a pawn.',
  [],
  [('Secret Weapon for White Against the French', Y + 'xd5rR7tCEuI')])
c('vcaro', 1000, E4, 'Against the Caro-Kann', 'w', 'e4 c6 d4 d5',
  'Black is solid but passive. White uses the extra space or opens the game with c4.',
  ['Advance: e5, Nf3, Be2, O-O', 'Panov: exd5 cxd5 c4', 'Main line: Nc3 dxe4 Nxe4'],
  'In the Advance the bishop on f5 stands well. Challenge it with h4, or with Nf3 and Be2.',
  [],
  [('Two Knights Variation Against the Caro-Kann', Y + '9E9eDY1jNOs')])

c('e5black', 400, E4B, 'Open Games: 1…e5', 'b', 'e4 e5',
  'Black claims an equal share of the center. Classical, instructive and sound at every level.',
  ['…Nc6, …Nf6, …Bc5 or …Be7, castle short', 'The …d5 break usually solves Black’s problems'],
  'Against 2.Qh5 stay calm: 2…Nc6, then 3.Bc4 g6! and there is no mate on f7.',
  [],
  [('1…e5 Repertoire for Black (Hanging Pawns)', Y + 'GTo-FC9guYY')])
c('berlin', 1600, E4B, 'Against the Ruy Lopez: Berlin', 'b', 'e4 e5 Nf3 Nc6 Bb5 Nf6',
  'Black hits e4 at once. The Berlin endgame without queens is tough and very hard to crack.',
  ['Berlin endgame: king on e8 or c8, bishop pair', 'Against d3: …Bc5 and …d6'],
  'After 4.O-O Nxe4 5.Re1 Nd6 all is well, but do not cling to the extra pawn.',
  [],
  [('Ruy Lopez – Berlin Defense (Hanging Pawns)', Y + 'eM1yKnw2g2w'), ('The Berlin explained by GM Sam Shankland', Y + 'B-R74qvIUWU')])
c('morphy', 1400, E4B, 'Against the Ruy Lopez: Morphy Defense', 'b', 'e4 e5 Nf3 Nc6 Bb5 a6',
  '…a6 asks the bishop a question. Black gets room with …b5 and can choose the Marshall Attack later.',
  ['Closed: …Be7, …b5, …d6, …O-O, …Na5 and …c5', 'Marshall: …d5! gives a pawn for an attack', 'Open: …Nxe4'],
  'After 5…b5 6.Bb3 White often threatens a4. Keep an eye on the b-pawn.',
  [],
  [('Ruy Lopez – Morphy Defense (IM Ostrovskiy)', Y + 'X1tFgq8el-E')])
c('petrov', 1200, E4B, 'Petrov Defense', 'b', 'e4 e5 Nf3 Nf6',
  'Instead of guarding e5 Black attacks e4. Symmetrical and very solid.',
  ['After 3.Nxe5 d6 4.Nf3 Nxe4: …d5 and quick development', '…Re8 and pressure on the e-file'],
  '3.Nxe5 Nxe4? 4.Qe2 is unpleasant: after 4…Nf6?? 5.Nc6+ the queen is lost.',
  ['Konstantin Sakaev: The Petroff – An Expert Repertoire for Black (2011)'],
  [('Don’t Play Petrov’s Defence Until You Watch This', Y + '7BP75uQOIak'), ('Learn Petrov Defense in 7 minutes', Y + 'mSWRvLT0-Lo')])
c('philidor', 1000, E4B, 'Philidor Defense', 'b', 'e4 e5 Nf3 d6',
  'Firm and a little cramped. Black holds e5 and waits for the right moment to open up.',
  ['Hanham: …Nd7, …Be7, …c6', '…exd4 and …g6 with pressure on d4'],
  'f7 is sensitive: always check Bc4 and Ng5.',
  ['Christian Bauer: The Philidor Files (2006)'],
  [('Introduction to the Philidor Defense', Y + 'Q4bp4qlRqGg')])
c('najdorf', 1900, E4B, 'Sicilian: Najdorf', 'b', 'e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6',
  '…a6 takes b5 from White’s pieces and prepares …e5 or …b5. The most ambitious answer to 1.e4.',
  ['…e5 with space and play against f5 and d5', '…b5, …Bb7, pressure on e4', 'The exchange sacrifice …Rxc3'],
  'After …e5 the d5 square stays weak. Try to trade off a knight that lands there.',
  ['Kiril Georgiev, Atanas Kolev: The Sharpest Sicilian (2007)'],
  [('The Najdorf Sicilian explained by GM Anish Giri', Y + 'mcyquJNlj8E'), ('How to Play the Sicilian Najdorf', Y + 'JuLYgClRe-Q')])
c('dragon', 1600, E4B, 'Sicilian: Dragon', 'b', 'e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6',
  'The g7 bishop rakes down to b2. With opposite castling both sides race at the king.',
  ['…Rc8 and …Ne5–c4', 'Exchange sacrifice on c3', '…h5 slows White’s pawns'],
  'Trading the bishop with Bh6 is White’s main idea. After that the best defender is gone.',
  ['Chris Ward: Winning with the Sicilian Dragon 2 (2001)'],
  [('Sicilian Defense – Dragon Variation', Y + 'esbm4nL5G-A')])
c('accdragon', 1500, E4B, 'Sicilian: Accelerated Dragon', 'b', 'e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 g6',
  'Black saves …d6 and can often play …d5 in one go. White’s best reply is the Maroczy Bind with c4.',
  ['A quick …d5', 'Against the Maroczy: trade pieces, then …a5 and …f5'],
  'After Bc4 move order matters: …O-O before …Na5 and …d6 is precise.',
  ['John Donaldson, Jeremy Silman: Accelerated Dragons (1998)'],
  [('Accelerated Dragon (GM Seirawan)', Y + '13Y4QR_-Upc'), ('Hyperaccelerated Dragon – Theory', Y + 'TfEVReirrtI')])
c('svesh', 1900, E4B, 'Sicilian: Sveshnikov', 'b', 'e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 Nf6 Nc3',
  'With …e5 Black drives the knight away and accepts a hole on d5 in return for active pieces.',
  ['…a6, …b5 and …f5', 'Bishop pair and pressure on the g-file'],
  'The knight on a3 is on the rim. White wants to bring it via c2 to e3 and clamp d5.',
  ['Vassilios Kotronias: The Sicilian Sveshnikov, Grandmaster Repertoire 18 (2014)'],
  [('Sveshnikov Variation – Theory (Hanging Pawns)', Y + 'vM5KUWXPkbo')])
c('taimanov', 1700, E4B, 'Sicilian: Taimanov', 'b', 'e4 c5 Nf3 e6',
  'A flexible set-up with a small center on e6 and d6 or a6. Black reveals the plan late.',
  ['…a6, …Qc7, …b5', 'Hedgehog: a6, b6, d6, e6 with …d5 or …b5 at the right moment'],
  'Nb5 with an eye on d6 and c7 is common. Plan …a6 in time.',
  ['A. Delchev, S. Semkov: The Most Flexible Sicilian (2014)'],
  [('Taimanov Sicilian – Basics, Strategy, Theory', Y + 'urpEN-6XDoY')], via=['d4 cxd4 Nxd4 Nc6'])
c('antisic', 1300, E4B, 'Sicilian: against the side lines', 'b', 'e4 c5',
  'Many opponents avoid the open lines. With clear answers to the Alapin, Morra, Grand Prix and Bb5, Black is fine.',
  ['Against 2.c3: …Nf6 or …d5', 'Against the Grand Prix: …g6, …Bg7, …e6', 'Against Bb5+: …Bd7'],
  'In the Morra do not underestimate Bc4 and Qe2 followed by Rd1.',
  [],
  [('Anti-Sicilians for Black: the Alapin (GM King)', Y + 'VR4jobxCXuw')])
c('french', 1000, E4B, 'French Defense', 'b', 'e4 e6',
  'Black sets up …d5 and attacks the white center with …c5 and …f6. The c8 bishop is the problem child.',
  ['…c5 and …Qb6 against d4', '…f6 against the spearhead on e5', '…b6 and …Ba6 trades the bad bishop'],
  'The bishop sacrifice on h7 (Bxh7+, Ng5+, Qh5) is in the air once the f6 knight is gone.',
  ['John Watson: Play the French, 4th edition (2012)', 'Viktor Moskalenko: The Even More Flexible French (2015)'],
  [('How to Play the French Defense', Y + 'LxfeZTg-vF8'), ('The French Defense Explained', Y + 'rNnx4Y5c6wU'), ('French Defense (playlist)', P + 'PL9plvGjsxRk-2eY-t8ANw_eABB0Hk4-KO')])
c('caro', 900, E4B, 'Caro-Kann Defense', 'b', 'e4 c6',
  'Like the French, but the c8 bishop gets out before …e6. A very sturdy pawn structure.',
  ['…Bf5 or …Bg4, then …e6', '…c5 against the Advance', 'Endgames are often pleasant'],
  'In the main line with h4 the bishop on g6 needs an escape square: …h6.',
  ['Lars Schandorff: The Caro-Kann, Grandmaster Repertoire 7 (2010)', 'Jovanka Houska: Opening Repertoire – The Caro-Kann (2015)'],
  [('Introduction to the Caro-Kann Defense', Y + '67gr8tQwGrI'), ('Caro-Kann Opening Theory (playlist)', P + 'PLssNbVBYrGcBZfLbeAU7d8llHf2jxBEl7')])
c('scandi', 600, E4B, 'Scandinavian Defense', 'b', 'e4 d5',
  'Black opens the center at once. Easy to learn, because White can hardly avoid it.',
  ['…Qa5 or …Qd6, …c6, …Bf5, …e6', '…Nf6 with quick piece play'],
  'The queen is out early. Avoid losing time to Bd2 and Nd5.',
  ['Christian Bauer: Play the Scandinavian (2010)'],
  [('Mastering the Scandinavian Defense', Y + 'iIN3ZyLk6kg'), ('GM Kramnik about the Scandinavian', Y + '62YtWGl8HvM')])
c('alekhine', 1400, E4B, 'Alekhine Defense', 'b', 'e4 Nf6',
  'Black lures the white pawns forward and then attacks them.',
  ['…d6 and …Bg4 with pressure on d4', '…g6 and …Bg7'],
  'Against the Four Pawns Attack tempo is everything. Too slow means getting crushed.',
  ['Timothy Taylor: Alekhine Alert! (2010)'],
  [('Chess Openings: Alekhine Defense', Y + 'G0ctAe7bGzs')])
c('pirc', 1500, E4B, 'Pirc Defense', 'b', 'e4 d6 d4 Nf6 Nc3 g6',
  'White may take the center. Black strikes at it later with …c5 or …e5.',
  ['…Bg7, …O-O, then …c5 or …e5', '…c6 and …b5 against long castling'],
  'Against Be3, Qd2 and Bh6 do not castle too early.',
  ['James Vigus: The Pirc in Black and White (2007)'],
  [('Pirc: Let White Take the Center, Then Strike Back', Y + 'Q_KxbGDotCs'), ('PIRC Defense: Introduction, Plans, Tactics', Y + '2R0Ws5yvFJs')])
c('modern', 1600, E4B, 'Modern Defense', 'b', 'e4 g6',
  'The bishop goes to g7 at once and the knight waits. Very flexible, but Black has to know when to strike.',
  ['…a6, …b5, …Bb7 (Tiger’s Modern)', '…c5 against d4', '…d5 in the Gurgenidze System'],
  'Bc4 and Qf3 aim at f7. Play …e6 in time.',
  ['Tiger Hillarp Persson: Tiger’s Modern (2005)'],
  [('Modern Defense – Ideas, Principles, Variations', Y + 'slNeLTit2J8')])
c('odd', 1400, E4B, 'Nimzowitsch Defense (1…Nc6)', 'b', 'e4 Nc6',
  'Black presses the center with pieces and takes the opponent out of book early.',
  ['…d5 and …Bg4', '…e5, reaching the open games'],
  'Black has less space: White’s d5 comes with tempo.',
  [],
  [('Nimzowitsch Defense for Black', Y + 'i3SZlCXYjkg')])

c('qgdw', 800, D4, 'Queen’s Gambit against 2…e6', 'w', 'd4 d5 c4 e6',
  'White presses d5 with c4. It is no real sacrifice, since Black can hardly keep the pawn.',
  ['Exchange on d5 and the minority attack b4–b5', 'Bg5, e3, Rc1 with pressure on the c-file', 'e4 at the right moment'],
  'After 4.Bg5 Nbd7 5.cxd5 exd5 the capture 6.Nxd5? loses a piece to 6…Nxd5! 7.Bxd8 Bb4+.',
  ['Matthew Sadler: Queen’s Gambit Declined (2000)'],
  [('How to Play the Queen’s Gambit', Y + 'pXMG4KCXo94'), ('Queen’s Gambit – Opening Theory (playlist)', P + 'PL9RQPxG_e-Ln7LKSgIniZQNV0gflmcK5K')])
c('qgaw', 800, D4, 'Queen’s Gambit: accepted', 'w', 'd4 d5 c4 dxc4',
  'Black gives up the center and wants to attack it with …c5. White wins the pawn back with e3 or e4.',
  ['e3, Bxc4, O-O, Qe2 and e4', 'e4 at once with a big center'],
  'Black cannot hold c4: 3.e3 b5? 4.a4 c6? 5.axb5 cxb5? 6.Qf3 hits a8.',
  [],
  [('Every Queen’s Gambit Player Must Know These 9 Ideas', Y + 'ONB_yxkpAws')])
c('slavw', 1000, D4, 'Queen’s Gambit against the Slav', 'w', 'd4 d5 c4 c6',
  'Black guards d5 without locking in the c8 bishop. White chooses between the main line, a quiet e3 and the exchange.',
  ['a4 stops …b5', 'Ne5 and f3 with e4', 'Exchange on d5 with pressure on the c-file'],
  'After …dxc4 Black threatens …b5. Win the pawn back in time.',
  [],
  [('Slav Defense Main Line – Guide for White', Y + 't2MqFWC8SYM')])
c('catalan', 1800, D4, 'Catalan Opening', 'w', 'd4 Nf6 c4 e6 g3',
  'The g2 bishop presses down the long diagonal on d5 and b7. Quiet, lasting pressure.',
  ['Qc2 or Qa4 wins c4 back', 'e4 opens the center', 'Pressure on the c-file'],
  'Black often takes on c4 and plays …b5. Ne5 or a4 are the typical answers.',
  ['Boris Avrukh: 1.d4, Grandmaster Repertoire 1 (2008)'],
  [('Learn the Catalan Opening in 10 minutes', Y + '6zfgCP633io'), ('How to Play the Catalan: The Fundamentals', Y + 'cp754wAj5QA')])
c('london', 400, D4, 'London System', 'w', 'd4 d5 Bf4',
  'One firm set-up against almost everything: d4, Bf4, e3, Nf3, c3, Bd3. Little theory, clear plans.',
  ['Ne5 and f4 with a king attack', 'e4 after preparation', 'h4–h5 against …g6'],
  '…c5 and …Qb6 attack b2. Qb3 is usually the right answer.',
  ['Vlatko Kovačević, Sverre Johnsen: Win with the London System (2005)'],
  [('How to Play the London System', Y + 'nqzB_iz14qo'), ('London System (playlist, S. Jones)', P + 'PL2A81DE3CC341D860')])
c('colle', 600, D4, 'Colle System', 'w', 'd4 d5 Nf3 Nf6 e3',
  'A modest set-up with one aim: push e4 and attack h7.',
  ['Bd3, c3, Nbd2, O-O, e4', 'Zukertort: b3, Bb2, Ne5'],
  'Against …Bf5 or …Bg4 the bishop on d3 does little. Prefer c4 then.',
  ['Richard Palliser: Starting Out – The Colle (2007)'],
  [('Colle System (Colle-Koltanowski)', Y + 'IjDs1qLm-DM')])
c('tromp', 1200, D4, 'Trompowsky Attack', 'w', 'd4 Nf6 Bg5',
  'White avoids nearly all Indian theory and threatens to double Black’s pawns.',
  ['Bxf6 and play against the doubled pawns', 'After …Ne4: Bf4 and f3'],
  '…c5 and …Qb6 attack b2.',
  ['Peter Wells: Winning with the Trompowsky (2003)'],
  [('The Trompowsky Attack (GothamChess)', Y + '79-toxo-ebU')])
c('veresov', 1100, D4, 'Jobava London', 'w', 'd4 d5 Nc3',
  'White develops the knight before c4 and aims for e4 or Nb5.',
  ['Bf4 and Nb5 against c7', 'e3, f3 and g4 with an attack', 'Bg5 instead: see the course Veresov Attack'],
  'The c-pawn is blocked. Without e4 White often lacks a pawn break.',
  [],
  [('Basics of Jobava London (Daniel Naroditsky)', Y + 'pzAJJEysViA')], via=['Nf6 Bf4'])
c('bdg', 900, D4, 'Blackmar-Diemer Gambit', 'w', 'd4 d5 e4',
  'A pawn for time and open lines. Dangerous in quick games, objectively not quite enough.',
  ['Nc3, f3, Nxf3, Bd3, Qe1–h4'],
  'After calm development and …e6 or …c6 Black is better.',
  ['Christoph Scheerer: The Blackmar-Diemer Gambit (2011)'],
  [('Chess Openings: Blackmar-Diemer Gambit', Y + 'BakZpcj_Yek')], via=['dxe4 Nc3 Nf6 f3 exf3 Nxf3'])
c('vkid', 1200, D4, 'Against the King’s Indian', 'w', 'd4 Nf6 c4 g6 Nc3 Bg7',
  'White takes the full center and plays for c5 on the queenside.',
  ['Classical: e4, Nf3, Be2, O-O', 'Sämisch: f3, Be3, Qd2', 'Fianchetto: g3'],
  'After …f5–f4 the attack on the white king rolls. Have f3 and Nf2 ready in time.',
  [],
  [('The King’s Indian Is Actually Easy (Black’s view)', Y + 'dM2AKqzRM84')])
c('vgrun', 1500, D4, 'Against the Grünfeld', 'w', 'd4 Nf6 c4 g6 Nc3 d5',
  'White gets a big pawn center and has to hold it against piece pressure.',
  ['Exchange: cxd5, e4, bxc3', 'Russian: Nf3 and Qb3', 'Bf4 with pressure on c7'],
  'The center is strong as long as it can move. Prepare d5.',
  [],
  [('Exchange Variation of the Grünfeld', Y + 'C1EbPsdB4FM')])
c('vnimzo', 1500, D4, 'Against the Nimzo-Indian', 'w', 'd4 Nf6 c4 e6 Nc3 Bb4',
  'Black pins the knight and fights for e4. White usually gets the bishop pair.',
  ['Rubinstein: e3, Bd3, Nge2 or Nf3', 'Classical: Qc2 avoids doubled pawns', 'Sämisch: a3, f3, e4'],
  'Doubled pawns on c3 and c4 are a weakness and a center at once. Do not let the position close.',
  [],
  [('The f3 Nimzo-Indian, Part 1 (NM Denby)', Y + 'SyQt5MMK7Ag')])

c('qgd', 800, D4B, 'Queen’s Gambit Declined', 'b', 'd4 d5 c4 e6',
  'The classical answer. Black holds d5 and frees the position later with …c5 or …dxc4 and …e5.',
  ['…Be7, …O-O, …Nbd7, …c6', 'Lasker: …Ne4 trades pieces', 'Tartakower: …b6 and …Bb7'],
  'The c8 bishop needs a plan: …b6, or …dxc4 with …e5.',
  ['Matthew Sadler: Queen’s Gambit Declined (2000)'],
  [('How to Play the Queen’s Gambit Declined', Y + 'eEIeNBIHcsw'), ('QGD explained by GM Alex Colovic', Y + '4FkLzafa8YY')])
c('qga', 1100, D4B, 'Queen’s Gambit Accepted', 'b', 'd4 d5 c4 dxc4',
  'Black takes and develops while White wins the pawn back. Then comes …c5.',
  ['…Nf6, …e6, …c5, …a6 and …b5', 'Play against the isolated pawn on d4'],
  'Do not cling to the pawn on c4.',
  ['A. Delchev, S. Semkov: Understanding the Queen’s Gambit Accepted (2015)'],
  [('Queen’s Gambit Accepted: Mainlines with 3.Nf3', Y + 'xCTnlxo-zRQ')])
c('slav', 1100, D4B, 'Slav Defense', 'b', 'd4 d5 c4 c6',
  '…c6 guards d5 and leaves the c8 bishop free. Firm and relaxed.',
  ['…dxc4 and …Bf5', '…a6 (Chebanenko)', '…e6 turns into the Semi-Slav'],
  'If …Bf5 comes too early, cxd5 and Qb3 put pressure on b7.',
  ['Matthew Sadler: The Slav (1997)'],
  [('Mastering the Slav Defense', Y + 'kE3rUYZwaAc'), ('Introduction to the Slav Defense', Y + '9RXEvHZmbZU')])
c('semislav', 1700, D4B, 'Semi-Slav Defense', 'b', 'd4 d5 c4 c6 Nf3 Nf6 Nc3 e6',
  'The triangle c6–d5–e6 with the threat of …dxc4 and …b5. It leads to some of the sharpest lines there are.',
  ['Meran: …dxc4, …b5, …Bb7, …c5', 'Botvinnik: …dxc4 and …b5 against Bg5', 'Moscow: …h6'],
  'Without …c5 the bishop on b7 stays buried.',
  ['David Vigorito: Play the Semi-Slav (2008)'],
  [('The Semi-Slav explained by GM Sam Shankland', Y + 'qsW7p_keqyA'), ('The Complete Semi-Slav Part 1: Meran', Y + 'g1Uh3S-pPaA')])
c('tarrasch', 1300, D4B, 'Tarrasch Defense', 'b', 'd4 d5 c4 e6 Nc3 c5',
  'Black accepts an isolated pawn on d5 and gets free piece play for it.',
  ['…Nf6, …Be7, …O-O, …Bg4 or …Re8', 'The …d4 push'],
  'In endgames the isolated pawn becomes a burden. Keep pieces on the board.',
  ['J. Aagaard, N. Ntirlis: The Tarrasch Defence, Grandmaster Repertoire 10 (2011)'],
  [('Tarrasch Defense Opening Theory', Y + 'esjT83wWr78')])
c('nimzo', 1600, D4B, 'Nimzo-Indian Defense', 'b', 'd4 Nf6 c4 e6 Nc3 Bb4',
  'Black pins the c3 knight and stops e4. Positionally demanding and sound at every level.',
  ['Create doubled pawns and blockade them: …d6, …e5, …c5', '…b6 and …Bb7 to control e4', 'Classical play with …d5 and …c5'],
  'White’s bishop pair gets strong as soon as the position opens.',
  ['John Emms: The Nimzo-Indian Move by Move (2011)', 'Michael Roiz: The Nimzo-Indian Defence (2017)'],
  [('Nimzo-Indian, Classical Variation', Y + '3SzZnyyWpIA'), ('Beginners Guide to the Nimzo Indian', Y + 'ZHkBgGjzC7I')])
c('qid', 1700, D4B, 'Queen’s Indian Defense', 'b', 'd4 Nf6 c4 e6 Nf3',
  'White avoids the Nimzo-Indian. Black controls e4 with …b6 and …Bb7.',
  ['…Ba6 against g3', '…Be7, …O-O, …Ne4', '…Bb4+ instead: see the course Bogo-Indian Defense'],
  'White’s d5 push can shut the b7 bishop out.',
  ['Jacob Aagaard: Queen’s Indian Defence (2002)'],
  [('Queen’s Indian Defense Main Line', Y + '1cdvhAziDTg')], via=['b6'])
c('kid', 1400, D4B, 'King’s Indian Defense', 'b', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6',
  'Black leaves the center to White and hits back with …e5. Then the attack on the kingside begins.',
  ['…e5, …Nc6–e7, …f5, …f4, …g5', '…c5 with Benoni structures', '…Na6–c5'],
  'White is faster on the queenside if Black hesitates.',
  ['Joe Gallagher: Play the King’s Indian (2004)', 'Vassilios Kotronias: Kotronias on the King’s Indian (2013)'],
  [('KID: Introduction, Middlegame Ideas & Tactics', Y + 'u2vc9OQy6FQ'), ('King’s Indian – Main Line (NM Heisman)', Y + 'gXIuwWpH1bI')])
c('grunfeld', 1900, D4B, 'Grünfeld Defense', 'b', 'd4 Nf6 c4 g6 Nc3 d5',
  'Black lets White build a big center and bombards it with …c5, …Nc6, …Bg4 and the g7 bishop.',
  ['…c5 and …cxd4 with pressure on d4', '…Qa5 and …Rc8', 'Queenside majority in the endgame'],
  'If the d-pawn becomes passed, blockade it early.',
  ['Jonathan Rowson: Understanding the Grünfeld (1999)', 'A. Delchev, E. Agrest: The Safest Grünfeld (2011)'],
  [('The Grünfeld Defence – Chess Openings Explained', Y + 'pHBHoXrbXhg'), ('Basics of Grunfeld Defense', Y + 'h783fD-M2fw'), ('Grünfeld Repertoire for Black', Y + 'WX6RVHYn4cc')])
c('benoni', 1800, D4B, 'Modern Benoni', 'b', 'd4 Nf6 c4 c5 d5 e6',
  'An unbalanced pawn structure: Black has the queenside majority, White the center.',
  ['…a6 and …b5', '…Re8 with pressure on e4', '…Na6–c7 or …Nbd7'],
  'White’s e5 push is the main danger. Watch the e-file.',
  ['Marian Petrov: The Modern Benoni, Grandmaster Repertoire 12 (2013)'],
  [('A Detailed Guide to the Modern Benoni', Y + '9dokTA8p8tM'), ('Modern Benoni, Part 1 – Chess Openings Explained', Y + 'R3sT1d_npnQ')])
c('benko', 1400, D4B, 'Benko Gambit', 'b', 'd4 Nf6 c4 c5 d5 b5',
  'A pawn for lasting pressure on the open a- and b-files. Pleasant even in the endgame.',
  ['…a6, …Bxa6, …g6, …Bg7, …O-O', 'Rooks to a8 and b8', '…Qa5 and …c4'],
  'Do not look for a quick mate. The pressure works in the long run.',
  ['Jan Pinski: The Benko Gambit (2005)'],
  [('Introduction to the Benko Gambit', Y + 'i8OKaEfdCBE'), ('Benko Gambit (playlist, Kingscrusher)', P + 'PLF6A3187B7A13D8CF')])
c('dutch', 1400, D4B, 'Dutch Defense', 'b', 'd4 f5',
  'Black fights for e4 with the f-pawn and plays for a king attack.',
  ['Stonewall: d5, e6, f5, c6', 'Leningrad: …g6, …Bg7, …d6, …Qe8', 'Classical: …e6, …Be7, …d6'],
  'The e8–h5 diagonal is open. Be ready for 2.Bg5, 2.e4 and 2.Nc3.',
  ['Viktor Moskalenko: The Diamond Dutch (2014)'],
  [('Learn the Leningrad Dutch Part 1', Y + 'oss1kuxKoQM'), ('Learn to Play the Stonewall Dutch', Y + '_YqiAoKVe7Y')])
c('budapest', 1000, D4B, 'Budapest Gambit', 'b', 'd4 Nf6 c4 e5',
  'Black gives a pawn for a moment, wins it back with …Ng4, …Nc6 and …Qe7, and plays freely.',
  ['…Bb4+ or …Bc5', 'The rook lift …a5 and …Ra6–h6'],
  'Trap: 4.Bf4 Nc6 5.Nf3 Bb4+ 6.Nbd2 Qe7 7.a3 Ngxe5! and now 8.axb4?? Nd3 is mate.',
  ['Viktor Moskalenko: The Fabulous Budapest Gambit (2007)'],
  [('The Budapest Gambit (Hanging Pawns)', Y + 'GHAYsm8FOh0')])
c('oldindian', 1100, D4B, 'Old Indian Defense', 'b', 'd4 Nf6 c4 d6',
  'More modest than the King’s Indian: the bishop goes to e7, and the king is safe.',
  ['…e5, …Nbd7, …Be7, …c6, …O-O'],
  'Black has little space. Aim to trade a piece.',
  ['Cyrus Lakdawala: The Old Indian Move by Move (2015)'],
  [('The Old Indian Defense – Plans, Structures, Variations', Y + 's1QszMatwVc')])
c('vlondon', 800, D4B, 'Against the London and friends', 'b', 'd4 Nf6 Nf3',
  'Systems without c4 are popular. With an early …c5 or …g6 Black equalises without effort.',
  ['…c5 and …Qb6 against b2', '…d5 and …Bf5, symmetrical', '…g6, …Bg7, …d6'],
  'Question the bishop on f4 with …Bd6 or …Nh5.',
  [],
  [('Want to Crush the London System?', Y + 'Nc8rzTIfFCw')])

c('english', 1400, FL, 'English Opening', 'w', 'c4',
  'White controls d5 from the side and decides later whether d4 follows.',
  ['Nc3, g3, Bg2 with pressure on d5', 'Rb1 and b4–b5 on the queenside', 'Transpose to queen’s pawn games with d4'],
  'Against …e5 White plays a Sicilian with an extra tempo, but there is no hurry.',
  ['Mihail Marin: The English Opening, Grandmaster Repertoire 3 (2009)'],
  [('The English Opening – Chess Openings Explained', Y + '_SE4lLEo2Rs'), ('Introduction to the English Opening', Y + '3aedSwUI9UU')])
c('venglish', 1100, FL, 'Against the English', 'b', 'c4 e5',
  'Black takes space in the center and plays a Sicilian with colours reversed.',
  ['…Nf6, …d5, …Nxd5, …Nb6', '…Bb4 against Nc3', '…f5 with a king attack'],
  'The g2 bishop bites on b7. Do not delay …Rb8 or …a5 too long.',
  [],
  [('A Simple System to Beat the English', Y + 'N74FM5kG-PA')])
c('reti', 1600, FL, 'Réti Opening', 'w', 'Nf3',
  'The most flexible first move. White waits and can still turn into almost anything.',
  ['c4 against …d5', 'g3, Bg2 and O-O with pressure along the long diagonal'],
  'Know your move orders: Black may steer into systems you wanted to avoid.',
  ['Nigel Davies: The Dynamic Réti (2004)'],
  [('Réti Opening: Ideas, Theory, Structures', Y + 'eStsxnEzvI4')])
c('bird', 1000, FL, 'Bird Opening', 'w', 'f4',
  'A Dutch with an extra tempo. White controls e5 and plays on the kingside.',
  ['Nf3, e3, Be2, O-O, Qe1–h4', 'Leningrad: g3 and Bg2'],
  '1…e5 (From’s Gambit) is dangerous: 2.fxe5 d6 3.exd6 Bxd6 threatens …Qh4+.',
  ['Timothy Taylor: Bird’s Opening (2005)'],
  [('Bird Opening: Ideas, Structures, Theory', Y + 'wtTk2pd1xlk')])
c('larsen', 1100, FL, 'Nimzo-Larsen Attack', 'w', 'b3',
  'The b2 bishop presses on e5 and g7. White waits to see what Black does in the center.',
  ['e3 and Bb5 against …Nc6', 'f4 and Nf3 to control e5'],
  'Black likes to take the whole center with …e5 and …d5. Attack it in time.',
  ['B. Jacobs, J. Tait: Nimzo-Larsen Attack (2001)'],
  [('Carlsen Teaches 1.b3', Y + 'hdzCCTjUoN8')])
c('sokolski', 1000, FL, 'Sokolsky (1.b4)', 'w', 'b4',
  '1.b4 takes space on the queenside and puts the bishop on b2. Unfamiliar to most opponents.',
  ['Bb2, a3, e3, c4'],
  '1…e5 2.Bb2 Bxb4 3.Bxe5 swaps the b-pawn for the e-pawn, but Black develops quickly.',
  [],
  [('Learn to Play the Polish / Orangutan / Sokolsky', Y + 'U1AnrPSqau8')])
c('nc3', 1100, FL, 'Van Geet Opening (1.Nc3)', 'w', 'Nc3',
  'Develops at once and holds the pawns back. It often continues e4 or d4 and reaches known positions.',
  ['e4 against …d5 with quick play', 'd4 with Veresov ideas'],
  '1…d5 2.e4 d4 chases the knight, but Nce2–g3 is fine.',
  [],
  [('This Rare Chess Opening is Underrated (1.Nc3)', Y + 'pogv0YLR7sc')])

# --- Gambits and attacks with courses of their own
def v(title, vid):
    return title, Y + vid


c('danish', 800, E4, 'Danish Gambit', 'w', 'e4 e5 d4 exd4 c3',
  'White gives one or two pawns. In return the bishops on c4 and b2 rake the board towards the black king.',
  ['…dxc3 Bc4 cxb2 Bxb2 with pressure on f7 and g7', 'Nf3, Nc3 and O-O as fast as possible', 'If Black declines, cxd4 gives a broad center'],
  'Black’s best answer is to give the pawns back with …d5. Then the queens often come off and the game is level or a little better for Black.',
  [],
  [v('The Danish Gambit (GothamChess)', 'Nd7ZiSvdwN8'), v('The Dangerous Danish Gambit (Saint Louis Chess Club)', 'z-ntSyAXmTA'), v('How to Play the Danish Gambit (ChessCoach Andras)', 'WBAxtec_clo')],
  via=['dxc3 Bc4 cxb2 Bxb2', 'dxc3 Bc4 cxb2 Bxb2 d5 Bxd5 Nf6 Bxf7+ Kxf7 Qxd8 Bb4+ Qd2'], after='centre')
c('viennag', 900, E4, 'Vienna Gambit', 'w', 'e4 e5 Nc3',
  'White plays f4 with the knight already on c3. After 2…Nf6 3.f4 the pawn cannot be taken in peace, because e5 hits the knight.',
  ['e5 against …exf4', 'After 3…d5: fxe5 and pressure on the knight on e4', 'The open f-file with Nf3, Bc4 or d3'],
  '3…d5! is the move to know. After 2…Nc6 3.f4 exf4 play 4.Nf3 first, so that Black cannot give a check on h4.',
  ['Gary Lane: The Vienna Game (2000)'],
  [v('The Vienna Gambit (GothamChess)', 'JVxENCPcCjU'), v('Learn the Vienna Gambit with Hikaru', 'PbteFFxkZIc')],
  via=['Nf6 f4', 'Nc6 f4', 'd6 f4', 'Nf6 f4 exf4 e5 Ng8 Nf3 d6 d4', 'Nf6 f4 exf4 e5 Qe7 Qe2 Ng8 Nf3'], after='vienna')
c('evans', 1000, E4, 'Evans Gambit', 'w', 'e4 e5 Nf3 Nc6 Bc4 Bc5 b4',
  'White gives the b-pawn to win time: c3 hits the bishop, and d4 follows with a big center.',
  ['c3, d4 and O-O', 'Qb3 against f7', 'Ba3 to stop Black from castling'],
  'Black may return the pawn with …d5 or …d6 at a good moment. White needs activity, not material.',
  ['Jan Pinski: Italian Game and Evans Gambit (2005)'],
  [v('Learn the Evans and Nakhmanson Gambit (GothamChess)', 'fG52OQytDxc'), v('The Evans Gambit (agadmator)', 'CUQQ4dym5ZU')],
  via=['Bxb4 c3'], after='italian')
c('fried', 600, E4, 'Fried Liver and Knight Attack', 'w', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5',
  'Knight and bishop attack f7 together. If Black takes on d5 with the knight, White sacrifices on f7 and drags the king out.',
  ['4…d5 5.exd5 Nxd5 6.Nxf7 Kxf7 7.Qf3+', 'Against 5…Na5: Bb5+ and keep the extra pawn', 'Against 4…Bc5: Bxf7+ with an extra pawn'],
  'Good players answer 5…Na5. Then Black is a pawn down but leads in development, so White has to defend for a while.',
  [],
  [v('The Fried Liver Attack (GothamChess)', 'hLFSufXxtuI'), v('Chess Openings: Fried Liver Attack', '0ITi9Jc0J-o')],
  via=['d5 exd5 Nxd5 Nxf7 Kxf7 Qf3+ Ke6 Nc3'], after='evans')
c('scotchg', 1000, E4, 'Scotch Gambit', 'w', 'e4 e5 Nf3 Nc6 d4 exd4 Bc4',
  'White leaves the pawn on d4 for the moment and develops at full speed.',
  ['e5 against …Nf6', 'c3 to open more lines', 'O-O and Re1 with pressure on the e-file'],
  'After 4…Nf6 5.e5 the answer 5…d5! is best. White continues with Bb5.',
  ['Vladimir Barsky: The Scotch Game for White (2009)'],
  [v('Learn the Scotch Gambit in 20 Minutes', 'QEYybZ8FYGE'), v('How To Play The Scotch Gambit (James Canty III)', '00hM8NR2B_g')], after='scotch')
c('goring', 1200, E4, 'Göring Gambit', 'w', 'e4 e5 Nf3 Nc6 d4 exd4 c3',
  'A cousin of the Danish with the knights already out. White usually gives only one pawn for quick development.',
  ['…dxc3 Nxc3 and Bc4', 'Qb3 against f7', 'O-O and pressure in the center'],
  'With 4…d5! Black opens the center and has an easy game.',
  [],
  [v('Learn to Play the Göring Gambit', 'P_djewuOlik'), v('Repertoire: Göring Gambit (William Graif)', '7aq-wYxeYjU')],
  via=['dxc3 Nxc3'], after='scotchg')
c('wingsic', 900, E4, 'Against the Sicilian: Wing Gambit', 'w', 'e4 c5 b4',
  'White lures the c-pawn away with the b-pawn and then takes the center with d4.',
  ['a3 to open the a-file', 'd4 with a free center', 'Bb2 or Bd3 against the king'],
  'With 3…d5! Black hits back at once. Objectively Black is slightly better, so this is a weapon for quick games.',
  [],
  [v('Sicilian Wing Gambit (Hanging Pawns)', 'k1RzV1Czzhw'), v('The Wing Gambit against French and Sicilian (GothamChess)', 'LMBF4FGzDD4')],
  via=['cxb4 a3'], after='morra')
c('rosso', 1400, E4, 'Against the Sicilian: Rossolimo', 'w', 'e4 c5 Nf3 Nc6 Bb5',
  'White avoids the open lines and often trades on c6 to give Black doubled pawns.',
  ['O-O, Re1 and c3', 'Bxc6 followed by d3 and a slow plan', 'd4 when the center can be opened well'],
  'The bishop pair can become strong for Black. Keep the position closed after Bxc6.',
  [],
  [v('Rossolimo Attack, part 1 (Saint Louis Chess Club)', 'sAUyCuRlDeg'), v('Sicilian Defense: Rossolimo Variation', 'VSDX0DZh-08')], after='wingsic')
c('moscow', 1400, E4, 'Against the Sicilian: Moscow', 'w', 'e4 c5 Nf3 d6 Bb5+',
  'A check that saves theory: White castles quickly and chooses the plan afterwards.',
  ['O-O, Re1, c3 and d4', 'After 3…Bd7: Bxd7+ and c4 with a bind on d5'],
  '3…Nd7 keeps the bishops and leads to a sharper game than 3…Bd7.',
  [],
  [v('Moscow Variation – Theory (Hanging Pawns)', 'vwQVr9bHmXk'), v('Sicilian Defense: Moscow Variation', 'HOqQ8ZcSlLY')], after='rosso')
c('milner', 1200, E4, 'Against the French: Advance and Milner-Barry Gambit', 'w', 'e4 e6 d4 d5 e5 c5 c3',
  'White gains space with e5. In the Milner-Barry Gambit the pawn on d4 is given up for fast development.',
  ['Bd3, O-O and Nc3 after the pawn on d4 falls', 'Qg4 or Qe2 with play on the kingside', 'Keep the pawn on e5 well supported'],
  'After 6.Bd3 cxd4 7.cxd4 Nxd4?? 8.Nxd4 Qxd4 9.Bb5+ wins the queen. So Black plays 7…Bd7 first and can then take on d4. Objectively Black is slightly better there, but the defense is not easy.',
  [],
  [v('Gambits like the Milner-Barry (Saint Louis Chess Club)', '8BZx6uxP0Pc'), v('The French Defense and the Milner-Barry Gambit', 'lc_xRxRJB5w')],
  via=['Nc6 Nf3 Qb6 Bd3 cxd4 cxd4 Bd7 O-O Nxd4 Nxd4 Qxd4 Nc3'], after='vfrench')
c('kia', 1100, E4, 'Against the French: King’s Indian Attack', 'w', 'e4 e6 d3',
  'White sets up the pieces almost the same way every time and attacks on the kingside.',
  ['Nd2, Ngf3, g3, Bg2, O-O', 'Re1 and e5 to gain space', 'h4, Nf1–h2–g4 towards the king'],
  'Black gets play on the queenside. White should not wait too long with e5.',
  [],
  [v('Learn the King’s Indian Attack in 10 Minutes', '3orflWmplxE'), v('King’s Indian Attack: One Setup Against Every Defense', '8ePUoTRGjJ4')],
  via=['d5 Nd2 Nf6 Ngf3 c5 g3', 'd5 Nd2 c5 Ngf3 Nc6 g3'], after='milner')
c('fantasy', 1200, E4, 'Against the Caro-Kann: Fantasy Variation', 'w', 'e4 c6 d4 d5 f3',
  'White supports the center with the f-pawn and wants to take back on e4 with a pawn.',
  ['…dxe4 fxe4 with a broad center and an open f-file', 'Nf3, Bc4 and O-O', 'Against …e6: Nc3 and Be3'],
  '3…dxe4 4.fxe4 e5! is critical. Do not grab on e5: 5.dxe5 allows …Qh4+.',
  [],
  [v('Caro-Kann: Fantasy Variation (Saint Louis Chess Club)', 'YVY6GtV4nsQ'), v('Caro-Kann, Fantasy Variation (Hanging Pawns)', 'Gq2JuVmvycY')],
  via=['dxe4 fxe4 e5 Nf3'], after='vcaro')

c('torre', 1000, D4, 'Torre Attack', 'w', 'd4 Nf6 Nf3',
  'White brings the bishop to g5 before closing the center with e3. A solid system with clear plans.',
  ['Bg5, e3, Nbd2, Bd3 and c3', 'Ne5 and f4 with an attack', 'e4 in one go when Black is slow'],
  'The pawn on b2 is loose once the bishop has left. Think of it when …Qb6 comes.',
  [],
  [v('The Torre Attack: plans and structures (Hanging Pawns)', 'xbUgaJGb5Ps'), v('The Torre Attack: a complete repertoire', 'E1Vf3LPqt0k')],
  via=['e6 Bg5', 'g6 Bg5', 'd5 Bg5'], after='tromp')
c('stonewall', 700, D4, 'Stonewall Attack', 'w', 'd4 d5 e3',
  'White builds a wall with pawns on c3, d4, e3 and f4, puts a knight on e5 and attacks the king.',
  ['Bd3, f4, c3, Nf3–e5', 'Qf3 or Rf3–h3 against h7', 'Nbd2 and O-O before the attack'],
  'The bishop on c1 is shut in, and e4 is a hole. Black does well to trade the bishop on d3.',
  [],
  [v('Learn the Stonewall Defense & Attack (GothamChess)', '4_brAnORWGw'), v('The Ultimate Tutorial to the Stonewall System', '59FiW19B2WM')],
  via=['Nf6 Bd3 e6 f4', 'Nf6 Bd3 c5 c3 Nc6 f4', 'Nf6 Bd3 Nc6 f4', 'Nf6 Bd3 g6 f4'], after='colle')
c('richter', 1100, D4, 'Veresov Attack', 'w', 'd4 d5 Nc3 Nf6 Bg5',
  'White pins the knight and wants to push e4. The game leaves the usual 1.d4 paths at once.',
  ['f3 or Qd3 to prepare e4', 'Bxf6 to double Black’s pawns', 'Castling long and a pawn storm'],
  'The c-pawn is blocked. Without e4 White often lacks a pawn break.',
  ['Nigel Davies: The Veresov (2003)'],
  [v('The Richter-Veresov Attack: plans and variations (Hanging Pawns)', 'Q8vB7eWjDaY'), v('How to Play the Veresov Attack', 'P7SDwstnwUo')], after='veresov')

c('traxler', 1100, E4B, 'Traxler Counterattack', 'b', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 Bc5',
  'Black ignores the attack on f7 and aims at f2 instead. One careless move by White, and the attack turns around.',
  ['5.Nxf7 Bxf2+ and …Nxe4+', '…Qe7 and …Rf8 on the open file', '…d5 to bring out the last bishop'],
  '5.Bxf7+ Ke7 followed by a calm retreat is the best reply. White then keeps an extra pawn.',
  [],
  [v('Traxler Counter-Attack (GothamChess)', 'v1jkj-HPLdw'), v('Chess Openings: Traxler Counter Attack', 'te4yVda5mhI')], after='e5black')
c('stafford', 1000, E4B, 'Stafford Gambit', 'b', 'e4 e5 Nf3 Nf6 Nxe5 Nc6',
  'Black gives a pawn for open lines and a whole set of traps around f2 and h2.',
  ['…dxc6, …Bc5 and …Ng4', '…h5 and …Qd4 with threats', '…Bg4 when White grabs too much'],
  'Objectively White is clearly better after calm moves such as d3 and Be2 or f3 and c3. Use it in quick games.',
  [],
  [v('A Beginner Lesson in the Stafford Gambit (Eric Rosen)', 'XkB4IVNaZWw'), v('Stafford Gambit: 13 Traps', 'O2tdxe_nl6w')],
  via=['Nxc6 dxc6', 'Nxc6 dxc6 d3 Bc5 Bg5 Nxe4 Bxd8 Bxf2+ Ke2 Bg4#', 'Nxc6 dxc6 e5 Ne4 d3 Bc5 dxe4 Bxf2+ Ke2 Bg4+'], after='petrov')
c('latvian', 900, E4B, 'Latvian Gambit', 'b', 'e4 e5 Nf3 f5',
  'A King’s Gambit with colors reversed. Black goes for open lines from the second move.',
  ['3.Nxe5 Qf6 and then …fxe4', '3.exf5 e4 to drive the knight away', '…d5 and quick development'],
  'Objectively White is clearly better. The e8–h5 diagonal is weak, so watch out for Qh5+.',
  [],
  [v('Learn the Latvian Gambit in 10 Minutes', 'aw-yaJO48qQ'), v('Chess Openings: Latvian Gambit', '2flPdsk9uz4')],
  via=['Nxe5 Qf6 d4 d6 Nc4 fxe4', 'Nxe5 Qf6 Nc4 fxe4', 'exf5 e4'], after='philidor')
c('elephant', 800, E4B, 'Elephant Gambit', 'b', 'e4 e5 Nf3 d5',
  'Black strikes in the center at once instead of defending e5.',
  ['3.exd5 e4 to chase the knight', '…Nf6 and …Qxd5 to win the pawn back', 'Quick castling'],
  'Objectively White is better after both 3.exd5 and 3.Nxe5. It works best as a surprise in quick games.',
  [],
  [v('Learn the Elephant Gambit', 'l3OvypYIL1A'), v('Learn to Play the Elephant Gambit!', 'W6aWEFLzJDQ')],
  via=['exd5 e4'], after='latvian')
c('falkbeer', 1100, E4B, 'Against the King’s Gambit: Falkbeer', 'b', 'e4 e5 f4 d5',
  'Black does not take the pawn but strikes back in the center. The pawn on e4 cramps White.',
  ['3.exd5 e4 and then …Nf6', '…Bc5 or …Bb4 with active pieces', '…O-O and …Re8 on the e-file'],
  'White plays d3 to remove the pawn on e4. Black has to stay active then.',
  ['John Shaw: The King’s Gambit (2013)'],
  [v('Falkbeer Countergambit', '_zW3DLLlXQs'), v('King’s Gambit Declined: Falkbeer, plans and strategies', 'sKfwNPiFIhw')],
  via=['exd5 e4 d3 Nf6'], after='elephant')
c('schliemann', 1500, E4B, 'Against the Ruy Lopez: Schliemann (Jaenisch) Gambit', 'b', 'e4 e5 Nf3 Nc6 Bb5 f5',
  'Black attacks e4 with the f-pawn on move three and gets an open f-file.',
  ['4.Nc3 fxe4 5.Nxe4 Nf6 or …d5', '4.d3 fxe4 5.dxe4 Nf6 with healthy development', '…Bc5 and …O-O'],
  'The king is a little open. Check every line for Qh5+ and for Nxe5.',
  [],
  [v('Ruy Lopez, Schliemann Defense (Hanging Pawns)', 'O47HSmvIkog'), v('The Jaenisch Gambit Explained (Arturs Neiksans)', 'Q3WTXWCy7Hk')], after='morphy')
c('marshall', 1900, E4B, 'Against the Ruy Lopez: Marshall Attack', 'b', 'e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Be7 Re1 b5 Bb3 O-O',
  'Black gives the e-pawn for a lasting attack on the white king. One of the best studied gambits of all.',
  ['8.c3 d5 9.exd5 Nxd5 10.Nxe5 Nxe5 11.Rxe5 c6', '…Bd6, …Qh4 and …Qh3', '…Bg4 or …Bf5 and …Rae8'],
  'White can avoid it with 8.a4 or 8.h3 (Anti-Marshall). Black needs an answer to those as well.',
  [],
  [v('Marshall Attack (Saint Louis Chess Club)', '6aj8UKCoYUs'), v('Master the Marshall Attack (Hanging Pawns)', 'OzFVBBVHAZs')],
  via=['c3 d5 exd5 Nxd5 Nxe5 Nxe5 Rxe5 c6'], after='schliemann')
c('kan', 1600, E4B, 'Sicilian: Kan', 'b', 'e4 c5 Nf3 e6 d4 cxd4 Nxd4 a6',
  'Black keeps b5 under control and leaves the pieces at home for a moment. Every set-up stays possible.',
  ['…Qc7, …b5 and …Bb7', '…Nf6 and …d6', 'Hedgehog against c4: …b6, …d6, …Nbd7'],
  'Black is behind in development. Against Bd3 and c4 the break …b5 or …d5 needs patience.',
  [],
  [v('Sicilian Kan (Hanging Pawns)', '9CxgfDX44Ug'), v('Sicilian Defense: Kan Variation', 'w40R3zBk6x4')], after='taimanov')
c('schev', 1800, E4B, 'Sicilian: Scheveningen', 'b', 'e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 e6',
  'The small center on d6 and e6 holds everything together. Black expands on the queenside.',
  ['…a6, …Qc7 and …b5', '…Nc6, …Be7 and …O-O', 'The break …d5 when White attacks on the wing'],
  'The Keres Attack 6.g4 is the most dangerous reply. Learn it first.',
  [],
  [v('Learn the Sicilian Scheveningen (Saint Louis Chess Club)', 'kmPf2mwFK2Y'), v('Scheveningen Variation – Theory (Hanging Pawns)', '8G9jKtm8Sds')], after='kan')
c('classical', 1700, E4B, 'Sicilian: Classical', 'b', 'e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 Nc6',
  'Both knights come out to their natural squares. Black keeps the choice between …e6, …e5 and …g6.',
  ['Richter-Rauzer 6.Bg5: …e6, …a6 and …Bd7', 'Against 6.Bc4: …Qb6 or …e6', 'Against 6.Be2: …e5'],
  'After Bg5 and Bxf6 the pawns are doubled. The bishop pair and the center make up for it.',
  [],
  [v('Introduction to the Classical Sicilian', 'L-Xn3iEgsEQ'), v('The Classical Sicilian Explained (GM Arnaudov)', '5O-2_-dnRrc')], after='schev')
c('portuguese', 1200, E4B, 'Scandinavian: Portuguese and Icelandic Gambits', 'b', 'e4 d5 exd5 Nf6',
  'Black leaves the pawn on d5 and develops quickly. Against c4 or d4 the game becomes sharp.',
  ['3.d4 Bg4: the Portuguese', '3.c4 e6: the Icelandic', '…Qxd5, …Nc6 and castling long'],
  'Black often plays a pawn down. Slow moves are punished more than in other openings.',
  [],
  [v('How to Play the Icelandic Gambit', 'XHPWs6ibt-c'), v('Portuguese Gambit', 'KW5sdQlCfks')],
  via=['d4 Bg4', 'c4 e6'], after='scandi')

c('englund', 900, D4B, 'Englund Gambit', 'b', 'd4 e5',
  'Black gives a pawn on move one and hopes for traps along the e1–a5 diagonal.',
  ['2.dxe5 Nc6 3.Nf3 Qe7', '…Qb4+ with a fork on b2 and f4', '…b6 and …Bb7 when the trap fails'],
  'The trap after 4.Bf4 Qb4+ 5.Bd2 Qxb2 works only against 6.Bc3?. After 6.Nc3 White is clearly better.',
  [],
  [v('The Englund Gambit (GothamChess)', 'w7r5mP6rw1w'), v('Englund Gambit: The Tricky Trap', '3d6qKMNHB2M')],
  via=['dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Bc3 Bb4 Qd2 Bxc3 Qxc3 Qc1#'], after='budapest')
c('albin', 1000, D4B, 'Albin Countergambit', 'b', 'd4 d5 c4 e5',
  'Black gives a pawn for a thorn on d4 that gets in White’s way.',
  ['3.dxe5 d4 and …Nc6', '…Be6 or …Bg4, …Qd7 and castling long', '…Nge7–g6 to win back the pawn on e5'],
  'The famous trap is 4.e3? Bb4+ 5.Bd2 dxe3!. Against 4.Nf3 and g3 Black has to work for the pawn.',
  [],
  [v('Crush the Queen’s Gambit: the Albin (GothamChess)', 'WU9ai7VYylk'), v('Chess Openings: Albin Counter Gambit', 'VDfjsMXlcek')],
  via=['dxe5 d4 Nf3 Nc6', 'dxe5 d4 e3 Bb4+ Bd2 dxe3 Bxb4 exf2+ Ke2 fxg1=N+'], after='englund')
c('chigorin', 1300, D4B, 'Chigorin Defense', 'b', 'd4 d5 c4 Nc6',
  'Black develops a piece instead of holding d5 with a pawn and plays for activity.',
  ['…Bg4 and …Bxf3', '…e5 to open the center', '…Bb4 and …Nge7'],
  'White gets the bishop pair and often a broad center. Black must hit it before it moves forward.',
  [],
  [v('Introduction to the Chigorin Defense (Hanging Pawns)', 'CASr3pqMjYk'), v('Learn to Play the Chigorin Defense!', 'CYxb9Mms2cQ')], after='albin')
c('hennig', 1500, D4B, 'Hennig-Schara Gambit', 'b', 'd4 d5 c4 e6 Nc3 c5 cxd5 cxd4',
  'Black gives a pawn in the Tarrasch and gets fast development and open files.',
  ['Qa4+ Bd7 Qxd4 exd5 Qxd5 Nc6 or …Nf6', '…Bc5, …Qe7 and castling long', 'Rooks on the d- and e-files'],
  'With careful play White gets the king to safety and keeps the pawn.',
  [],
  [v('The Von Hennig-Schara Gambit (Saint Louis Chess Club)', '7RnposC955A'), v('GM Ben Finegold’s Gambit Series: Hennig-Schara', 'poDbUajU0Wo')], after='tarrasch')
c('blumenfeld', 1500, D4B, 'Blumenfeld Gambit', 'b', 'd4 Nf6 c4 e6 Nf3 c5 d5 b5',
  'Black offers the b-pawn to break up the white center and then rolls forward with …d5.',
  ['6.dxe6 fxe6 7.cxb5 d5 with a strong center', '…Bd6 and …O-O', '…Bb7 on the long diagonal'],
  'White can also decline with 6.Bg5. Then Black needs …exd5 and …d6 or …h6. In both cases White is a little better.',
  [],
  [v('Blumenfeld Gambit', '2qJg3WaHVnw'), v('Blumenfeld Gambit for Black', 'p-cfJtxEzt8')],
  via=['dxe6 fxe6 cxb5 d5'], after='benko')
c('bogo', 1500, D4B, 'Bogo-Indian Defense', 'b', 'd4 Nf6 c4 e6 Nf3 Bb4+',
  'A check that develops a piece and avoids heavy theory. Black trades a bishop and builds on dark squares.',
  ['4.Bd2 Qe7 or …a5', '…d6 and …e5', '…b6 and …Bb7 against 4.Nbd2'],
  'After the trade White has more space. Put the pawns on dark squares, so that the light-squared bishop stays free.',
  [],
  [v('Introduction to the Bogo-Indian Defense (Hanging Pawns)', 'mfe1Jb22VHM'), v('Bogo-Indian Defense (GM Ben Finegold)', '3HqUziP4nhE')], after='qid')

# --- More gambits
c('halloween', 1000, E4, 'Halloween Gambit', 'w', 'e4 e5 Nf3 Nc6 Nc3 Nf6 Nxe5',
  'White gives a knight for one pawn and rolls the center forward. Black’s knights are chased back home.',
  ['d4 and e5 or d5 with tempo', 'Bc4 and Qf3 against f7', 'Castle and open files before Black is developed'],
  'Objectively White does not have enough for the knight. Black should give material back with …d5 and develop.', [],
  [v('The Halloween Gambit Explained (Remote Chess Academy)', 'Ce219v1r-Gk')],
  via=['Nxe5 d4 Ng6 e5 Ng8 Bc4', 'Nxe5 d4 Nc6 d5'], after='fourkn')
c('belgrade', 1300, E4, 'Belgrade Gambit', 'w', 'e4 e5 Nf3 Nc6 Nc3 Nf6 d4 exd4 Nd5',
  'Instead of taking back on d4, the knight jumps to d5 and offers the pawn on e4.',
  ['5…Nxe4 6.Qe2 with pressure on the e-file', 'Bf4 or Bg5 with quick castling', 'Nxd4 when Black declines'],
  '5…Be7 is a calm answer that gives Black an easy game. Do not expect more than equality there.', [],
  [v('Mastering the Belgrade Gambit (Daniel Naroditsky)', 'Ov4J-FZWoQg'), v('Belgrade Gambit: No-Nonsense Beginner Guide', 'mu51paDPkm0')],
  via=['Nxe4 Qe2'], after='halloween')
c('cochrane', 1200, E4, 'Against the Petrov: Cochrane Gambit', 'w', 'e4 e5 Nf3 Nf6 Nxe5 d6 Nxf7',
  'White gives the knight for two pawns and drags the king into the open. The center pawns do the rest.',
  ['d4, Bc4 or Bd3 and O-O', 'f4 and e5 to roll forward', 'Keep the queens on the board'],
  'There is no quick mate. White plays for long-term pressure, and exact defense leaves Black a little better.', [],
  [v('Petrov Defense, Cochrane Gambit (Hanging Pawns)', '2NaoyOCfkEg'), v('The Cochrane Gambit (ChessDojo)', 'JtivHvFEXGg')],
  via=['Kxf7 d4 c5', 'Kxf7 d4 g6', 'Kxf7 d4 Be7', 'Kxf7 d4 Qe8', 'Kxf7 d4 Nxe4 Qh5+', 'Kxf7 d4 d5', 'Kxf7 d4 Bg4'], after='belgrade')
c('maxlange', 1300, E4, 'Max Lange Attack', 'w', 'e4 e5 Nf3 Nc6 Bc4 Nf6 d4 exd4 O-O Bc5 e5',
  'White castles, gives the d-pawn and opens the e-file against a king that is still in the center.',
  ['6…d5 7.exf6 dxc4 8.Re1+ Be6 9.Ng5', 'Qg4 or Nc3–e4 with threats on e6 and f6', 'fxg7 to open the king'],
  'The main line is long and forced. Learn it well: whoever forgets a move first usually loses.', [],
  [v('How To Win Fast with the Max Lange (Saint Louis Chess Club)', '2KfFD0o67T4'), v('Win with the Max Lange Attack (Alex Astaneh)', 'ANMtfrKRQsY')],
  via=['d5 exf6 dxc4 Re1+ Be6 Ng5 Qd5', 'd5 exf6 dxc4 Re1+ Be6 Ng5 g6', 'd5 exf6 dxc4 Re1+ Kf8', 'd5 exf6 dxc4 Re1+ Be6 Ng5 Qxf6', 'Ng4', 'Ne4', 'Ng8'], after='fried')
c('nakhmanson', 1100, E4, 'Nakhmanson Gambit', 'w', 'e4 e5 Nf3 Nc6 Bc4 Nf6 d4 exd4 O-O Nxe4 Nc3',
  'A second offer after d4: the knight steps onto a square where it can be taken twice, and lines open at lightning speed.',
  ['6…dxc3 7.Bxf7+ Kxf7 8.Qd5+ wins the knight back', '6…Nxc3 7.bxc3 with open lines', 'Re1 and Bg5 against the king in the center'],
  'With calm defense Black keeps the extra material. The gambit shines in quick games.', [],
  [v('The Nakhmanson Gambit (Eric Rosen)', 'tl6_137sqsM'), v('The Most Aggressive Gambit You’ve Never Heard Of (Jonathan Schrantz)', 'cdXzaUZAPGE')],
  via=['dxc3 Bxf7+ Kxf7 Qd5+ Ke8', 'dxc3 Bxf7+ Kxf7 Qd5+ Kf6', 'dxc3 Bxf7+ Kxf7 Qd5+ Kg6', 'Nxc3 bxc3 d5', 'Nxc3 bxc3 Be7', 'Nxc3 bxc3 dxc3', 'Be7', 'Nd6', 'Nf6', 'f5'], after='maxlange')
c('jerome', 600, E4, 'Jerome Gambit', 'w', 'e4 e5 Nf3 Nc6 Bc4 Bc5 Bxf7+',
  'Two pieces for two pawns and a king on the run. A famous joke opening from the 19th century.',
  ['4…Kxf7 5.Nxe5+ Nxe5 6.Qh5+', 'Qxe5 and Qd5+ to win a piece back', 'd4 and f4 with a pawn roller'],
  'This is unsound: a careful opponent wins with the extra piece. Play it for fun and to practise attacking.', [],
  [v('Jerome Gambit: Lecture by GM Ben Finegold', 'tQOmzZ7cuaM'), v('Chess Openings: Jerome Gambit', 'pxRQm7nbOfc')],
  via=['Kxf7 Nxe5+ Nxe5 Qh5+ Ng6 Qd5+', 'Kxf7 Nxe5+ Nxe5 Qh5+ Ke6 Qf5+', 'Kxf7 Nxe5+ Nxe5 Qh5+ g6 Qxe5', 'Kxf7 Nxe5+ Nxe5 Qh5+ Kf8 Qxe5', 'Kxf7 Nxe5+ Ke8', 'Kxf7 Nxe5+ Kf8', 'Kf8', 'Ke7'], after='nakhmanson')
c('urusov', 1000, E4, 'Urusov Gambit', 'w', 'e4 e5 Bc4 Nf6 d4',
  'White opens the center at once. If Black grabs on e4 as well, the queen lands on d4 and everything points at the king.',
  ['3…exd4 4.Nf3 Nxe4 5.Qxd4', 'Bg5, Nc3 and O-O-O', 'Qh4 and Bd3 against the castled king'],
  '4…Nc6 leads to the Two Knights with 4.d4, so know that position as well.', [],
  [v('The Urusov Gambit (Saint Louis Chess Club)', 'dxUuueHFfFs'), v('The Urusov Gambit (Volclus)', 'zM3JhjjjVJE')],
  via=['exd4 Nf3 Nxe4 Qxd4'], after='bishop')
c('boden', 900, E4, 'Boden-Kieseritzky Gambit', 'w', 'e4 e5 Bc4 Nf6 Nf3 Nxe4 Nc3',
  'A pawn for a big lead in development. White is ready to castle and threatens Nxe5.',
  ['4…Nxc3 5.dxc3 f6 and then Nh4 or O-O', 'f4 to open the f-file', 'Qh5+ whenever g6 is weak'],
  '4…Nc6 gives the pawn back and is simple for Black.', [],
  [v('Boden-Kieseritzky Gambit (Remote Chess Academy)', 'HyPy_tF33hk'), v('Enjoy the Stafford Gambit? Try this opening! (Eric Rosen)', 'jMTWY6ra9Kw')],
  via=['Nxc3 dxc3 f6 O-O d6', 'Nxc3 dxc3 f6 O-O Nc6', 'Nxc3 dxc3 f6 O-O Qe7', 'Nxc3 dxc3 Nc6', 'Nxc3 dxc3 d6', 'Nxc3 dxc3 c6', 'Nc6', 'Nd6', 'Nf6'], after='urusov')
c('kbg', 1000, E4, 'King’s Bishop Gambit', 'w', 'e4 e5 f4 exf4 Bc4',
  'White allows the check on h4 on purpose: the king goes to f1 and the black queen will lose time.',
  ['3…Qh4+ 4.Kf1 and Nf3 with tempo', 'd4 and Bxf4', 'Nc3–d5 against c7'],
  '3…Nf6 and an early …d5 are the healthy replies for Black.', ['John Shaw: The King’s Gambit (2013)'],
  [v('Bishop’s Gambit (Hanging Pawns)', 'eN-NroFECXo'), v('Bishop’s Gambit (thechesswebsite)', '8S8IEH20E3I')],
  via=['Qh4+ Kf1', 'Nf6 Nc3'], after='kg')
c('kiese', 1400, E4, 'King’s Gambit: Kieseritzky Gambit', 'w', 'e4 e5 f4 exf4 Nf3 g5 h4 g4 Ne5',
  'White breaks up Black’s pawn chain with h4 before it stands firm. The knight sits proudly on e5.',
  ['d4 and Bxf4', 'Bc4 against f7', 'Nxg4 at the right moment'],
  '5…Nf6 and 5…d6 are both fully playable for Black. White has compensation, not an advantage.', ['John Shaw: The King’s Gambit (2013)'],
  [v('Kieseritzky Gambit (Hanging Pawns)', 'W95kZQLc7zA'), v('Kieseritzky Gambit (thechesswebsite)', '8jO9W_9pZI8')],
  via=['Nf6 Bc4 d5 exd5'], after='kbg')
c('muzio', 1200, E4, 'King’s Gambit: Muzio Gambit', 'w', 'e4 e5 f4 exf4 Nf3 g5 Bc4 g4 O-O',
  'White simply castles and leaves the knight hanging. The open f-file is worth a lot.',
  ['5…gxf3 6.Qxf3 Qf6 7.e5', 'd3, Bxf4 and Nc3–d5', 'Bxf7+ in the wildest lines'],
  'A whole piece is gone. If the attack stops, the game is lost, so bring every piece with tempo.', ['John Shaw: The King’s Gambit (2013)'],
  [v('Muzio Gambit: Handle with care! (Hanging Pawns)', 'DsHY5EBiyIs'), v('Muzio Gambit: Mainlines and Plans (Chessfactor)', 'yBSEB2SeFXE')],
  via=['gxf3 Qxf3 Qf6 e5 Qxe5'], after='kiese')
c('allgaier', 1300, E4, 'Vienna: Hamppe-Allgaier Gambit', 'w', 'e4 e5 Nc3 Nc6 f4 exf4 Nf3 g5 h4 g4 Ng5',
  'The knight goes to g5 and is given for the pawn on f7. The black king never finds a quiet home.',
  ['6…h6 7.Nxf7 Kxf7 8.d4', 'Bxf4 and Bc4+', 'O-O with an open f-file'],
  '8…d5 is the best defense and gives a pawn back for development.', [],
  [v('The Marvelous Hamppe-Allgaier Gambit', 'VcnJtGToerQ'), v('Allgaier Gambit (thechesswebsite)', 'JoiOA1On5VM')],
  via=['h6 Nxf7 Kxf7 d4 d5', 'h6 Nxf7 Kxf7 d4 f3', 'h6 Nxf7 Kxf7 d4 d6', 'h6 Nxf7 Kxf7 d4 Nf6', 'd5', 'Ne5', 'f6'], after='viennag')
c('wingfr', 900, E4, 'Against the French: Wing Gambit', 'w', 'e4 e6 Nf3 d5 e5 c5 b4',
  'The b-pawn lures the c-pawn away. Without it White’s center with d4 and e5 stands firm.',
  ['4…cxb4 5.a3 and then d4', 'Bd3, O-O and an attack on the kingside', 'Pressure on the open a-file'],
  'Black gets the d5–c4 squares for the pieces. Without an attack White is just a pawn down.', [],
  [v('Attack With the French Wing Gambit (Chess Boot Camp)', 'ekik812UhT8'), v('Wing Gambit against French and Sicilian (GothamChess)', 'LMBF4FGzDD4')],
  via=['cxb4 a3'], after='milner')
c('ortho', 800, E4, 'Against the French: Orthoschnapp Gambit', 'w', 'e4 e6 c4 d5 cxd5 exd5 Qb3',
  'A trappy surprise: the queen eyes b7 and f7, and the pawn on e4 is bait.',
  ['4…dxe4 5.Bc4 with a double threat on f7', 'Nc3–d5 or Nxe4', 'd3 to open more lines'],
  'After 5…Qe7 or 5…Qd7 Black holds. White then needs quick development.', [],
  [v('The Orthoschnapp Gambit (Eric Rosen)', 'WEy6DtVBNLM'), v('The Orthoschnapp Gambit Explained (Jonathan Schrantz)', '8zNOJ-xOZNs')],
  via=['dxe4 Bc4 Qe7', 'dxe4 Bc4 Qd7', 'dxe4 Bc4 Qf6', 'dxe4 Bc4 Nh6', 'd4', 'Nf6', 'c6'], after='wingfr')
c('duhm', 900, E4, 'Against the French: Diemer-Duhm Gambit', 'w', 'e4 e6 d4 d5 c4',
  'White strikes twice in the center and offers the e-pawn, much like in the Blackmar-Diemer Gambit.',
  ['3…dxe4 4.Nc3 Nf6 5.f3', 'a3 to question a bishop on b4', 'Bd3, O-O and the open f-file'],
  'Black’s …c5 or …Bb4 are good answers. Watch the pawn on d4.', [],
  [v('Diemer-Duhm Gambit: Crush the French Defense', '9PzaegDR-Ls'), v('Diemer-Duhm Gambit, Anti-French Secret Weapon (Chess Boot Camp)', '43C775FByZo')],
  via=['dxe4 Nc3 Nf6 f3', 'dxe4 Nc3 Bb4', 'dxe4 Nc3 c5', 'dxe4 Nc3 Nf6 f3 exf3 Nxf3', 'dxe4 Nc3 Nf6 f3 Bb4', 'dxc4', 'Nf6', 'c6'], after='ortho')
c('hillbilly', 700, E4, 'Against the Caro-Kann: Hillbilly Attack', 'w', 'e4 c6 Bc4 d5 Bb3',
  'The bishop goes to c4 although …d5 hits it. If Black takes on e4, the queen comes to h5.',
  ['3…dxe4 4.Qh5 threatens mate on f7', 'Qe2 or Nc3 to win the pawn back', 'Nge2 or Nh3 and O-O'],
  'After 4…e6 nothing is attacked any more, and Black’s position is sound. A weapon for quick games.', [],
  [v('Winning with the Hillbilly Attack (Miodrag Perunovic)', 'xejiDIlHlYA'), v('The Hillbilly Attack and how to refute it (Hanging Pawns)', '-Sri7x0cwT8')],
  via=['dxe4 Qh5'], after='fantasy')
c('tennison', 700, E4, 'Against the Scandinavian: Tennison Gambit', 'w', 'e4 d5 Nf3',
  'White leaves the e-pawn and jumps to g5. One careless move by Black costs the queen.',
  ['2…dxe4 3.Ng5 Nf6 4.d3', '4…exd3 5.Bxd3 h6? 6.Nxf7! Kxf7 7.Bg6+ wins the queen', 'Nc3 and Qe2 to win the pawn back'],
  'After 3…e5 or a calm …e6 Black is simply better. It lives from surprise.', [],
  [v('Tennison Gambit Chess Trap (Remote Chess Academy)', 'zezHPxg-zCc'), v('Intercontinental Ballistic Missile Gambit (GothamChess)', 'yc91zIltxIo')],
  via=['dxe4 Ng5 Nf6 d3 exd3 Bxd3 h6 Nxf7'], after='hillbilly')
c('staunton', 1100, D4, 'Against the Dutch: Staunton Gambit', 'w', 'd4 f5 e4',
  'White opens the center at once and uses the weakened diagonal to the black king.',
  ['2…fxe4 3.Nc3 Nf6 4.Bg5', 'f3 to open the f-file, or d5', 'Qd2 and O-O-O'],
  'Do not hurry to win the pawn back. Development matters more.', [],
  [v('Staunton Gambit (Hanging Pawns)', 'zoATbKixNPg'), v('My Fiery Antidote against the Dutch Defense (Chess Harbour)', 'KGBmTWG9mec')],
  via=['fxe4 Nc3 Nf6 Bg5'], after='bdg')
c('marshsemi', 1700, D4, 'Against the Semi-Slav: Marshall Gambit', 'w', 'd4 d5 c4 e6 Nc3 c6 e4',
  'White gives a pawn or two and gets the dark squares. The black king stays in the center for a long time.',
  ['4…dxe4 5.Nxe4 Bb4+ 6.Bd2 Qxd4 7.Bxb4 Qxe4+ 8.Be2', 'Bd6 to keep the king from castling', 'Qd6 or Qd2 and O-O-O'],
  'Black may also stop with 5…Nf6. Learn both, as they lead to very different games.', [],
  [v('Marshall Gambit Madness (Saint Louis Chess Club)', 'Lvi3O2HknCQ'), v('The Marshall Gambit in Action (GingerGM)', 'bELbe_ZAqEw')],
  via=['dxe4 Nxe4 Bb4+ Bd2 Qxd4 Bxb4 Qxe4+ Be2'], after='slavw')
c('geller', 1500, D4, 'Against the Slav: Geller Gambit', 'w', 'd4 d5 c4 c6 Nf3 Nf6 Nc3 dxc4 e4',
  'White lets Black keep the pawn on c4 and takes the whole center instead.',
  ['5…b5 6.e5 Nd5 7.a4', 'Ng5 and Qf3 or Qh5', 'Ne4–d6 with a knight in the heart of the position'],
  'Black’s queenside pawns are dangerous in an endgame. Keep the initiative and the queens.', [],
  [v('Smash the Slav Defense with the Geller Gambit (Jonathan Schrantz)', 'raXWercdp6c'), v('The Geller Gambit (GM Ben Finegold)', 'qStqvbUdXVo')],
  via=['b5 e5 Nd5 a4 e6', 'b5 e5 Nd5 a4 Nxc3', 'b5 e5 Nd5 a4 Bf5', 'b5 e5 Nd5 a4 h6', 'b5 e5 Ne4', 'Bg4', 'e6', 'b5 e5 Nd5 a4 a6'], after='marshsemi')
c('lisitsin', 1200, FL, 'Against the Dutch: Lisitsin Gambit', 'w', 'Nf3 f5 e4',
  'The Staunton idea without d4: after the capture the knight goes to g5 and d3 opens the center.',
  ['2…fxe4 3.Ng5 and then d3', 'Bd3 or Bxd3 aiming at h7', 'Qh5+ when g6 is weak'],
  '3…e5 and 3…d5 are the critical answers.', [],
  [v('Beat the Dutch! Lisitsyn Gambit (Milan Jocev)', '3UP5Kp_r0wE'), v('Improved Lisitsin Gambit (US Chess)', 'hCmxtThhkAQ')],
  via=['fxe4 Ng5 d5', 'fxe4 Ng5 e5', 'fxe4 Ng5 Nf6', 'fxe4 Ng5 Nc6', 'd6', 'Nf6', 'e6'], after='reti')
c('grob', 800, FL, 'Grob Attack and Grob Gambit', 'w', 'g4',
  'White offers the g-pawn to pull the bishop from c8 away from b7. The bishop on g2 then rules the long diagonal.',
  ['1…d5 2.Bg2 Bxg4 3.c4', 'Qb3 with a double attack on b7 and d5', 'h3 when the pawn is not taken'],
  'The kingside is weak for the whole game, and Black is better with calm play. Do not castle there without thought.', [],
  [v('Grob’s Attack Explained (Remote Chess Academy)', 'OSk3cTszyZs'), v('Grob Gambit Opening Theory (KeSetoKaiba)', 'ZJmfzpoThS8')],
  via=['d5 Bg2 Bxg4 c4'], after='sokolski')
c('from', 900, FL, 'Against the Bird: From’s Gambit', 'b', 'f4 e5',
  'Black gives a pawn and gets a bishop on d6 that looks straight at h2 and g3.',
  ['2.fxe5 d6 3.exd6 Bxd6', '…Qh4+ and …Bxg3+ is already a threat', '…g5–g4 to chase the knight from f3'],
  'White can play 2.e4 and reach a King’s Gambit. Be ready for that.', [],
  [v('From’s Gambit (Hanging Pawns)', '4fXvAdX8pqo'), v('Beat the Bird Fast with From’s Gambit', 'paKcxNelAfs')],
  via=['fxe5 d6 exd6 Bxd6 Nf3 g5'], after='bird')
c('rousseau', 900, E4B, 'Against the Italian: Rousseau Gambit', 'b', 'e4 e5 Nf3 Nc6 Bc4 f5',
  'A King’s Gambit for Black against the Italian Game. The f-file opens for the rook.',
  ['4.exf5 e4 to drive the knight away', '4.d3 Nf6 with a fight for the center', '…d5 with tempo on the bishop'],
  'The bishop on c4 stops short castling. White is better after 4.d3 or 4.d4.', [],
  [v('Learn the Rousseau Gambit (ChesswithAkeem)', 'M6EikbGwEOk'), v('Rousseau Gambit Opening Traps (Remote Chess Academy)', 'ATAaIYUDQ7E')],
  via=['d3 Nf6'], after='traxler')
c('shilling', 500, E4B, 'Against the Italian: Blackburne Shilling Gambit', 'b', 'e4 e5 Nf3 Nc6 Bc4 Nd4',
  'A pure trap: the pawn on e5 looks free, but the queen on g5 hits the knight and g2 at the same time.',
  ['4.Nxe5 Qg5 5.Nxf7 Qxg2 6.Rf1 Qxe4+ 7.Be2 Nf3 is mate', '…c6 and …d5 if White does not bite', '…Nxf3+ and calm development'],
  'After 4.Nxd4 exd4 or 4.O-O Black has only lost time. Use it as a surprise, not as a main weapon.', [],
  [v('The tricky Blackburne Shilling Opening Trap (Chess Vibes)', 'FTldqwrt504'), v('Blackburne Shilling Gambit (Chess Talk)', 'fjz_P-ceCt0')],
  via=['Nxe5 Qg5 Nxf7 Qxg2 Rf1 Qxe4+ Be2 Nf3#'], after='rousseau')
c('calabrese', 800, E4B, 'Against the Bishop’s Opening: Calabrese Countergambit', 'b', 'e4 e5 Bc4 f5',
  'Black hits e4 on move two and wants quick piece play. One of the oldest countergambits.',
  ['3.exf5 Nf6 and then …d5 with tempo', '3.d3 Nf6 with development', '…c6 and …d5'],
  'White is better after 3.d3 followed by f4 or Nf3. Black’s king needs care on the open diagonals.', [],
  [v('Calabrese Countergambit (thechesswebsite)', 'iGqWsB9RV_o'), v('Calabrese Counter Gambit (Chess Boot Camp)', 'HTnH3PNVr3U')],
  via=['d3 Nf6', 'exf5 Nf6', 'Nc3 Nf6', 'Nf3', 'd4', 'Bxg8 Rxg8'], after='shilling')
c('philctr', 1100, E4B, 'Philidor Countergambit', 'b', 'e4 e5 Nf3 d6 d4 f5',
  'Philidor’s own idea, also played by Morphy: Black attacks e4 at once instead of defending e5.',
  ['4.dxe5 fxe4 5.Ng5 d5', '…Bc5 and …Nh6 aiming at f2', 'A strong pawn on e4'],
  'White is clearly better after 4.Bc4 or 4.Nc3. Know these two answers before you play it.', [],
  [v('Paul Morphy’s Philidor Countergambit (ChessNetwork)', 'yOHadvFWP_Q'), v('The Philidor Counter Gambit (PowerPlayChess)', 'cY4qdkiQY_U')],
  via=['dxe5 fxe4 Ng5 d5', 'Bc4', 'Nc3', 'exf5', 'Nxe5'], after='philidor')
c('colorado', 1000, E4B, 'Nimzowitsch: Colorado Countergambit', 'b', 'e4 Nc6 Nf3 f5',
  'Black gives the f-pawn and builds a center with …d5 while the bishop comes to f5.',
  ['3.exf5 d5 4.d4 Bxf5', '…Qd6 and …O-O-O', '…e5 to open the center'],
  'White is better with natural moves such as Bb5. The king is safest on the queenside.', [],
  [v('Learn to Play the Colorado Gambit (The Chess Giant)', 'SxoJG4dZgVw'), v('Colorado Gambit in 10 Minutes (KaspaChess)', 'IqYoNLRK7R8')],
  via=['exf5 d5'], after='odd')
c('fajaro', 1200, D4B, 'Budapest: Fajarowicz Gambit', 'b', 'd4 Nf6 c4 e5 dxe5 Ne4',
  'The knight goes to e4 instead of g4. Black develops fast and sets traps around d2 and b4.',
  ['…Bb4+ and …Qe7', '…d6 to open lines, even for a second pawn', '…Nc5 when the knight is attacked'],
  '4.a3 is the best answer and takes away the check on b4.', ['Viktor Moskalenko: The Fabulous Budapest Gambit (2007)'],
  [v('Win Fast with the Fajarowicz Gambit (Jonathan Schrantz)', '7QNPWtVKaNg'), v('Fajarowicz Gambit (thechesswebsite)', 'QxAwSA79Bkw')], after='budapest')
c('charlick', 900, D4B, 'Hartlaub-Charlick Gambit', 'b', 'd4 e5 dxe5 d6',
  'Black does not try to win the pawn back but opens lines for both bishops.',
  ['3.exd6 Bxd6 with quick castling', '…Nf6, …O-O and …Re8', '…Qe7 and …Nc6 with pressure on the e-file'],
  'It is a real pawn. White is better after 3.Nf3 as well, so do not trade pieces for nothing.', [],
  [v('Aggressive Englund Gambit Line (Remote Chess Academy)', 'Lp8meubsfDI'), v('How to Play the Charlick Gambit (The Chess Giant)', 'mJfIUtGnKWQ')],
  via=['exd6 Bxd6'], after='englund')

# ---------------------------------------------------------------- answers to what the opponent may choose
c('vpetrov', 1000, E4, 'Against the Petrov: Main line', 'w', 'e4 e5 Nf3 Nf6',
  'Black copies you. Take on e5, step back in time and use the extra tempo to develop.',
  ['3.Nxe5 d6 4.Nf3 Nxe4 5.d4, then Bd3 and O-O', 'c4 to shake the knight on e4', 'Re1 and Nc3 against the open e-file'],
  'If Black copies once too often with 3…Nxe4, then 4.Qe2 Nf6 5.Nc6+ wins the queen.', [],
  [v('How To Punish The Copycat Opening (Remote Chess Academy)', 'wRLpQ4VSAJ0'), v('Magnus Carlsen Teaches How to Break the Petrov Defense', 'drWO6Dmyrwc')],
  via=['Nxe5 d6 Nf3 Nxe4 d4'], after='cochrane')
c('vphilidor', 700, E4, 'Against the Philidor', 'w', 'e4 e5 Nf3 d6',
  'Black protects e5 but shuts in the bishop on f8. Open the center while you are ahead in development.',
  ['3.d4 exd4 4.Nxd4 with more space', 'Nc3, Bc4 or Be2, O-O', 'Be3, Qd2 and O-O-O if you want to attack'],
  '3…Bg4 is a mistake: 4.dxe5 Bxf3 5.Qxf3 dxe5 6.Bc4 and then Qb3 hits f7 and b7, as in Morphy’s Opera Game.', [],
  [v('How to BEAT the Philidor Defense (ChessGeek)', 'nS2vhQR-8wQ'), v('Philidor Defense, Top Theory Speedrun (GM Naroditsky)', '6nEI2p3ftgk')],
  via=['d4 exd4 Nxd4'], after='vpetrov')
c('vscandi', 600, E4, 'Against the Scandinavian', 'w', 'e4 d5',
  'Take the pawn and chase the queen. Every move she makes is a move Black does not spend on development.',
  ['2.exd5 Qxd5 3.Nc3 with tempo, then d4 and Nf3', 'Bc4 or Bd3, O-O', 'After 2…Nf6 simply 3.d4 and develop'],
  'After 2…Nf6 do not hold on to the pawn at any price. 3.c4 lets Black open the game with 3…e6 or 3…c6.', [],
  [v('Learn to Beat the Scandinavian Defense (Remote Chess Academy)', '-kC7psyKG0s'), v('How to WIN against the Scandinavian Defense (Alex Astaneh)', 'lYTOXN3vR6M')],
  via=['exd5 Qxd5 Nc3 Qa5 d4', 'exd5 Nf6 d4'], after='hillbilly')
c('valekhine', 1000, E4, 'Against the Alekhine', 'w', 'e4 Nf6',
  'Black invites your pawns forward to attack them later. Take the space, but only as much as you can protect.',
  ['2.e5 Nd5 3.d4 d6 4.Nf3', 'Be2, O-O and c4 when the knight can be chased usefully', 'Keep the pawn on e5 as long as it cramps Black'],
  'The Four Pawns Attack with c4 and f4 takes even more room, but one slip and the center falls apart.', [],
  [v('How to Beat the Alekhine’s Defense (the chess nerd)', 'cINw6sqwkxc'), v('How to WIN against the Alekhine Defense (Alex Astaneh)', 'p8rQyTUWyW0')],
  via=['e5 Nd5 d4 d6 Nf3'], after='tennison')
c('vpirc', 1000, E4, 'Against the Pirc: 150 Attack', 'w', 'e4 d6',
  'A simple plan that works again and again: trade the bishop on g7 and push the h-pawn.',
  ['d4, Nc3, Be3, Qd2', 'Bh6 to trade the bishop that guards the king', 'O-O-O and h4–h5'],
  'The knight may jump to g4 and hit the bishop on e3. Answer with Bg5, or prevent it with f3.', [],
  [v('150 Attack, Pirc Defense Theory (Hanging Pawns)', 'rHOZ65s-IlY'), v('How to CRUSH the Pirc with the 150 Attack (IM Michael Rahal)', '9Uet57KThJE')],
  via=['d4 Nf6 Nc3 g6 Be3 Bg7 Qd2'], after='valekhine')
c('vmodern', 1000, E4, 'Against the Modern', 'w', 'e4 g6',
  'Black gives you the whole center for now. Take it, develop behind it and attack as against the Pirc.',
  ['d4, Nc3, Be3, Qd2', 'f3 or Nf3, then O-O-O', 'h4–h5 if Black castles short'],
  'Black hits the center late with …c5, …e5 or …b5–b4. Finish your development before you attack.', [],
  [v('Win QUICKLY Against the Modern Defense (GM Benjamin Bok)', 'vIp3mlwbZ2o'), v('Crushing The Modern Defense (GM Naroditsky)', 'iCtRgphJ3_8')],
  via=['d4 Bg7 Nc3 d6 Be3'], after='vpirc')
c('valbin', 1000, D4, 'Against the Albin Countergambit', 'w', 'd4 d5 c4 e5',
  'Black gives a pawn for a wedge on d4. Take the pawn, then surround the wedge.',
  ['3.dxe5 d4 4.Nf3 Nc6 5.g3', 'Bg2, O-O and Nbd2–b3 against d4', 'b4 to gain space on the queenside'],
  'Never 4.e3: after 4…Bb4+ 5.Bd2 dxe3 6.Bxb4 exf2+ 7.Ke2 fxg1=N+ Black wins. That is the Lasker Trap.', [],
  [v('How to Beat the Albin Counter Gambit (ChessDawg)', '9kvnWML2MLo'), v('How to Easily Defeat The Albin Counter Gambit (Miodrag Perunovic)', 'w1gAUm_1u-M')],
  via=['dxe5 d4 Nf3 Nc6 g3', 'dxe5 d4 Nf3 Nc6 g3 Bg4 Bg2 Qd7 O-O O-O-O', 'dxe5 d4 Nf3 Nc6 g3 Be6 Nbd2', 'dxe5 d4 Nf3 c5 e3'], after='slavw')
c('vbenoni', 1300, D4, 'Against the Modern Benoni', 'w', 'd4 Nf6 c4 c5 d5 e6',
  'You have more pawns in the center, Black has more on the queenside. Your goal is the break e5.',
  ['Nc3, cxd5, e4, h3, Nf3 and Bd3', 'Nd2–c4 against the pawn on d6', 'e5 as soon as it is prepared'],
  'Black lives from …b5 and from pressure on e4. Look at both before every move.', [],
  [v('Beating The Modern Benoni Defense (Coach Kestony)', 'lIaAUT9MZ2A'), v('A Road Map Within the Modern Benoni (GM Yasser Seirawan)', 'RwqrGD32L1I')],
  via=['Nc3 exd5 cxd5 d6 e4 g6 h3 Bg7 Nf3 O-O Bd3 Re8 O-O', 'Nc3 exd5 cxd5 d6 e4 g6 h3 Bg7 Nf3 O-O Bd3 b5 Nxb5 Re8 O-O', 'Nc3 exd5 cxd5 d6 e4 g6 h3 Bg7 Nf3 O-O Bd3 a6 a4 Nbd7 O-O Re8 Re1', 'Nc3 exd5 cxd5 d6 e4 g6 h3 Bg7 Nf3 O-O Bd3 Na6 O-O Nb4 Bb1', 'Nc3 exd5 cxd5 d6 e4 g6 h3 Bg7 Nf3 O-O Bd3 Nh5 O-O'], after='vnimzo')
c('vbenko', 1200, D4, 'Against the Benko Gambit', 'w', 'd4 Nf6 c4 c5 d5 b5',
  'Black gives a pawn for long pressure on the a- and b-files. Take it, castle and close the files.',
  ['4.cxb5 a6 5.bxa6', 'Nc3, e4 and a safe king', 'A knight or a pawn on b5 blocks the file'],
  'Being a pawn up does not win by itself here. First finish your development, then think about the extra pawn.', [],
  [v('How to beat the Benko (PowerPlayChess)', '2_R_RkU68xs'), v('Taking Down the Benko Gambit (GM Naroditsky)', 'CXvo1dMF1Qs')],
  via=['cxb5 a6 bxa6'], after='vbenoni')
c('vbudapest', 900, D4, 'Against the Budapest Gambit', 'w', 'd4 Nf6 c4 e5',
  'Take the pawn, develop and give it back at the right moment. You keep more space.',
  ['3.dxe5 Ng4 4.Bf4 Nc6 5.Nf3 Bb4+ 6.Nbd2', 'e3, Be2, O-O', 'a3 to win the bishop pair'],
  'After 6…Qe7 play 7.e3. If you play 7.a3 Ngxe5 and take the bishop with 8.axb4, 8…Nd3 is mate.', [],
  [v('How to WIN against the BUDAPEST DEFENSE (Alex Astaneh)', '6v--0m2k8t8'), v('Crush the Budapest Gambit (Coach Kestony)', 'ttGSYF395Sw')],
  via=['dxe5 Ng4 Bf4 Nc6 Nf3 Bb4+ Nbd2 Qe7 e3'], after='vbenko')
c('vdutch', 1000, D4, 'Against the Dutch: Fianchetto', 'w', 'd4 f5',
  'The bishop on g2 controls e4 and makes the black attack much harder. Solid and good at every level.',
  ['g3, Bg2, Nf3, O-O, c4', 'Against the Stonewall: b3 and Ba3 to trade the good bishop', 'Against …g6: Nc3 and d5'],
  'Black wants …e5. Make it difficult, and look for e4 yourself.', [],
  [v('Beat the Dutch Defense EASILY (Jozarov’s chess channel)', 'UoKEwchWX9U')],
  via=['g3 Nf6 Bg2'], after='bdg')
c('venglund', 500, D4, 'Against the Englund Gambit', 'w', 'd4 e5',
  'It is a trap, not an opening. If you know five moves, you are simply much better.',
  ['2.dxe5 Nc6 3.Nf3 Qe7 4.Bf4 Qb4+ 5.Bd2 Qxb2 6.Nc3', 'Rb1 chases the queen', 'Nb5 or Nd5 against c7'],
  'After 5…Qxb2 never play 6.Bc3: 6…Bb4 7.Qd2 Bxc3 8.Qxc3 Qc1 is mate.', [],
  [v('Beat the Englund Gambit as White (Remote Chess Academy)', 'YF1qv3UYIRQ'), v('Ending the Englund Gambit (GM Naroditsky)', 'vrZ3WwAXBsQ')],
  via=['dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2 Nc3'], after='staunton')
c('vevans', 1000, E4B, 'Against the Evans Gambit', 'b', 'e4 e5 Nf3 Nc6 Bc4 Bc5 b4',
  'Take the pawn, keep the center closed for a moment and give the pawn back when it helps you.',
  ['4…Bxb4 5.c3 Ba5 6.d4 d6', '…Bb6, …Nf6 and castle', '…d5 to hit the bishop on c4'],
  'White aims at f7. When the queen comes to b3, protect the pawn with …Qd7 or …Qe7.', [],
  [v('Evans Gambit For Black (Remote Chess Academy)', 'IIk9cSl6VLA'), v('Facing The Evans Gambit With Black (Molton)', 'zGxUAnjSRa0')],
  via=['Bxb4 c3 Ba5 d4 d6', 'Bxb4 c3 Ba5 d4 d6 Qb3 Qd7 dxe5 Bb6', 'Bxb4 c3 Ba5 d4 d6 O-O Bb6 dxe5 dxe5', 'Bxb4 c3 Ba5 Qb3 Qe7'], after='traxler')
c('vcatalan', 1500, D4B, 'Against the Catalan', 'b', 'd4 Nf6 c4 e6 g3',
  'Take on c4. While White wins the pawn back, you gain time for the queenside.',
  ['…d5, …Be7, …O-O, …dxc4', '…a6 and …b5, then …Bb7', '…c5 to free your game'],
  'The bishop on g2 looks at b7 and a8. Before …b5, check what happens after Ne5 or a4.', [],
  [v('Easy Repertoire for Black Against the Catalan (GM Alex Colovic)', 'RIMMkA-MNgM'), v('Beat the Catalan Opening with Black (Coach Kestony)', '_iQz_hdaNMs')],
  via=['d5 Bg2 Be7 Nf3 O-O O-O dxc4'], after='vlondon')
c('vtromp', 1000, D4B, 'Against the Trompowsky', 'b', 'd4 Nf6 Bg5',
  'Jump to e4 and ask the bishop where it wants to go. After that, hit d4 with …c5.',
  ['2…Ne4 3.Bf4 c5', '…Qa5+ and …Qb6 against b2', 'After 3.Bh4 simply …d5'],
  'If White plays f3, give the check on a5 first. White has to block with c3, and then the knight goes back to f6.', [],
  [v('Dismantle the Trompowsky with This Simple Variation (Sam Asaka)', 'A5lHjzdWPJY'), v('Easily Destroy Trompowsky Players (Miodrag Perunovic)', 'Aa19l7EaTuM')],
  via=['Ne4 Bf4 c5 f3 Qa5+ c3 Nf6'], after='vcatalan')
c('vjobava', 900, D4B, 'Against the Jobava London and Veresov', 'b', 'd4 d5 Nc3',
  'White wants quick play with Nb5 or a fast pawn storm. A calm …a6 takes away the first idea.',
  ['2…Nf6 3.Bf4 a6, then …e6 and …c5', '…Bd6 to trade the bishop on f4', 'Against 3.Bg5: …Nbd7 and …c5'],
  'Without …a6 the knight comes to b5 and hits c7. Check that square on every move.', [],
  [v('How to beat the Jobava London System EASILY (Jozarov)', 'gDDpkCqQ0j8'), v('How To Beat The Jobava London EVERY Time (VadimChess)', 'V-tA0sGt9CE')],
  via=['Nf6 Bf4 a6 e3 e6', 'Nf6 Bg5 Nbd7'], after='vtromp')
c('vbdg', 800, D4B, 'Against the Blackmar-Diemer Gambit', 'b', 'd4 d5 e4',
  'Take the pawn and build a safe house for your king. White then has to prove something.',
  ['2…dxe4 3.Nc3 Nf6 4.f3 exf3 5.Nxf3 g6', '…Bg7, …O-O and …c5', 'Trade pieces, and the extra pawn counts more and more'],
  'After 5.Qxf3 Qxd4 6.Be3 the queen should go to g4. 6…Qb4 7.O-O-O Bg4 8.Nb5 is a famous trap.', [],
  [v('DESTROY the Blackmar-Diemer Gambit (The Chess Giant)', 'k0sjNhGJrDo'), v('How to refute the Blackmar Diemer Gambit (Robert Plunkett)', 'sGgrqO_U22U')],
  via=['dxe4 Nc3 Nf6 f3 exf3 Nxf3 g6'], after='vjobava')
c('vreti', 1100, FL, 'Against the Réti', 'b', 'Nf3',
  'White does not show the plan yet. Take your share of the center with …d5 and develop calmly.',
  ['…d5, …Nf6, …e6, …Be7, …O-O', '…c5 for more space when White holds back', '…dxc4 when you can win time on the bishop'],
  'With d4 White can turn into a Queen’s Gambit or a Catalan at any time. Both are easier if you know those courses.', [],
  [v('Magnus Carlsen Shows How to Crush the Reti Opening (Chess Dropout)', 'h_ZdQtD6INw'), v('How To Beat The Reti Opening (GM Max Illingworth)', 'fHZfzF6WWvk')],
  via=['d5 c4 e6 g3 Nf6 Bg2 Be7'], after='reti')


# openings of earlier times, rarely seen today
c('moller', 1300, E4, 'Italian: Greco and Møller Attack', 'w', 'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d4 exd4 cxd4 Bb4+ Nc3',
  'Greco played this around 1620, and in the 1890s Jørgen Møller of Denmark found new life in it with 9.d5. White offers a pawn or two to catch the king in the center.',
  ['7…Nxe4 8.O-O Bxc3 9.d5, then Re1 and Rxe4', '8…Nxc3 9.bxc3 Bxc3 10.Ba3: Black cannot castle', 'Rh4 and Nxh7 when Black castles too early'],
  'With 8…Bxc3 9.d5 Bf6 10.Re1 Ne7 11.Rxe4 d6 Black holds. White has play for the pawn, no more.', [],
  [v('The Italian Game: Giuoco Piano, Greco Gambit (Chessfactor)', 'Hdj3Xvl-d-A'), v('Trap in the Greco Gambit (Chessfactor)', 'v37blYfgwG4')],
  via=['Nxe4 O-O Bxc3 d5 Bf6 Re1 Ne7 Rxe4 d6', 'Nxe4 O-O Nxc3 bxc3 Bxc3 Ba3', 'd5 exd5 Nxd5 O-O'], after='evans')
c('steinitzg', 1400, E4, 'Vienna: Steinitz Gambit', 'w', 'e4 e5 Nc3 Nc6 f4 exf4 d4',
  'Wilhelm Steinitz let Black give check on h4 and simply walked his king to e2. He wanted to show that a king can look after itself.',
  ['4…Qh4+ 5.Ke2, then Nf3 with time on the queen', 'Bxf4 and a big center', 'Bring the king to safety with Kf2 or Kd2 later'],
  'This is a gambit for brave players. Know the answers to 5…d5 and 5…d6 before you try it.', [],
  [v('Learn to Play the Steinitz Gambit! (The Chess Giant)', 'FAVoe7x0LAU'), v('Vienna Steinitz Gambit (Chess Boot Camp)', 'FAcyRm25C-k')],
  via=['Qh4+ Ke2 d6 Nf3', 'Qh4+ Ke2 d5 exd5', 'Qh4+ Ke2 Qh5+ Nf3'], after='viennag')
c('hanstein', 1300, E4, 'King’s Gambit: Philidor and Hanstein Gambit', 'w', 'e4 e5 f4 exf4 Nf3 g5 Bc4 Bg7',
  'Black covers everything with …Bg7 and …h6. White answers at once with 5.h4, as Philidor did, or castles first in the way of Wilhelm Hanstein.',
  ['Philidor: 5.h4 h6 6.d4 d6 and Nc3', 'Hanstein: 5.O-O d6 6.d4 h6 7.c3', 'Break the pawn chain with g3 or hxg5'],
  'Black keeps the extra pawn for a long time. You need open lines before the pieces are traded.', [],
  [v('A Complete King’s Gambit Opening Repertoire for White (Hanging Pawns)', '8i1wHi0-emg')],
  via=['h4 h6 d4 d6 Nc3', 'h4 h6 d4 Nc6 Nc3', 'h4 h6 d4 Qe7 Nc3', 'h4 g4 Ng5 Nh6 d4', 'h4 gxh4 d4'], after='muzio')
c('alapinop', 900, E4, 'Alapin’s Opening (2.Ne2)', 'w', 'e4 e5 Ne2',
  'Semyon Alapin put the knight on e2 to keep the way free for f4. It looks slow, and few opponents know what to do.',
  ['f4 when Black lets you', 'd4 to open the center', 'Nbc3, g3 and Bg2 with quiet play'],
  'The knight blocks the bishop on f1. Open a way for it with g3 or by moving the knight again.', [],
  [v('Alapin’s Opening: Black’s perspective (Chess Journey)', '2q07VF9Qr3k')], via=['Nf6 d4', 'Nc6 d4'], after='centre')
c('portop', 700, E4, 'Portuguese Opening (2.Bb5)', 'w', 'e4 e5 Bb5',
  'A Ruy Lopez bishop without the knights. White steps around everything Black has learned and keeps the f-pawn free to move.',
  ['After 2…c6 3.Ba4 the bishop stays on its diagonal', 'Nf3, O-O and c3 as in the Ruy Lopez', 'f4 when Black plays slowly'],
  'Black can win time on the bishop with 2…c6. After that …Nf6 and …d5 come easily.', [],
  [v('My FAVORITE Chess Opening (GothamChess)', 'zFViSKSOgs0'), v('PLEASE Just Play the Portuguese Opening (Metal Eagle Chess)', 'GegmiSyqnO8')], via=['c6 Ba4 Nf6'], after='alapinop')
c('lopezop', 800, E4, 'Lopez Opening (2.c3)', 'w', 'e4 e5 c3',
  'White prepares d4 on the second move. Players of the nineteenth century liked it, and it is also called the MacLeod Attack after Nicholas MacLeod.',
  ['d4 with a pawn center', 'Bd3 or Bc4 and Nf3', 'After 2…d5 3.exd5 Qxd5 4.d4, as in the Alapin against the Sicilian'],
  'The pawn takes c3 away from the knight. That is why 2…d5 is the strongest reply.', [],
  [v('King’s Pawn Game: MacLeod Attack (Chess Openings)', '1zDTTiEastM'), v('The Lopez MacLeod Attack: The Rusakov Verlinsky Trap (Chess Traps)', 'nz_tqxru1sA')], via=['d5 exd5 Qxd5 d4', 'Nf6 d4'], after='portop')
c('vdamiano', 500, E4, 'Against the Damiano Defense', 'w', 'e4 e5 Nf3 f6',
  'Pedro Damiano condemned 2…f6 in his book of 1512, and it has carried his name ever since. The knight sacrifice on e5 shows why.',
  ['3.Nxe5 fxe5 4.Qh5+ Ke7 5.Qxe5+ Kf7 6.Bc4+', 'After 6…d5 7.Bxd5+ Kg6 comes 8.h4 with the threat of h5+', '3…Qe7 4.Nf3 Qxe4+ 5.Be2 and quick development'],
  'Do not take on b7 too early: first 8.h4, then the bishop. The king matters more than material.', [],
  [v('Damiano’s Defense: Sac A Knight On Move Three! (Sam Copeland)', '5umZsb0ndzw'), v('Killing Damiano’s Defense (Miodrag Perunovic)', 'CvmmsxISkCo')],
  via=['Nxe5 fxe5 Qh5+ Ke7 Qxe5+ Kf7 Bc4+ d5 Bxd5+ Kg6 h4', 'Nxe5 fxe5 Qh5+ g6 Qxe5+', 'Nxe5 Qe7 Nf3 Qxe4+ Be2'], after='vphilidor')
c('vgreco', 500, E4, 'Against the Greco Defense (2…Qf6)', 'w', 'e4 e5 Nf3 Qf6',
  'Greco already showed in the seventeenth century what happens when the queen comes out this early. White develops and wins time with every move.',
  ['3.Nc3 and Nd5, hitting the queen and c7', 'd4 to open the center', '3.Bc4 Qg6 4.O-O is Greco’s own way'],
  'Do not hunt the queen for its own sake. Every move should also bring out a piece.', [],
  [v('How not to play chess openings as black: Greco (Chess School)', 'jNp5cG5y0uw'), v('Dismantling McConnell’s Defense (Miodrag Perunovic)', 'biJET5jK9Pc')], via=['Nc3 c6 d4', 'Nc3 Nc6 Nd5'], after='vdamiano')
c('chigfr', 1200, E4, 'Against the French: Chigorin (2.Qe2)', 'w', 'e4 e6 Qe2',
  'Mikhail Chigorin moved his queen on the second move against Tarrasch in 1893. The idea is to make …d5 less attractive, because White takes and pins the e-pawn.',
  ['g3, Bg2, Nf3 and O-O', 'd3 and a slow attack like in the King’s Indian Attack', 'e5 to gain space on the kingside'],
  'The queen stands in the way of the bishop on f1. The g2 square solves that.', [],
  [v('French Chigorin Variation 2.Qe2 (Palm Beach Chess)', '5rKMEKHPd0U'), v('How to play the Chigorin vs. The French (Daaron Chess)', 'ShUakSvvcEc')], after='kia')
c('cunning', 1200, E4B, 'Against the King’s Gambit: Cunningham Defense', 'b', 'e4 e5 f4 exf4 Nf3 Be7',
  'Black threatens a check on h4 that costs White the right to castle. The move is named after Alexander Cunningham, a scholar of the early eighteenth century.',
  ['4.Bc4 Nf6 5.e5 Ng4 with quick development', '…d5 as soon as it works', '4.Nc3 Bh4+ 5.Ke2, and the white king stays in the center'],
  'After 4.Bc4 Bh4+ 5.g3 fxg3 6.O-O gxh2+ 7.Kh1 you are three pawns up, but White has all the open lines.', [],
  [v('Crushing the King’s Gambit (Daniel Naroditsky)', 'zEytN1zSTEE'), v('How to play against the Cunningham Defense (Robert Plunkett)', 'dL71VZFBTLM')], via=['Bc4 Nf6 e5 Ng4'], after='falkbeer')
c('steinruy', 1300, E4B, 'Against the Ruy Lopez: Steinitz Defense', 'b', 'e4 e5 Nf3 Nc6 Bb5 d6',
  'The first world champion defended e5 as simply as possible. Lasker and Capablanca used it too. Black stands a little cramped and very solid.',
  ['…Bd7, …Nf6, …Be7 and …O-O', '…exd4 at the right moment to free the pieces', '…Re8 and …Bf8 with pressure on e4'],
  'After 4.d4 Bd7 5.Nc3 Nf6 6.O-O Be7 7.Re1 do not castle. 7…O-O 8.Bxc6 loses a pawn, so 7…exd4 comes first.', [],
  [v('Ruy Lopez, (Old) Steinitz Defense (Hanging Pawns)', 'FNRh5E1Ocqg'), v('How to beat the Old Steinitz Defense (ChessGeek)', 's1hQ0vC6fJs')], via=['d4 Bd7 Nc3 Nf6 O-O Be7 Re1 exd4 Nxd4 O-O'], after='schliemann')
c('birdruy', 1200, E4B, 'Against the Ruy Lopez: Bird Defense', 'b', 'e4 e5 Nf3 Nc6 Bb5 Nd4',
  'Henry Bird moved the same knight twice and traded it. The pawn on d4 then cramps White, and the game leaves the usual paths.',
  ['4.Nxd4 exd4 5.O-O Bc5', '…c6 and …d5 to hit the bishop and the center', '…Ne7 and …O-O'],
  'The pawn on d4 needs protection. Keep the bishop on c5 or play …d6 and …Qf6 in time.', [],
  [v('Bird’s Defense: Ruy Lopez Chess Opening (thechesswebsite)', 'cACtJz6PM28'), v('Ruy Lopez: Bird’s Defense Explained (Arturs Neiksans)', 'iZ4mKFhHZPI')], via=['Nxd4 exd4 O-O Bc5'], after='steinruy')
c('cozio', 1300, E4B, 'Against the Ruy Lopez: Cozio Defense', 'b', 'e4 e5 Nf3 Nc6 Bb5 Nge7',
  'Count Carlo Cozio described this move in 1766. The second knight protects the first, and the f-pawn stays free.',
  ['…g6 and …Bg7 with pressure on d4', '…a6 and …d6 for a solid center', '…d5 when White is slow'],
  'The bishop on f8 is shut in for now. Give it g7, or the king stays in the center too long.', [],
  [v('Ruy Lopez: Cozio Defense Explained (Arturs Neiksans)', 'NVa2bHNZEbA'), v('Ruy Lopez, Cozio Defense (Hanging Pawns)', 'CScN9zlPuXc')], after='birdruy')
c('cordel', 1200, E4B, 'Against the Ruy Lopez: Classical Defense', 'b', 'e4 e5 Nf3 Nc6 Bb5 Bc5',
  'The oldest answer to the Ruy Lopez: Black puts the bishop on its best square and castles. Nothing could be more natural.',
  ['4.c3 Nf6 5.O-O O-O', '…Bb6 when White attacks with d4', 'Cordel’s sharp 4.c3 f5'],
  'White wants c3 and d4 with gain of time. Keep a square ready for the bishop.', [],
  [v('Ruy Lopez Classical Defense (3…Bc5) (ChessGeek)', 'dBd9ppRKrN8'), v('Classical Defense: Opening Trap (Jon Bowers)', 'UCihadw5NMM')], via=['c3 Nf6 O-O O-O'], after='cozio')
c('hungar', 600, E4B, 'Against the Italian: Hungarian Defense', 'b', 'e4 e5 Nf3 Nc6 Bc4 Be7',
  'The name goes back to the correspondence match between Paris and Pest in the 1840s. The bishop on e7 rules out Ng5 and all the wild gambits.',
  ['…d6, …Nf6 and …O-O', '…Bg4 against the knight on f3', '…Na5 to trade the strong bishop on c4'],
  'Black has less space. Trade a pair of pieces, and the game gets easier.', [],
  [v('The Hungarian Defense: A Rare Option in the Italian Game (Chessfactor)', 'oBRZp9yOPyQ'), v('Super Easy Hungarian Defense for Beginners (ChessMo)', 'aIj3P9xVXJs')], via=['d4 d6'], after='shilling')
c('scotchst', 1100, E4B, 'Against the Scotch: Steinitz Variation', 'b', 'e4 e5 Nf3 Nc6 d4 exd4 Nxd4 Qh4',
  'The queen attacks e4 on move four. Steinitz was happy to grab the pawn and then defend with great care.',
  ['5.Nc3 Bb4 and then …Qxe4+', 'The king goes to d8 and holds c7', 'Trade queens, and the pawn stays'],
  'White gets a dangerous attack after 5.Nc3 Bb4 6.Be2 Qxe4 7.Nb5. Answer with 7…Bxc3+ 8.bxc3 Kd8.', [],
  [v('Scotch Game Steinitz Variation (Hanging Pawns)', 'YtzJtfLV48o'), v('The Scotch Opening: Dangerous 4.Qh4!? (Palm Beach Chess)', 'n-vMIG9z7po')], via=['Nc3 Bb4 Be2 Qxe4 Nb5 Bxc3+ bxc3 Kd8', 'Nb5 Bc5'], after='marshall')
c('rub4', 1400, E4B, 'Four Knights: Rubinstein Countergambit', 'b', 'e4 e5 Nf3 Nc6 Nc3 Nf6 Bb5 Nd4',
  'Akiba Rubinstein turned the quietest opening of his time into a fight. Black offers the e-pawn and gets open lines.',
  ['5.Nxe5 Qe7 wins the pawn back', '5.Ba4 Bc5 6.Nxe5 O-O with quick development', '5.Nxd4 exd4 6.e5 dxc3 leads to a level game'],
  'White can aim for a draw with 5.Nxd4. If you must win, choose another line.', [],
  [v('How to play the Rubinstein Countergambit (Robert Plunkett)', 'g8t0ygaEAAc'), v('Marshall Rubinstein Gambit Trap (Chess Traps)', 'mBORT7fHKm0')], via=['Nxe5 Qe7', 'Nxd4 exd4 e5 dxc3 exf6 Qxf6'], after='scotchst')
c('lowen', 1300, E4B, 'Sicilian: Löwenthal', 'b', 'e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 e5',
  'Johann Löwenthal used this in the nineteenth century, long before the Sveshnikov. Black gains time on the knight and accepts a hole on d5.',
  ['5.Nb5 a6 6.Nd6+ Bxd6 7.Qxd6 Qf6', '…Nge7, …O-O and …d5 or …f5', 'Use the lead in development at once'],
  'White has the pair of bishops. If the attack ends, that counts for a lot.', [],
  [v('How to Play the Lowenthal Sicilian (Molton)', 'mQpKZX_xjFk'), v('The Löwenthal Sicilian DNA (Saint Louis Chess Club)', '7tualmw-pkw')], via=['Nb5 a6 Nd6+ Bxd6 Qxd6 Qf6'], after='classical')
c('sicpin', 1300, E4B, 'Sicilian: Pin Variation', 'b', 'e4 c5 Nf3 e6 d4 cxd4 Nxd4 Nf6 Nc3 Bb4',
  'Black pins the knight and attacks e4 at once. It looks strong and asks White one clear question: do you dare 6.e5?',
  ['6.e5 Nd5 and pressure on c3', '6.Bd3 e5 or …Nc6 with an easy game', '…O-O and …d5'],
  'Never answer 6.e5 with 6…Ne4: 7.Qg4 hits the knight and the pawn on g7. Even after 6…Nd5 7.Qg4 you have to defend with care.', [],
  [v('Sicilian Defense, Pin Variation (GM Yasser Seirawan)', 'TvipCjxqGiM'), v('Sicilian Pin Variation (Hanging Pawns)', 'QFggixdt3JQ')], via=['e5 Nd5 Qg4 Kf8', 'Bd3 Nc6'], after='lowen')
c('nimzsic', 1400, E4B, 'Sicilian: Nimzowitsch (2…Nf6)', 'b', 'e4 c5 Nf3 Nf6',
  'Aron Nimzowitsch invited the e-pawn forward, as in the Alekhine Defense. Black often gives a pawn for quick development.',
  ['3.e5 Nd5 4.Nc3 e6 5.Nxd5 exd5 6.d4 Nc6', '…d6 to break up the pawn on e5', '3.Nc3 d5 or …Nc6 back to a normal Sicilian'],
  'After 7.dxc5 Bxc5 8.Qxd5 play 8…Qb6. Black then has the initiative and must use it.', [],
  [v('Sicilian Nimzowitsch Variation (Hanging Pawns)', 'snhyG5FKKlk'), v('Master Class: Nimzovitch Sicilian (Daniel Naroditsky)', 'kVIQEb0fOPg')], via=['e5 Nd5 Nc3 e6 Nxd5 exd5 d4 Nc6 dxc5 Bxc5 Qxd5 Qb6'], after='sicpin')
c('owen', 900, E4B, 'Owen Defense (1…b6)', 'b', 'e4 b6',
  'The Reverend John Owen beat Paul Morphy with this in 1858. Black lets White build a center and shoots at it from the side.',
  ['…Bb7, …e6 and …Bb4 against e4', '…c5 to hit d4', '…Nf6 and …d5 as in the French'],
  'Leave the f-pawn alone. 3.Bd3 f5 4.exf5 Bxg2 5.Qh5+ g6 6.fxg6 is a mating attack that Greco knew.', [],
  [v('SHOCK your opponents with 1…b6: Owen’s Defense (Remote Chess Academy)', '2xRYNckGDig'), v('Engine-Like Defense: Owen vs Morphy, 1858 (agadmator)', 'V8DJGK7n7B4')], via=['d4 Bb7 Bd3 e6'], after='modern')
c('stgeorge', 1000, E4B, 'St. George Defense (1…a6)', 'b', 'e4 a6',
  'Baker beat Steinitz with it in 1868, and Tony Miles beat the world champion Anatoly Karpov in 1980. Black takes space on the queenside.',
  ['…b5, …Bb7 and …e6', '…c5 against the pawn on d4', '…Nf6 to attack e4'],
  'White has the center and more space. Hit back early, or the pieces have nowhere to go.', [],
  [v('St. George’s Defense (Daniel Naroditsky)', 'wbCZq2_-xM0'), v('O Karpov! My Karpov! 1…a6! (agadmator)', 'uJUgWKflM8Q')], via=['d4 b5'], after='owen')
c('oldbenoni', 1000, D4B, 'Old Benoni Defense (1…c5)', 'b', 'd4 c5',
  'The name comes from a manuscript of 1825 with the title Ben-Oni. In 1843 Saint-Amant played it against Staunton.',
  ['2.d5 e5 with a closed center', '…d6, …Be7 and …Bg5 to trade the bad bishop', '…f5 as the pawn break'],
  'After 2.dxc5 you get the pawn back with …e6 and …Bxc5. Do not try to hold it by force.', [],
  [v('A Detailed Guide to the Old Benoni (Hanging Pawns)', 'CitFl9cFyyw'), v('Crush 1.d4 with the Old Benoni Defense (Checkmate with Blake)', 'GEoihEkETtM')], via=['d5 e5 e4 d6', 'dxc5 e6'], after='benoni')
c('cambridge', 1300, D4B, 'Queen’s Gambit: Cambridge Springs Defense', 'b', 'd4 d5 c4 e6 Nc3 Nf6 Bg5 Nbd7',
  'Named after the tournament at Cambridge Springs in Pennsylvania in 1904. The queen comes to a5, pins the knight and looks at the bishop on g5.',
  ['…c6, …Qa5 and …Bb4', '…dxc4 to uncover an attack on the bishop on g5', '…e5 or …c5 to free the game'],
  'Your first trap is ready on move four: after 5.cxd5 exd5 6.Nxd5 Nxd5 7.Bxd8 Bb4+ Black wins a piece.', [],
  [v('Cambridge Springs Defense Opening Theory (Hanging Pawns)', 'FWYUAAWAfic'), v('Punishing Amateur Mistakes (Eric Rosen)', 'oXmotO5XPo0')],
  via=['e3 c6 Nf3 Qa5', 'cxd5 exd5 Nxd5 Nxd5 Bxd8 Bb4+'], after='qgd')
c('laskerd', 1500, D4B, 'Queen’s Gambit: Lasker Defense', 'b', 'd4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 h6 Bh4 Ne4',
  'Emanuel Lasker used this against Marshall in 1907. Two pairs of minor pieces leave the board, and Black’s problems go with them.',
  ['8.Bxe7 Qxe7 and trade on c3', '…dxc4, …b6 and …Bb7', '…c5 or …e5 to finish the job'],
  'Take on c3 before you take on c4. The other way round the knight on e4 is lost.', [],
  [v('Lasker Defense in the Queen’s Gambit Declined (Hanging Pawns)', 'VD7tlNhWJGc'), v('Queen’s Gambit Declined: Lasker Defense (My Chess Notebook)', '3FWgZM41uZs')], via=['Bxe7 Qxe7 cxd5 Nxc3 bxc3 exd5', 'Bxe7 Qxe7 Rc1 c6', 'Bxe7 Qxe7 Qc2 Nxc3', 'Bxe7 Qxe7 Bd3 Nxc3', 'Bxe7 Qxe7 Nxe4 dxe4', 'Bxe7 Qxe7 Qb3', 'cxd5 Nxc3 bxc3 exd5'], after='cambridge')
c('anderssen', 900, FL, 'Anderssen’s Opening (1.a3)', 'w', 'a3',
  'Adolf Anderssen opened like this against Paul Morphy in 1858. White passes the move and plays a black opening with an extra tempo.',
  ['1…e5 2.c4 with a Sicilian and an extra move', 'b4 and Bb2 to gain space', '1…d5 2.d4 or 2.Nf3 with normal play'],
  'The extra move is small. Know why the pawn on a3 helps: it keeps pieces away from b4.', [],
  [v('Anderssen beats Morphy with 1.a3! (agadmator)', 'f-ZOwHdNLO0'), v('Learn to Play the Anderssen’s Opening! (The Chess Giant)', 'rBkIIG5R_xA')], via=['e5 c4'], after='nc3')
c('kruijs', 800, FL, 'Van ’t Kruijs Opening (1.e3)', 'w', 'e3',
  'Named after Maarten van ’t Kruijs of Amsterdam, who played it in the nineteenth century. Modest, flexible and hard to prepare for.',
  ['d4 and c4 for a Queen’s Gambit', 'b3 and Bb2', 'f4 with a Bird Opening'],
  'You give up the first move’s advantage. Take the center as soon as Black allows it.', [],
  [v('Van’t Kruijs Opening (Daniel Naroditsky)', 'YFoByIzKGUk'), v('Van’t Kruijs Opening (ChessGeek)', 'S0sFPu9qECk')], after='anderssen')
c('saragossa', 800, FL, 'Saragossa Opening (1.c3)', 'w', 'c3',
  'Members of the chess club in Zaragoza took it up around 1919, and in 1922 Mannheim held a tournament in which every game began like this.',
  ['d4 with a very solid center', '1…e5 2.d4 to trade the pawns', '1…c5 2.d4 or 2.e4 with an Alapin'],
  'The knight loses c3. Bring it out by d2 or a3.', [],
  [v('Learn to Play the Saragossa Opening (The Chess Giant)', 'abXflgIrC9Y'), v('Saragossa Opening Explained (ChessDoctrine)', 'zvGDsAuy5JU')], via=['e5 d4', 'd5 d4'], after='kruijs')

c('breyer', 1500, E4, 'King’s Gambit: Breyer Gambit', 'w', 'e4 e5 f4 exf4 Qf3',
  'Gyula Breyer of Hungary, one of the most original minds of the 1910s, brought the queen out on move three. She wins the pawn back and looks at f7.',
  ['Qxf4 to win the pawn back', 'Nc3 and Nd5 against c7', 'Bc4 with pressure on f7'],
  'The queen stands where the king’s knight belongs. 3…Nc6 aims at d4 and 3…d5 opens the game. With good play Black is better, so count on surprise.', [],
  [v('King’s Gambit Accepted, Breyer Gambit: a game', '0H9iDLUmEKw'), v('The King’s Gambit explained in 4 minutes (Chess Vibes)', 'S2hd1UxEAvo')], via=['Nc6 Qxf4 Bd6 Qe3 Nf6 Nf3 O-O d4', 'd5 exd5 Nf6 Nc3 Bd6 d3 O-O Bxf4', 'Qh4+ g3 fxg3 hxg3', 'Nf6 e5 Qe7 Qe2', 'd6 Qxf4 Nc6 Nf3 Nf6 Bc4'], after='kbg')
c('mason', 1600, E4, 'King’s Gambit: Mason Gambit', 'w', 'e4 e5 f4 exf4 Nc3',
  'James Mason’s idea, and a favorite of the young Paul Keres in his correspondence games of the 1930s. White lets the king walk to e2 and aims a knight at d5.',
  ['3…Qh4+ 4.Ke2, then Nf3 with tempo', 'Nd5 against c7', 'd4 and Bxf4'],
  'After 3…Qh4+ 4.Ke2 d5! Black opens lines at your king. Know 5.Nxd5.', [],
  [v('The Mason-Keres Gambit in 60 minutes: preview (ChessBase, Daniel King)', 'DsKcTL7Kr6Q')], via=['Qh4+ Ke2 d5 Nxd5', 'Qh4+ Ke2 d6 Nf3', 'Qh4+ Ke2 Nc6 Nf3'], after='breyer')
c('tartkg', 1400, E4, 'King’s Gambit: Tartakower', 'w', 'e4 e5 f4 exf4 Be2',
  'The Lesser Bishop’s Gambit. Savielly Tartakower surprised the world’s best with it at New York in 1924.',
  ['Bf3 or Nf3 and a quick O-O', 'd4 and Bxf4', 'The bishop cannot be hit by …d5 as on c4'],
  '3…d5 4.exd5 Nf6 is a good answer. Play c4 or Nf3 and do not cling to the pawn.', [],
  [v('King’s Gambit Crash Course (ChesswithAkeem)', '_dXX5iQ4FyM')], via=['d5 exd5 Nf6 Nf3 Nxd5 d4', 'Nc6 d4 d5 exd5 Qxd5 Nf3', 'Ne7 d4 d5 exd5 Nxd5 Nf3', 'd6 d4 Nf6 Nc3', 'Qh4+ Kf1 Nc6 Nf3'], after='mason')
c('franken', 1700, E4B, 'Frankenstein-Dracula Variation', 'b', 'e4 e5 Nc3 Nf6 Bc4 Nxe4',
  'Tim Harding gave it this name in the 1970s because the play is so bloodthirsty. Black gives a rook on a8 and gets a huge center.',
  ['4.Qh5 Nd6 5.Bb3 Nc6 6.Nb5 g6', '…b6 and …Bb7 after the knight takes a8', '…Bg7, …e4 and a storm of pawns'],
  '4.Qh5 threatens mate on f7. Only 4…Nd6 is good. After 5.Qxe5+ Qe7 the queens come off.', [],
  [v('An Overlooked Opening: Frankenstein-Dracula Variation! (Chess Vibes)', 'zcY7xc6vrfg'), v('The Most Underrated Chess Gambit: Frankenstein-Dracula', 'JrsPhU_yeLo')],
  via=['Qh5 Nd6 Bb3 Nc6 Nb5 g6 Qf3 f5 Qd5 Qe7 Nxc7+ Kd8 Nxa8 b6', 'Qh5 Nd6 Qxe5+ Qe7', 'Nxe4 d5'], after='e5black')
c('viennam', 1400, E4, 'Vienna: Mieses Variation', 'w', 'e4 e5 Nc3 Nf6 g3',
  'Jacques Mieses played it early in the 20th century, Vasily Smyslov made it a quiet positional weapon in the 1950s and 1960s.',
  ['Bg2, Nge2 and O-O', 'f4 when the pieces stand ready', 'Pressure on d5'],
  'Black frees the game with 3…d5 4.exd5 Nxd5 5.Bg2. Take on c3 only helps your center.', [],
  [v('Vienna Game Mieses Variation (3.g3): Ideas, Principles and Common Variations (Hanging Pawns)', 'pj--06rHH5Q'), v('Simplified Openings: Vienna 3.g3 (GM Alex Colovic)', 'APvG0vHPE3w')], via=['d5 exd5 Nxd5 Bg2', 'Bc5 Bg2'], after='viennag')
c('canal', 1200, E4, 'Italian: Canal Variation', 'w', 'e4 e5 Nf3 Nc6 Bc4 Bc5 d3 Nf6 Nc3 d6 Bg5',
  'Esteban Canal, born in Peru and at home in Italy, gave this old pin new life in the 1920s. Simple development with a sting.',
  ['Nd5 against the pinned knight', 'Bxf6 and Nd5 to win the d5 square', 'c3 and d4 later'],
  'Do not castle too early: after …h6, …g5 and …h5 Black would attack your king.', [],
  [v('Italian Game: The Giuoco Pianissimo', '9Q2oa73y5PU'), v('Italian Game: Chigorin’s Trap', 'a_qVyIACktM')], via=['h6 Bxf6 Qxf6 Nd5 Qd8 c3', 'Na5 Bb3', 'Be6 Nd5'], after='moller')
c('exruy', 1300, E4, 'Ruy Lopez: Exchange Variation', 'w', 'e4 e5 Nf3 Nc6 Bb5 a6 Bxc6',
  'Emanuel Lasker beat Capablanca with it in 1914, Bobby Fischer brought it back in 1966. White spoils Black’s pawns and plays for the endgame.',
  ['O-O and d4, trade the pieces', 'The pawn majority on the kingside wins the endgame', 'Nxe5 only when the queen cannot fork on d4'],
  'After 4…dxc6 5.Nxe5? Qd4 Black has the pawn back at once. Castle first.', [],
  [v('Ruy Lopez: Exchange Variation (Hanging Pawns)', 'W72Vw-DxvA0'), v('How to win fast with the Ruy Lopez Exchange', 'MP0K_rMCjok')], via=['dxc6 O-O f6 d4', 'dxc6 O-O Bg4 h3', 'dxc6 O-O Qd6 d4', 'dxc6 O-O Bd6 d4', 'bxc6 d4'], after='ruy')
c('chatard', 1700, E4, 'French: Alekhine-Chatard Attack', 'w', 'e4 e6 d4 d5 Nc3 Nf6 Bg5 Be7 e5 Nfd7 h4',
  'Eugène Chatard found it and Alexander Alekhine made it famous at Mannheim in 1914. White offers the h-pawn for an open file.',
  ['6…Bxg5 7.hxg5 Qxg5 8.Nh3 with a lead in development', 'Qg4 and Bd3', 'O-O-O and an attack on the h-file'],
  'Against 6…c5 or 6…a6 keep calm: Bxe7 or Qg4 and f4 still give you the center.', [],
  [v('Alekhine-Chatard Attack, French Defence Explained (Chessentials)', 'NAPls7X9Ejw'), v('Smashing the French with the Alekhine-Chatard Attack (Miodrag Perunovic)', 'xb0G_ih_n2c')], via=['Bxg5 hxg5 Qxg5 Nh3', 'c5 Bxe7', 'a6 Qg4', 'O-O Bd3', 'h6 Be3'], after='milner')
c('f4sic', 1300, E4, 'Sicilian: McDonnell Attack', 'w', 'e4 c5 f4',
  'Named after Alexander McDonnell, La Bourdonnais’ great rival, and long the direct way against the Sicilian. White wants the kingside at once.',
  ['Nf3, Bb5 and O-O', 'd3, Qe1 and Qh4', 'f5 to open the f-file'],
  '2…d5! is the best answer. After 3.exd5 Nf6 Black gives a pawn for quick play, so give it back when it helps.', [],
  [v('Sicilian McDonnell Attack (2.f4) (Hanging Pawns)', '1fT9aSl1cGE')], via=['d5 exd5 Nf6 Bb5+', 'd5 exd5 Qxd5 Nc3', 'Nc6 Nf3', 'e6 Nf3'], after='grandprix')
c('bowdler', 900, E4, 'Sicilian: Bowdler Attack', 'w', 'e4 c5 Bc4',
  'Thomas Bowdler played it in the 18th century and Adolf Anderssen at London in 1851. Easy to play, but Black gets a good game with …e6.',
  ['Nc3, d3 and Nge2', 'a3 or a4 so that the bishop has a home', 'f4 with a kingside attack'],
  '2…e6 prepares …d5 with tempo on the bishop. Play Nc3 and be ready for Ba2 or exd5.', [],
  [v('Bowdler Attack: a bad opening played 55 000 000 times (Hanging Pawns)', 'U3VS2Yh8ES8'), v('What is The Bowdler Attack?', 'o12epkA2jeE')], via=['e6 Nc3', 'Nc6 Nc3', 'd6 Nc3'], after='f4sic')
c('keresatt', 1700, E4, 'Sicilian: Keres Attack', 'w', 'e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 e6 g4',
  'Paul Keres played 6.g4 in 1943 and changed the Scheveningen for good. The pawn chases the knight from f6 before Black is ready.',
  ['g5 and the knight must go', 'h4, Be3, Qd2 and O-O-O', 'Bg2 or Rg1 to support the pawns'],
  '6…h6 is the main answer. Take your time with h4 and Rg1 before g5.', [],
  [v('Polgar’s Keres Attack Crushes Kasimdzhanov (ChessNetwork)', 'S8WuzLsaFpM'), v('Sicilian Keres Attack: Hracek vs Shirov (kingscrusher)', '9Z5JwUvY-yA')], via=['h6 h4 Nc6 Rg1', 'Nc6 g5 Nd7', 'a6 g5 Nfd7', 'Be7 g5 Nfd7'], after='opensic')
c('velim', 1800, E4, 'Sicilian: Velimirović Attack', 'w', 'e4 c5 Nf3 Nc6 d4 cxd4 Nxd4 Nf6 Nc3 d6 Bc4 e6 Be3 Be7 Qe2',
  'Dragoljub Velimirović of Yugoslavia built this setup in the 1960s. White castles long and throws everything at the king.',
  ['O-O-O, g4 and g5', 'Bb3 out of the way of …d5 and …Na5', 'A knight sacrifice on d5 or f5'],
  'It is a race. If you lose a move, …b5, …b4 and …Nc5 come first.', [],
  [v('Sicilian: Velimirovic Attack (GM Ben Finegold)', 'ESMQnVT7jMM'), v('FAMOUS Velimirovic Attack vs Sicilian! (Miodrag Perunovic)', 'wG3PRM0i9lg')], via=['O-O O-O-O a6 Bb3 Qc7', 'a6 O-O-O Qc7 Bb3'], after='keresatt')
c('panov', 1400, E4, 'Caro-Kann: Panov Attack', 'w', 'e4 c6 d4 d5 exd5 cxd5 c4',
  'Vasily Panov recommended it around 1930 and Mikhail Botvinnik took it into his biggest games. It leads to an open game with an isolated pawn.',
  ['Nc3, Nf3 and a bishop to d3 or c4', 'Ne5 and an attack on the king', 'd5 at the right moment'],
  'The pawn on d4 is weak in the endgame. Keep the pieces on and attack.', [],
  [v('Panov-Botvinnik Attack: Fight the Caro-Kann aggressively (Hanging Pawns)', 'hWLTjQ8LMeE'), v('Master Class: Panov Attack', 'KV90PAgPO2A')], via=['Nf6 Nc3 e6 Nf3', 'Nf6 Nc3 Nc6 Nf3', 'Nf6 Nc3 g6 cxd5'], after='fantasy')
c('alek4', 1600, E4, 'Alekhine: Four Pawns Attack', 'w', 'e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4',
  'When Alekhine showed his defense in 1921, the masters of the time answered like this: take the whole center and dare Black to break it.',
  ['Nc3, Be3 and Nf3 to hold the center', 'c5 or d5 to push the pieces back', 'O-O and f5'],
  'The center needs support on every move. After 5…dxe5 6.fxe5 Nc6 play Be3 before Nf3.', [],
  [v('Alekhine’s Defence: Four Pawns Attack', 'jwFOi039eeg'), v('Leela’s Four Pawns Attack Shreds KomodoDragon’s Alekhine (ChessNetwork)', 'X4vzLdieJCU')], via=['dxe5 fxe5 Nc6 Be3 Bf5 Nc3', 'dxe5 fxe5 c5 d5', 'dxe5 fxe5 Bf5 Nc3', 'g5 exd6'], after='valekhine')
c('openruy', 1600, E4B, 'Ruy Lopez: Open Variation', 'b', 'e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Nxe4',
  'Siegbert Tarrasch called it the only right defense. Max Euwe trusted it, and Viktor Korchnoi used it against Karpov in the title match of 1978.',
  ['6.d4 b5 7.Bb3 d5 8.dxe5 Be6', '…Nc5 or …Be7 and …O-O', '…Bg4 and …d4 for active pieces'],
  'Do not take on d4 at move six. 6…exd4 7.Re1 pins the knight.', [],
  [v('Ruy Lopez: Open Spanish Explained', 'kv1WdNdWZPc'), v('Aggressive Variation Against the Ruy Lopez for Black (Remote Chess Academy)', 'fxImtfrMGI8')], via=['d4 b5 Bb3 d5 dxe5 Be6', 'Re1 Nc5'], after='marshall')
c('modstein', 1400, E4B, 'Ruy Lopez: Modern Steinitz', 'b', 'e4 e5 Nf3 Nc6 Bb5 a6 Ba4 d6',
  'Capablanca, Alekhine and Keres all used it between the wars. Black holds e5 and keeps the choice of …b5 or …Bd7.',
  ['5.c3 Bd7 6.d4 with …Nge7 or …g6', '…f5 against a slow White', '5.Bxc6+ bxc6 and a strong center'],
  '5.d4 b5 6.Bb3 Nxd4 7.Nxd4 exd4 8.Qxd4?? c5 traps the bishop: the Noah’s Ark Trap.', [],
  [v('The Ruy Lopez: Modern Steinitz Defense', 'W7RD4QZ8VPI'), v('Ruy Lopez, Modern (Deferred) Steinitz Defense (Hanging Pawns)', 'ggin4Oe28VA')], via=['c3 Bd7', 'd4 b5 Bb3 Nxd4', 'O-O Bd7', 'Bxc6+ bxc6'], after='steinruy')
c('smysruy', 1500, E4B, 'Ruy Lopez: Smyslov Defense', 'b', 'e4 e5 Nf3 Nc6 Bb5 g6',
  'Steinitz had it first, Vasily Smyslov and Boris Spassky played it in the 20th century. The bishop goes to g7 and holds the center from there.',
  ['…Bg7 and …Nge7', '…exd4 and …d5 when White takes too long', '…a6 to ask the bishop'],
  'After 4.d4 exd4 5.Bg5 be careful with the dark squares: 5…Be7 is safest.', [],
  [v('Counter the Smyslov: theory and ideas (ChessGeek)', 'asSv_Uy7EkI'), v('How to Beat the Smyslov Defense of the Ruy Lopez (Robert Plunkett)', 'YPJjmd-JCp4')], via=['c3 a6 Ba4 d6', 'd4 exd4 Nxd4 Bg7', 'd4 exd4 Bg5 Be7', 'O-O Bg7'], after='modstein')
c('kgdecl', 1200, E4B, 'King’s Gambit Declined (2…Bc5)', 'b', 'e4 e5 f4 Bc5',
  'The classical way to say no. The bishop on c5 stops White from castling, and the pawn on f4 stays in the way.',
  ['…d6, …Nf6 and …Nc6', '…Bg4 to pin the knight', 'Trade on f4 only when it helps you'],
  '3.fxe5?? loses to 3…Qh4+ 4.g3 Qxe4+ and the rook on h1 falls.', [],
  [v('King’s Gambit Declined: Classical Defense (thechesswebsite)', 'YFydlMqz3gk'), v('Classical Variation of the King’s Gambit Declined (Hanging Pawns)', 'tCYNsrwyY-Q')], via=['Nf3 d6 c3', 'Nf3 d6 Nc3 Nf6', 'fxe5 Qh4+ g3 Qxe4+'], after='falkbeer')
c('ulvestad', 1600, E4B, 'Two Knights: Ulvestad', 'b', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 b5',
  'Olaf Ulvestad of Seattle published it in 1941. Black hits the bishop and is ready to give a pawn for open lines.',
  ['6.Bxb5 Qxd5 hits both g2 and the bishop', '6.Bf1! Nd4 and the knight stands well', '…Bb7 on the long diagonal'],
  'The strange retreat 6.Bf1 is the strongest. Know your answer to it.', [],
  [v('Italian Game: Ulvestad Variation', 'xVjeDc7h8OE'), v('Simplified Openings: Ulvestad Main Line (GM Alex Colovic)', 'ZLoaouYmtJM')], via=['Bf1 Nd4 c3 Nxd5', 'Bxb5 Qxd5 Bxc6+ Qxc6', 'dxc6 bxc4'], after='traxler')
c('fritz', 1600, E4B, 'Two Knights: Fritz Variation', 'b', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nd4',
  'The German master Alexander Fritz worked it out around 1900. The knight jumps into the middle instead of saving the pawn.',
  ['6.c3 b5! 7.Bf1 Nxd5', '6.d6 Qxd6 and Black is well developed', '…Qg5 or …Qh4 with an attack'],
  'After 6.c3 b5 7.Bf1 Nxd5 White has 8.Ne4 and 8.cxd4. Play the attack, not the material.', [],
  [v('Two Knights Defense Fritz Variation (Remote Chess Academy)', 'LEz-QvHMjp8'), v('Two Knights Fritz: The Poisoned Rook Trap (Chess Traps)', 'XMlkQw89t0k')], via=['c3 b5 Bf1 Nxd5', 'd6 Qxd6', 'Nc3 h6'], after='ulvestad')
c('okelly', 1300, E4B, 'Sicilian: O’Kelly Variation', 'b', 'e4 c5 Nf3 a6',
  'Albéric O’Kelly de Galway of Belgium, world champion of correspondence chess, played it in the middle of the 20th century.',
  ['3.d4 cxd4 4.Nxd4 Nf6 5.Nc3 e5! is what Black hopes for', '3.c3 d5 or 3…Nf6', '3.c4 Nc6 and …e6'],
  'It only works fully against 3.d4. After 3.c3 and 3.c4 the move …a6 matters less, so know both.', [],
  [v('O’Kelly Variation (2…a6), Sicilian Defense Theory (Hanging Pawns)', 'tpa6DD6yQag'), v('O’Kelly Sicilian surprising and playable (GM Boris Avrukh)', 'quDNMLhLcgU')], via=['d4 cxd4 Nxd4 Nf6 Nc3 e5', 'c3 d5', 'c4 Nc6'], after='nimzsic')
c('maccut', 1600, E4B, 'French: MacCutcheon Variation', 'b', 'e4 e6 d4 d5 Nc3 Nf6 Bg5 Bb4',
  'John Lindsay McCutcheon of Pittsburgh beat Steinitz with it in an exhibition in 1885. A sharp counter that was popular in the early 1900s.',
  ['5.e5 h6! is the point', '…Bxc3 and …Ne4', '…c5 and an attack on the center'],
  'After 5.e5 h6 6.Bd2 Bxc3 7.bxc3 Ne4 8.Qg4 play …g6 or …Kf8 to hold g7.', [],
  [v('The French: McCutcheon Variation (Saint Louis Chess Club)', 'nYlH2vvT8Hg'), v('The Underrated McCutcheon Variation (Chess Thinking)', 'dKXiKCxFr7E')], via=['e5 h6 Bd2 Bxc3 bxc3 Ne4 Qg4 g6', 'exd5 Qxd5'], after='french')
c('rubinfr', 1200, E4B, 'French: Rubinstein Variation', 'b', 'e4 e6 d4 d5 Nc3 dxe4',
  'Akiba Rubinstein’s sober way to play the French in the 1910s and 1920s. Black trades in the center and has no weaknesses.',
  ['…Nd7 and …Ngf6', '…c5 to trade the d-pawn', '…b6 and …Bb7'],
  'White has more room. Get …c5 in before White is fully developed.', [],
  [v('Rubinstein Variation of the French Defense (C10) (Hanging Pawns)', 'THkLmg9vmv0'), v('French Defense, Rubinstein variation: Standard chess (ChessNetwork)', '4VD_60mbDko')], via=['Nxe4 Nd7 Nf3 Ngf6 Nxf6+ Nxf6'], after='maccut')
c('tartcaro', 1200, E4B, 'Caro-Kann: Tartakower', 'b', 'e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nf6 Nxf6+ exf6',
  'Savielly Tartakower took back with the e-pawn in the 1920s. Black castles fast and has open lines, White has the better endgame.',
  ['…Bd6 and …O-O', '…Re8 and …Nd7-f8', '…h5 with an attack, a modern idea'],
  'White’s pawn majority on the queenside wins pure pawn endgames. Keep pieces on.', [],
  [v('Master Class: Caro-Kann, Tartakower', 'cPVp5TWZR0w'), v('Caro-Kann: Tartakower Variation (ChessGeek)', 'YsnITf68J5w')], via=['c3 Bd6 Bd3 O-O', 'Nf3 Bd6'], after='caro')
c('bronlars', 1500, E4B, 'Caro-Kann: Bronstein-Larsen', 'b', 'e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nf6 Nxf6+ gxf6',
  'Nimzowitsch tried it, David Bronstein and Bent Larsen made it a fighting weapon in the 1960s and 1970s.',
  ['…Bf5 or …Bg4', '…Qc7, …Nd7 and …O-O-O', '…Rg8 on the half-open file', '…e5 or …c5 later'],
  'The king is not safe on the kingside. Castle long.', [],
  [v('Bronstein-Larsen Variation of the Caro-Kann (B16) (Hanging Pawns)', 'FRJexVkZXrg'), v('Master Pawn Structure to Win: Bronstein-Larsen (Chess on the Brain)', '9DPmBiucQaY')], via=['c3 Bf5', 'Nf3 Bg4', 'Bc4 Bf5'], after='tartcaro')
c('kid4', 1600, D4, 'King’s Indian: Four Pawns Attack', 'w', 'd4 Nf6 c4 g6 Nc3 Bg7 e4 d6 f4',
  'In the 1920s this looked like the refutation of the King’s Indian. White takes the center with four pawns, and Black tries to blow it up.',
  ['Nf3, Be2 and O-O', 'd5 and e5 as a battering ram', 'exd5 or cxd5 after …exd5'],
  'Finish your development first. Letelier pushed e5 too early against Fischer in 1960 and lost in 23 moves.', [],
  [v('Four Pawns Attack, King’s Indian Defense Theory (Hanging Pawns)', 'Je1dRnNV6IQ'), v('King’s Indian Four Pawns Attack (Chess School)', 'PB6K77qZZ7I')], via=['O-O Nf3 c5 d5 e6 Be2 exd5 cxd5', 'O-O Nf3 Na6 Be2', 'O-O Nf3 e5 fxe5'], after='vkid')
c('samnimzo', 1600, D4, 'Nimzo-Indian: Sämisch', 'w', 'd4 Nf6 c4 e6 Nc3 Bb4 a3 Bxc3+ bxc3',
  'Friedrich Sämisch asked the bishop at once in the 1920s. Botvinnik beat Capablanca from the same pawn structure in 1938.',
  ['f3 and e4 for a big center', 'e3, Bd3 and Ne2', 'f4 and an attack on the king'],
  'The pawn on c4 is a target for …Ba6 and …Na5. Attack before it falls.', [],
  [v('Nimzo-Indian Defense, Samisch Variation (Remote Chess Academy)', 'dPd01_uP90s'), v('4.a3 Samisch Variation (ChessGeek)', 'nQBJnrBtLKU')], via=['c5 e3', 'O-O f3', 'b6 f3'], after='vnimzo')
c('collez', 1100, D4, 'Colle-Zukertort System', 'w', 'd4 d5 Nf3 Nf6 e3 e6 Bd3 c5 b3',
  'Johannes Zukertort won his immortal game against Blackburne with the same two bishops in 1883. They point at the king.',
  ['Bb2, O-O and Nbd2', 'Ne5 and f4', 'Bxh7+ when the knight has left f6'],
  'Watch …c4 and …Nb4, which chase your best bishop. a3 stops the knight.', [],
  [v('The Colle-Zukertort System: A Complete Lesson (GingerGM)', 'Frl5-esN4ZM'), v('Colle-Zukertort System: Attack & Enjoy! (Bad Bishop)', 'BLBfRDusWyY')], via=['Nc6 Bb2 Bd6 O-O O-O'], after='colle')
c('baltic', 1300, D4B, 'Baltic Defense (2…Bf5)', 'b', 'd4 d5 c4 Bf5',
  'Paul Keres of Estonia played it as a young man in the 1930s. The bishop gets out before …e6 locks it in.',
  ['3.Nc3 e6 and …Nf6', '3.cxd5 Bxb1! 4.Rxb1 Qxd5', '…Nc6 and …O-O-O'],
  '3.cxd5 Bxb1 4.Qa4+ comes before White takes back. Play 4…c6 and then sort out the pieces.', [],
  [v('5 Minutes with GM Ben Finegold: Baltic Defense', 'vC8W5ILgTyo'), v('Baltic Defense Explained: 2…Bf5 and Its Traps (Chess Smoker)', 'CjFtGh71Nxo')], via=['cxd5 Bxb1 Qa4+ c6 Rxb1', 'cxd5 Bxb1 Rxb1 Qxd5', 'Nc3 e6', 'Nf3 e6'], after='chigorin')
c('austrian', 1400, D4B, 'Austrian Defense (2…c5)', 'b', 'd4 d5 c4 c5',
  'Known since 1604, when Salvio wrote about it, and studied by Austrian masters early in the 20th century. Black copies the Queen’s Gambit.',
  ['3.cxd5 Nf6! and …Nxd5', '…cxd4 and quick development', 'Trade the center pawns and make a draw or more'],
  'Do not take back with the queen on d5 too soon. 3.cxd5 Qxd5 4.Nf3 cxd4 5.Nc3 costs time.', [],
  [v('The Double Queen’s Gambit Opening (Remote Chess Academy)', '6NHXVG4Efwc'), v('How to destroy the Austrian Defense: know the other side (Sam Asaka)', 'f9xU1rc-ipA')], via=['cxd5 Nf6', 'Nf3 cxd4', 'dxc5 d4'], after='baltic')
c('winaslav', 1600, D4B, 'Slav: Winawer Countergambit', 'b', 'd4 d5 c4 c6 Nc3 e5',
  'Szymon Winawer played it at the start of the 20th century. Black offers a pawn to break out of the quiet Slav.',
  ['4.dxe5 d4 5.Ne4 Qa5+', '4.cxd5 cxd5 5.Nf3 e4', '…Bb4 and quick development'],
  'After 4.dxe5 d4 5.Ne4 Qa5+ 6.Nd2 or 6.Bd2 you win the pawn on e5 back. Do not hurry.', [],
  [v('How to play the Winawer Countergambit With Black (Robert Plunkett)', '2UEofb9FVxw'), v('Kasparov vs Nikolić: Counter the Countergambit (Jozarov)', 'bAnvUCM7CgU')], via=['dxe5 d4 Ne4 Qa5+', 'cxd5 cxd5 Nf3 e4', 'e3 exd4'], after='slav')
c('janowski', 1500, D4B, 'Queen’s Gambit: Janowski', 'b', 'd4 d5 c4 e6 Nc3 a6',
  'Dawid Janowski played it in the early 1900s and it was forgotten for a century. Black waits and prepares …dxc4 and …b5.',
  ['…dxc4 and …b5', '4.cxd5 exd5 with …c6 and …Bd6', '…Nf6 and …c5'],
  'The move …a6 costs time. If White plays c5, hit back with …e5 or …b6.', [],
  [v('Magnus Carlsen’s unusual 3…a6!? in the QGD (Eric Rosen)', 'a_CSiBWECwI'), v('Queen’s Gambit Declined: Janowski Variation', 'UemG0aSeSNI')], via=['cxd5 exd5', 'Nf3 Nf6', 'e4 dxe4'], after='qgd')
c('tartqgd', 1600, D4B, 'Queen’s Gambit: Tartakower', 'b', 'd4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 h6 Bh4 b6',
  'Savielly Tartakower introduced it in 1922. Spassky, Karpov and Kasparov all played it in matches for the world title.',
  ['…Bb7 or …Be6', '…c5 with hanging pawns and active pieces', '…Ne4 to trade'],
  'After cxd5 the pawns on c5 and d5 can become weak. Keep the pieces active around them.', [],
  [v('Tartakower Defense Opening Theory (Hanging Pawns)', 'dsTMMvvFKc8'), v('Queen’s Gambit Declined, Tartakower variation (ChessNetwork)', 'GxGM-_WdZn8')], via=['cxd5 Nxd5 Bxe7 Qxe7 Nxd5 exd5', 'Be2 Bb7', 'Bd3 Bb7', 'Rc1 Bb7'], after='laskerd')
c('semitar', 1500, D4B, 'Semi-Tarrasch Defense', 'b', 'd4 d5 c4 e6 Nc3 Nf6 Nf3 c5',
  'Pillsbury and Alekhine used it, and Keres and Korchnoi after them. Black avoids the isolated pawn by taking back with the knight.',
  ['5.cxd5 Nxd5 6.e4 Nxc3 7.bxc3 cxd4', '…Bb4+ to trade bishops', '…b6 and …Bb7'],
  'White’s passed d-pawn is strong. Polugaevsky and Spassky won famous games with d5.', [],
  [v('Semi-Tarrasch Defense Opening Theory (Hanging Pawns)', 'KNg5A_XZGfY'), v('The Semi-Tarrasch explained by Leinier Domínguez (Chessable)', 'zvVBjUayLhg')], via=['cxd5 Nxd5 e4 Nxc3 bxc3 cxd4 cxd4 Bb4+', 'cxd5 Nxd5 e3 Nc6', 'e3 Nc6'], after='tarrasch')
c('ragozin', 1600, D4B, 'Ragozin Defense', 'b', 'd4 d5 c4 e6 Nf3 Nf6 Nc3 Bb4',
  'Vyacheslav Ragozin developed it in the 1930s. A mix of Queen’s Gambit and Nimzo-Indian, active from the start.',
  ['…dxc4 and …c5', '5.cxd5 exd5 6.Bg5 h6', '5.Qa4+ Nc6'],
  'After 5.Bg5 h6 6.Bxf6 Qxf6 you have the bishops, White has the center.', [],
  [v('Ragozin Defense Opening Theory (Hanging Pawns)', '6oRtSS4lENo'), v('Win with Ragozin Defense (TheChessWorld)', 'asmuH_dL5nQ')], via=['cxd5 exd5 Bg5 h6', 'Bg5 h6 Bxf6 Qxf6', 'Qa4+ Nc6'], after='semitar')
c('tango', 1400, D4B, 'Black Knights’ Tango', 'b', 'd4 Nf6 c4 Nc6',
  'Carlos Torre from Mexico played it in 1925 and Alexander Kevitz in New York. Georgi Orlov brought it back in the 1990s with the new name.',
  ['3.d5 Ne5 and the knights dance', '3.Nf3 e6 and …Bb4+', '3.Nc3 e5'],
  'After 3.d5 Ne5 4.e4 e6 5.f4 Ng6 White’s center looks big. Hit it with …exd5 and …Bc5.', [],
  [v('The Black Knights’ Tango (Saint Louis Chess Club)', 'Bgs2Vrr6OAY'), v('Learn to Play the Black Knights’ Tango! (The Chess Giant)', 'kbCN8Bw_Vf4')], via=['d5 Ne5 e4 e6', 'Nf3 e6 Nc3 Bb4', 'Nf3 e6 a3 d6', 'Nc3 e5'], after='budapest')
c('polish', 1100, D4B, 'Polish Defense (1…b5)', 'b', 'd4 b5',
  'Alexander Wagner of Poland wrote about it shortly before the First World War. Magnus Carlsen has used it for fun in fast games.',
  ['…Bb7 on the long diagonal', '…a6 or …b4 to keep the pawn', '…Nf6, …e6 and …c5'],
  'White gets the center with 2.e4. After 2…Bb7 3.Bxb5 Bxe4 the pawns are even, but White develops faster.', [],
  [v('The Polish Defense (1.d4 b5) (ChessGeek)', 'It2wpUWkJHc'), v('Magnus Carlsen’s 1.d4 b5?! (Magnus Teaches Chess)', 'Zi6vEAPxKQI')], via=['e4 Bb7 Bd3 a6', 'e4 Bb7 f3 a6', 'e4 Bb7 Bxb5 Bxe4', 'Nf3 Bb7'], after='oldbenoni')
c('englishd', 1500, D4B, 'English Defense (2…b6)', 'b', 'd4 e6 c4 b6',
  'Tony Miles, Raymond Keene and other English players built it in the 1970s. Black gives White the center and shoots at it.',
  ['…Bb7 and …Bb4', '…f5 against e4', '…Qh4 when the center shakes'],
  '3.e4 Bb7 4.Bd3 f5!? is wild. 4…Bb4+ and 4…Nc6 are the calmer moves.', [],
  [v('e6 b6 chess opening: Opening Guide (ChessGeek)', 'D-l9c0G5j-s'), v('1…b6 Against 1.e4 & 1.d4 (Remote Chess Academy)', 'twOCQNjeT3M')], via=['e4 Bb7 Nc3 Bb4', 'e4 Bb7 Bd3 Bb4+', 'Nc3 Bb7', 'a3 Bb7'], after='polish')
c('keresd', 1300, D4B, 'Keres Defense (2…Bb4+)', 'b', 'd4 e6 c4 Bb4+',
  'Paul Keres played it in the 1930s and 1940s. It is also called the Kangaroo. Black checks first and decides later.',
  ['3.Bd2 a5 or 3…Bxd2+', '3.Nc3 with a Nimzo-Indian or …c5 and …f5', '…d6 and …e5'],
  'Trade the bishop, then put your pawns on dark squares.', [],
  [v('Confront D4! Learn the Keres Defense (William Huynh)', '54ky4iwj5CI'), v('Nobody Expects THIS Setup: Keres Defense (Miodrag Perunovic)', 'pD7E8S3Tboo')], via=['Bd2 a5', 'Nc3 c5', 'Nd2 d5'], after='englishd')
c('stonedutch', 1400, D4B, 'Dutch: Stonewall', 'b', 'd4 f5 g3 Nf6 Bg2 e6 c4 d5',
  'Mikhail Botvinnik won many games with it in the 1930s and 1940s. Four pawns make a wall, and the knight sits on e4.',
  ['…c6, …Bd6 and …O-O', '…Ne4 and …Qe7', '…b6 and …Bb7, or …Bd7-e8-h5'],
  'The square e5 belongs to White. Trade the dark-squared bishops only when White has to spend time on it.', [],
  [v('Rapport’s Stonewall Dutch Quickstarter Guide (GingerGM)', 'NhVjALjT4Ao')], via=['Nf3 c6 O-O Bd6', 'Nh3 c6'], after='dutch')
c('mieses', 900, FL, 'Mieses Opening (1.d3)', 'w', 'd3',
  'Jacques Mieses played it, and Garry Kasparov chose it against the computer Deep Blue in 1997 to get it out of its book.',
  ['e4 and g3 with a King’s Indian Attack', 'c4 with an English', 'Nf3, Bg2 and O-O'],
  'You give Black the center. Strike at it with e4 or c4 in time.', [],
  [v('Learn to Play the Mieses Opening! (The Chess Giant)', 'bE3zO5hIrMM'), v('Mieses Opening Explained (ChessDoctrine)', 'DzwCSA2dqcs')], via=['d5 Nf3', 'e5 Nf3 Nc6 g3', 'Nf6 Nf3'], after='saragossa')
c('alien', 1000, E4, 'Caro-Kann: Alien Gambit', 'w', 'e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nf6 Ng5 h6 Nxf7',
  'Volen Dyulgerov, known online as Witty Alien, made it famous. After 5…h6 the knight takes on f7 and drags the king into the open.',
  ['6.Nxf7 Kxf7 7.Nf3 and the king has no shelter', 'Bc4+ and Ne5+ against the bare king', 'Qe2, O-O-O and all pieces into the attack', 'Without 5…h6 play a normal game: Bd3, N1f3 and O-O'],
  'It is a gamble. White has only a pawn for the knight, and with exact play Black is clearly better. It works best in fast games.', [],
  [v('Learn the Alien Gambit in 15 Minutes (Remote Chess Academy)', 'kPjJUoVahfs'), v('Alien Gambit: Traps, Ideas, Refutation (Hanging Pawns)', 'JaSEq5Mq2lk')],
  via=['Kxf7 Nf3 c5 Bc4+ e6 Qe2', 'Kxf7 Nf3 e6 Ne5+ Kg8 Ng6', 'Kxf7 Nf3 Bf5 Ne5+ Kg8 Bc4+', 'Kxf7 Nf3 Bg4 Ne5+ Ke8 Nxg4', 'Kxf7 Nf3 g6 Bc4+ Kg7 O-O',
       'Kxf7 Nf3 Nbd7 Bc4+ e6 Qe2', 'Kxf7 Nf3 Kg8 Bc4+ Nd5 Bd3', 'Kxf7 Nf3 Be6 Bd3', 'Qa5+ Bd2'], after='panov')
c('martian', 1200, E4, 'Caro-Kann: Martian Gambit', 'w', 'e4 c6 d4 d5 Nc3 dxe4 Nxe4 Bf5 Ng5 Bg6 N1f3 h6 Ne6',
  'The sister of the Alien Gambit, also from Witty Alien and used when Black plays 4…Bf5. After 6…h6 the knight jumps to e6 and blocks the whole black position.',
  ['7.Ne6 fxe6 8.Ne5 against the bishop on g6', 'Nxg6 or Qh5+ when the light squares give way', 'Bc4, Qe2 and O-O with pressure on e6', 'Without 6…h6 play a normal game: Bd3 and O-O'],
  'Black is better if they know 8…Bh7 or 8…Bf5. Keep developing with threats, White has only positional pressure for the knight.', [],
  [v('Can GM Fabiano Caruana survive the Martian Gambit? (Witty Alien)', 'zR-a79Mclbw'), v('The Martian Gambit against the Caro-Kann (Izaan Chess)', 'LMr5cIVKWU8')],
  via=['fxe6 Ne5 Bf7 Bc4 Nf6 Qe2', 'fxe6 Ne5 Bh7 Bd3 Nf6', 'fxe6 Ne5 Bf5 g4 Bh7 Bc4', 'fxe6 Ne5 Qd6 Nxg6', 'fxe6 Ne5 Nf6 Nxg6', 'fxe6 Ne5 Qxd4 Nxg6', 'Qd6 Nxf8', 'Qc8 Nxf8', 'Qb6 Ne5'], after='alien')

HISTORICAL = set('moller steinitzg hanstein alapinop portop lopezop vdamiano vgreco chigfr cunning steinruy birdruy cozio cordel hungar scotchst rub4 lowen sicpin nimzsic '
                 'owen stgeorge oldbenoni cambridge laskerd anderssen kruijs saragossa evans muzio kiese allgaier kbg bishop boden urusov centre danish ponziani philidor philctr calabrese '
                 'falkbeer chigorin albin from staunton breyer mason tartkg franken viennam canal chatard f4sic bowdler velim alek4 modstein smysruy kgdecl ulvestad '
                 'fritz okelly maccut rubinfr bronlars kid4 samnimzo baltic austrian winaslav janowski tango polish englishd keresd stonedutch mieses'.split())     # the filter “Historical”: played long ago, rare today


_roots = {}


def course_for(board, side=None):
    """Deepest course whose starting position occurs in the game so far."""
    if not _roots:
        for x in COURSES:
            b = chess.Board()
            for t in x['line'].split():
                b.push_san(t)
            _roots.setdefault(b.epd(), []).append(x)
            for line in x['via']:           # the key moves also belong to this course
                n = b.copy()
                for t in line.split():
                    mine = n.turn == (x['side'] == 'w')
                    n.push_san(t)
                    if mine:
                        _roots.setdefault(n.epd(), []).append(x)
    if board.root() != chess.Board():
        return None
    b, best = chess.Board(), None
    for m in board.move_stack[:24]:
        b.push(m)
        hits = [x for x in _roots.get(b.epd(), ()) if side is None or x['side'] == side]
        best = hits[0] if hits else best
    return best


# The filter “Against”: (id, opening of the opponent, side of the learner, lines that define it, courses with an answer to it).
# tests/test_core.py checks the last column against the lines of the courses.
_E5 = ('italian evans fried maxlange nakhmanson jerome ruy scotch scotchg goring vienna viennag allgaier kg kbg kiese muzio fourkn halloween '
       'belgrade cochrane bishop urusov boden centre danish ponziani vpetrov vphilidor moller steinitzg hanstein vdamiano vgreco alapinop portop '
       'lopezop canal exruy viennam breyer mason tartkg')
AGAINST = [dict(id=i, name=n, side=s, lines=l.split(' | '), courses=c.split()) for i, n, s, l, c in (
    ('e5', '1…e5', 'w', 'e4 e5', _E5),
    ('petrov', 'Petrov Defense', 'w', 'e4 e5 Nf3 Nf6', 'vpetrov cochrane'),
    ('philidor', 'Philidor Defense', 'w', 'e4 e5 Nf3 d6', 'vphilidor'),
    ('sicilian', 'Sicilian Defense', 'w', 'e4 c5', 'opensic alapin closedsic grandprix morra wingsic rosso moscow keresatt velim f4sic bowdler'),
    ('najdorf', 'Sicilian: Najdorf', 'w', 'e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6', 'opensic'),
    ('dragon', 'Sicilian: Dragon', 'w', 'e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6', 'opensic'),
    ('french', 'French Defense', 'w', 'e4 e6', 'vfrench milner wingfr ortho duhm kia chigfr chatard'),
    ('caro', 'Caro-Kann Defense', 'w', 'e4 c6', 'vcaro fantasy hillbilly panov alien martian'),
    ('scandi', 'Scandinavian Defense', 'w', 'e4 d5', 'vscandi tennison'),
    ('alekhine', 'Alekhine Defense', 'w', 'e4 Nf6', 'valekhine alek4'),
    ('pirc', 'Pirc Defense', 'w', 'e4 d6', 'vpirc'),
    ('modern', 'Modern Defense', 'w', 'e4 g6', 'vmodern'),
    ('d5', '1…d5', 'w', 'd4 d5', 'qgdw qgaw slavw marshsemi geller london colle stonewall veresov richter bdg valbin collez'),
    ('qgd', 'Queen’s Gambit Declined', 'w', 'd4 d5 c4 e6', 'qgdw marshsemi'),
    ('qga', 'Queen’s Gambit Accepted', 'w', 'd4 d5 c4 dxc4', 'qgaw'),
    ('slav', 'Slav Defense', 'w', 'd4 d5 c4 c6', 'slavw geller'),
    ('semislav', 'Semi-Slav Defense', 'w', 'd4 d5 c4 c6 Nf3 Nf6 Nc3 e6', 'qgdw slavw'),
    ('tarrasch', 'Tarrasch Defense', 'w', 'd4 d5 c4 e6 Nc3 c5', 'qgdw'),
    ('albin', 'Albin Countergambit', 'w', 'd4 d5 c4 e5', 'valbin'),
    ('nf6', '1…Nf6', 'w', 'd4 Nf6', 'catalan tromp torre vkid vgrun vnimzo vbenoni vbenko vbudapest kid4 samnimzo'),
    ('nimzo', 'Nimzo-Indian Defense', 'w', 'd4 Nf6 c4 e6 Nc3 Bb4', 'vnimzo samnimzo'),
    ('kid', 'King’s Indian Defense', 'w', 'd4 Nf6 c4 g6 Nc3 Bg7', 'vkid kid4'),
    ('grunfeld', 'Grünfeld Defense', 'w', 'd4 Nf6 c4 g6 Nc3 d5', 'vgrun'),
    ('benoni', 'Benoni and Benko', 'w', 'd4 Nf6 c4 c5', 'vbenoni vbenko'),
    ('budapest', 'Budapest Gambit', 'w', 'd4 Nf6 c4 e5', 'vbudapest'),
    ('dutch', 'Dutch Defense', 'w', 'd4 f5', 'vdutch staunton'),
    ('englund', 'Englund Gambit', 'w', 'd4 e5', 'venglund'),
    ('italian', 'Italian Game', 'b', 'e4 e5 Nf3 Nc6 Bc4', 'e5black traxler rousseau shilling vevans hungar ulvestad fritz'),
    ('fried', 'Fried Liver and Knight Attack', 'b', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5', 'e5black traxler ulvestad fritz'),
    ('evans', 'Evans Gambit', 'b', 'e4 e5 Nf3 Nc6 Bc4 Bc5 b4', 'vevans'),
    ('ruy', 'Ruy Lopez', 'b', 'e4 e5 Nf3 Nc6 Bb5', 'e5black berlin morphy schliemann marshall steinruy birdruy cozio cordel modstein smysruy openruy'),
    ('scotch', 'Scotch Game', 'b', 'e4 e5 Nf3 Nc6 d4', 'e5black scotchst'),
    ('fourkn', 'Four Knights Game', 'b', 'e4 e5 Nf3 Nc6 Nc3', 'e5black rub4'),
    ('ponziani', 'Ponziani Opening', 'b', 'e4 e5 Nf3 Nc6 c3', 'e5black'),
    ('vienna', 'Vienna Game', 'b', 'e4 e5 Nc3', 'e5black franken'),
    ('kg', 'King’s Gambit', 'b', 'e4 e5 f4', 'e5black falkbeer cunning kgdecl'),
    ('bishop', 'Bishop’s Opening', 'b', 'e4 e5 Bc4', 'e5black calabrese'),
    ('danish', 'Center Game and Danish Gambit', 'b', 'e4 e5 d4', 'e5black'),
    ('opensic', 'Open Sicilian', 'b', 'e4 c5 Nf3 d6 d4 | e4 c5 Nf3 Nc6 d4 | e4 c5 Nf3 e6 d4', 'najdorf dragon schev classical antisic accdragon svesh taimanov kan lowen sicpin'),
    ('alapin', 'Alapin Sicilian', 'b', 'e4 c5 c3', 'antisic'),
    ('morra', 'Smith-Morra Gambit', 'b', 'e4 c5 d4', 'antisic'),
    ('closed', 'Closed Sicilian and Grand Prix', 'b', 'e4 c5 Nc3', 'antisic'),
    ('rosso', 'Moscow and Rossolimo', 'b', 'e4 c5 Nf3 d6 Bb5+ | e4 c5 Nf3 Nc6 Bb5', 'antisic'),
    ('qg', 'Queen’s Gambit', 'b', 'd4 d5 c4', 'qgd qga slav semislav tarrasch hennig albin chigorin cambridge laskerd janowski tartqgd winaslav semitar ragozin baltic austrian'),
    ('c4', '1…Nf6 2.c4', 'b', 'd4 Nf6 c4', 'nimzo qid bogo kid grunfeld benoni benko blumenfeld budapest fajaro oldindian vcatalan tango'),
    ('catalan', 'Catalan Opening', 'b', 'd4 Nf6 c4 e6 g3', 'vcatalan'),
    ('london', 'London System', 'b', 'd4 Nf6 Nf3 e6 Bf4 | d4 d5 Bf4 | d4 Nf6 Bf4', 'vlondon'),
    ('torre', 'Torre Attack', 'b', 'd4 Nf6 Nf3 e6 Bg5', 'vlondon'),
    ('tromp', 'Trompowsky Attack', 'b', 'd4 Nf6 Bg5', 'vtromp'),
    ('jobava', 'Jobava London and Veresov', 'b', 'd4 d5 Nc3', 'vjobava'),
    ('bdg', 'Blackmar-Diemer Gambit', 'b', 'd4 d5 e4', 'vbdg'),
    ('staunton', 'Staunton Gambit', 'b', 'd4 f5 e4', 'dutch'),
    ('english', 'English Opening', 'b', 'c4', 'venglish'),
    ('reti', 'Réti Opening', 'b', 'Nf3', 'vreti'),
    ('bird', 'Bird Opening', 'b', 'f4', 'from'))]
