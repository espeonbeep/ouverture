"""Move ratings by the expected-points model (as on chess.com).

An engine score is converted into an expected result between 0 and 1. What counts
is how much of it a move gives away.
"""
import math
import chess

MATE = 10000
# key: name, glyph, colour
KINDS = {
    'brilliant': ('Brilliant', '!!', '#1f9d93'),
    'great': ('Great', '!', '#4a7fa8'),
    'best': ('Best', '★', '#6d9a3c'),
    'excellent': ('Excellent', '✓', '#7fa650'),
    'good': ('Good', '✓', '#7d9c78'),
    'book': ('Book', 'B', '#9a7a58'),
    'forced': ('Forced', '→', '#7d8580'),
    'inaccuracy': ('Inaccuracy', '?!', '#d9a531'),
    'miss': ('Miss', '×', '#d9694f'),
    'mistake': ('Mistake', '?', '#dc8034'),
    'blunder': ('Blunder', '??', '#c23b30'),
}
ORDER = list(KINDS)
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 100}


def expected(cp):
    """Expected result for the side from whose view cp is given."""
    cp = max(-MATE, min(MATE, cp))
    return 1 / (1 + math.exp(-0.00368208 * cp))


def see(board, sq, side):
    """Material `side` wins by starting to capture on sq (static exchange)."""
    b = board.copy(stack=False)
    b.turn = side
    victim = b.piece_type_at(sq)
    if not victim:
        return 0
    best = None
    for f in b.attackers(side, sq):
        m = chess.Move(f, sq, chess.QUEEN if b.piece_type_at(f) == chess.PAWN and chess.square_rank(sq) in (0, 7) else None)
        if b.is_legal(m) and (best is None or VAL[b.piece_type_at(f)] < VAL[b.piece_type_at(best.from_square)]):
            best = m
    if best is None:
        return 0
    b.push(best)
    return max(0, VAL[victim] - see(b, sq, not side))


def is_sacrifice(board, move):
    """Does the move offer at least a minor piece for less material?"""
    me = board.turn
    if board.is_check() and board.legal_moves.count() < 3:
        return False
    got = 0 if board.is_en_passant(move) else VAL.get(board.piece_type_at(move.to_square), 0)
    after = board.copy(stack=False)
    after.push(move)
    lost = max((see(after, s, not me) for s in chess.SquareSet(after.occupied_co[me])
                if after.piece_type_at(s) not in (chess.PAWN, chess.KING)), default=0)
    before = max((see(board, s, not me) for s in chess.SquareSet(board.occupied_co[me])
                  if board.piece_type_at(s) not in (chess.PAWN, chess.KING)), default=0)
    # a piece that was already hanging is no new sacrifice
    return lost - got >= 2 and lost > before


def classify(board, move, best_cp, after_cp, best_move=None, second_cp=None, in_book=False, prev_loss=0.0):
    """All cp values from White's view. Returns (kind, loss)."""
    s = 1 if board.turn else -1
    e_best, e_after = expected(s * best_cp), expected(s * after_cp)
    played_best = best_move is not None and move == best_move
    loss = 0.0 if played_best else max(0.0, e_best - e_after)
    if in_book and loss < 0.10:
        return 'book', loss
    if board.legal_moves.count() == 1:
        return 'forced', 0.0
    if loss <= 0.02 and e_after >= 0.45 and e_best < 0.95 and is_sacrifice(board, move):
        return 'brilliant', loss
    if played_best:         # only the engine's first choice; an equally good move is excellent
        if second_cp is not None:
            gap = e_best - expected(s * second_cp)
            recapture = bool(board.move_stack) and board.peek().to_square == move.to_square and board.is_capture(move)
            if gap >= 0.10 and not recapture and e_best >= 0.4 and expected(s * second_cp) < 0.9:
                return 'great', 0.0
        return 'best', loss
    if loss <= 0.02:
        return 'excellent', loss
    if loss <= 0.05:
        return 'good', loss
    if prev_loss >= 0.10 and loss >= 0.10 and e_best >= 0.6 and e_after >= 0.4:
        return 'miss', loss
    if loss <= 0.10:
        return 'inaccuracy', loss
    if loss <= 0.20:
        return 'mistake', loss
    return 'blunder', loss


def accuracy(losses):
    """Accuracy in percent from the expected points lost."""
    if not losses:
        return None
    a = [max(0, min(100, 103.1668 * math.exp(-0.04354 * x * 100) - 3.1669)) for x in losses]
    harm = len(a) / sum(1 / max(x, 1) for x in a)
    return round((sum(a) / len(a) + harm) / 2, 1)


def fmt(cp):
    if cp is None:
        return ''
    if abs(cp) == MATE:
        return '#'
    if abs(cp) > MATE - 500:
        return f"{'' if cp > 0 else '-'}M{MATE - abs(cp)}"
    return f'{cp / 100:+.1f}'
