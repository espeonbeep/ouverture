"""The coach: puts moves into words. Everything is derived from the position itself, the book and the engine's best reply.

explain()  one sentence on what a move does
lesson()   what there is to say about a move: idea, principle, what went wrong, better move, plan
comment()  the same as the horse says it, and what the learner can ask back
threats()  what the opponent is up to
plan()     what to do next
"""
import re

import chess

from . import names
from .content import course_for
from .principles import BY_KEY
from .rating import MATE, VAL, expected, fmt, see

N = {chess.PAWN: 'pawn', chess.KNIGHT: 'knight', chess.BISHOP: 'bishop', chess.ROOK: 'rook', chess.QUEEN: 'queen', chess.KING: 'king'}
CENTER = {chess.D4: 'd4', chess.E4: 'e4', chess.D5: 'd5', chess.E5: 'e5'}
SIDE = {True: 'White', False: 'Black'}
sq = chess.square_name


def lower(s):
    return s[:1].lower() + s[1:]


def join(xs):
    if len(xs) == 1:
        return xs[0]
    return ', '.join(xs[:-1]) + (', and ' if any(' and ' in x for x in xs) else ' and ') + xs[-1]


def _pins(b, a, s):
    """Is the king or a more valuable piece standing behind the piece on s, seen from a?"""
    behind = [q for q in chess.SquareSet(chess.ray(a, s)) if s in chess.SquareSet(chess.between(a, q)) and b.piece_at(q)]
    if not behind:
        return False
    q = min(behind, key=lambda x: chess.square_distance(a, x))
    return b.color_at(q) == b.color_at(s) and VAL[b.piece_type_at(q)] > max(VAL[b.piece_type_at(s)], VAL[b.piece_type_at(a)], 3)


def _targets(b, s, me):
    """Enemy pieces attacked from s that are worth taking."""
    v = VAL[b.piece_type_at(s)]
    return [t for t in b.attacks(s) if b.color_at(t) == (not me)
            and (b.piece_type_at(t) == chess.KING or VAL[b.piece_type_at(t)] > v or see(b, t, me) > 0)]


def explain(board, move):
    """One sentence on what the move does."""
    me, pt = board.turn, board.piece_type_at(move.from_square)
    a = board.copy(stack=False)
    a.push(move)
    out = []
    if a.is_checkmate():
        return 'Checkmate.'
    if board.is_castling(move):
        out.append('tucks the king away and brings a rook into play')
    elif board.is_capture(move):
        v = board.piece_type_at(move.to_square) or chess.PAWN
        back = bool(board.move_stack) and board.peek().to_square == move.to_square
        out.append(f"{'recaptures' if back else 'takes'} the {N[v]} on {sq(move.to_square)}")
    if move.promotion:
        out.append(f'promotes to a {N[move.promotion]}')

    home = chess.BB_RANK_1 if me else chess.BB_RANK_8
    hit = [CENTER[s] for s in CENTER if s in a.attacks(move.to_square)]
    aim = _targets(a, move.to_square, me)
    safe = see(a, move.to_square, not me) == 0
    if len(aim) >= 2 and safe:
        aim.sort(key=lambda s: -VAL[a.piece_type_at(s)])
        out.append(f"forks {join(['the ' + N[a.piece_type_at(s)] for s in aim[:2]])}")
    elif a.is_check():
        out.append('gives check')

    if pt in (chess.KNIGHT, chess.BISHOP) and chess.BB_SQUARES[move.from_square] & home and not board.is_capture(move):
        if pt == chess.BISHOP and move.to_square in (chess.B2, chess.G2, chess.B7, chess.G7):
            out.append('puts the bishop on the long diagonal')
        else:
            out.append(f'develops the {N[pt]}' + (f' and controls {join(hit)}' if hit else ''))
    elif pt == chess.PAWN and not board.is_capture(move):
        if move.to_square in CENTER:
            out.append('claims the center')
        elif hit:
            out.append(f'takes control of {join(hit)}')
        if len(aim) < 2:
            for s in a.attacks(move.to_square):
                if a.color_at(s) == (not me) and a.piece_type_at(s) != chess.KING:
                    out.append(f'attacks the pawn on {sq(s)}' if a.piece_type_at(s) == chess.PAWN else f'hits the {N[a.piece_type_at(s)]} on {sq(s)}')
        opened = [s for s in board.pieces(chess.BISHOP, me) if len(a.attacks(s)) - len(board.attacks(s)) >= 2]
        if opened and move.to_square not in CENTER:
            out.append('opens a diagonal for the bishop')
        if _passed(a, move.to_square, me) and chess.popcount(a.occupied) < 20:
            out.append('advances the passed pawn')
    elif pt == chess.ROOK and not board.is_capture(move):
        f = chess.BB_FILES[chess.square_file(move.to_square)]
        if chess.square_rank(move.to_square) == (6 if me else 1):
            out.append('reaches the seventh rank' if me else 'reaches the second rank')
        elif not a.pawns & f:
            out.append(f'takes the open {"abcdefgh"[chess.square_file(move.to_square)]}-file')
        elif not a.pawns & a.occupied_co[me] & f:
            out.append(f'uses the half-open {"abcdefgh"[chess.square_file(move.to_square)]}-file')

    if pt != chess.PAWN and len(aim) < 2:
        for s in a.attacks(move.to_square):
            if a.color_at(s) == (not me) and a.piece_type_at(s) != chess.KING and s not in board.attacks(move.from_square) and see(a, s, me) > 0:
                out.append(f'threatens the {N[a.piece_type_at(s)]} on {sq(s)}')
                break
    if pt in (chess.BISHOP, chess.ROOK, chess.QUEEN):
        for s in a.attacks(move.to_square):
            if a.color_at(s) == (not me) and a.piece_type_at(s) not in (chess.PAWN, chess.KING) and _pins(a, move.to_square, s) \
                    and not (s in board.attacks(move.from_square) and _pins(board, move.from_square, s)):
                out.append(f'pins the {N[a.piece_type_at(s)]} on {sq(s)}')
                break
    saved = [s for s in chess.SquareSet(board.occupied_co[me]) if board.piece_type_at(s) != chess.KING and see(board, s, not me) > 0
             and s != move.from_square and a.color_at(s) == me and see(a, s, not me) == 0]
    if saved:
        out.append(f'protects {sq(saved[0])}')
    elif see(board, move.from_square, not me) > 0 and not board.is_capture(move) and pt != chess.PAWN and safe:
        out.append('steps out of the attack')
    out = list(dict.fromkeys(out))[:3]
    if not out:
        end = chess.popcount(board.occupied) <= 12
        out = [{chess.PAWN: 'gains space', chess.KING: 'activates the king' if end else 'moves the king'}.get(pt, f'repositions the {N[pt]}')]
    s = join(out)
    return s[0].upper() + s[1:] + '.'


# ---------------------------------------------------------------- pieces of judgement

def _passed(b, s, me):
    if b.piece_type_at(s) != chess.PAWN:
        return False
    f, r = chess.square_file(s), chess.square_rank(s)
    return not any(abs(chess.square_file(q) - f) <= 1 and (chess.square_rank(q) > r if me else chess.square_rank(q) < r) for q in b.pieces(chess.PAWN, not me))


def _isolated(b, s):
    f = chess.square_file(s)
    return not any(abs(chess.square_file(q) - f) == 1 for q in b.pieces(chess.PAWN, b.color_at(s)))


def _undeveloped(b, me):
    r = 0 if me else 7
    return [chess.square(f, r) for f, pt in ((1, chess.KNIGHT), (6, chess.KNIGHT), (2, chess.BISHOP), (5, chess.BISHOP))
            if b.piece_at(chess.square(f, r)) == chess.Piece(pt, me)]


def _endgame(b):
    return sum(VAL[p.piece_type] for p in b.piece_map().values() if p.piece_type not in (chess.PAWN, chess.KING)) <= 20


def material(b, me):
    return sum(VAL[p.piece_type] * (1 if p.color == me else -1) for p in b.piece_map().values() if p.piece_type != chess.KING)


def principle(board, move, good=True):
    """(key, sentence) of the basic principle the move follows (good) or breaks (not good), or None."""
    me, pt, ply = board.turn, board.piece_type_at(move.from_square), board.ply()
    a = board.copy(stack=False)
    a.push(move)
    cap, to = board.is_capture(move), move.to_square
    rest = _undeveloped(board, me)
    opening = ply < 24 and len(rest) >= 1 and not _endgame(board)
    if not good:
        for s in chess.SquareSet(a.occupied_co[me]):
            if a.piece_type_at(s) not in (chess.PAWN, chess.KING) and see(a, s, not me) >= 2 and not (cap and s == to and VAL.get(board.piece_type_at(to), 0) >= see(a, s, not me)):
                return 'hanging', f'The {N[a.piece_type_at(s)]} on {sq(s)} can be taken. Check every piece before you let go of a move.'
        if opening and pt == chess.QUEEN and len(rest) >= 3 and not cap:
            return 'queen', 'The queen goes out while most pieces are still at home. She will be chased around.'
        k = a.king(me)
        if pt == chess.PAWN and chess.square_file(k) in (0, 1, 2, 6, 7) and abs(chess.square_file(k) - chess.square_file(move.from_square)) <= 1 \
                and chess.square_rank(k) in ((0, 1) if me else (6, 7)) and not _endgame(board) and ply > 10:
            return 'shield', 'This pawn was guarding your king. The hole it leaves does not close again.'
        if opening and pt == chess.KING and not board.is_castling(move) and board.has_castling_rights(me):
            return 'castle', 'The king has lost the right to castle and stays in the center.'
        if opening and pt in (chess.KNIGHT, chess.BISHOP) and move.from_square not in rest and not cap and see(board, move.from_square, not me) == 0:
            return 'once', f'The {N[pt]} moves a second time while {join([N[board.piece_type_at(s)] + " " + sq(s) for s in rest[:2]])} still wait{"s" if len(rest) == 1 else ""} at home.'
        if pt == chess.KNIGHT and chess.square_file(to) in (0, 7) and not cap:
            return 'rim', 'On the edge a knight reaches only half as many squares.'
        if opening and pt == chess.PAWN and chess.square_file(to) in (0, 1, 6, 7) and len(rest) >= 3:
            return 'develop', 'A pawn move on the edge does not bring a piece into play. Development comes first.'
        return None
    if board.is_castling(move):
        return 'castle', 'King safe, rook in play: two jobs in one move.'
    if len([1 for s in _targets(a, to, me)]) >= 2 and see(a, to, not me) == 0:
        return 'fork', 'One move, two targets. The opponent can only save one of them.'
    if pt in (chess.BISHOP, chess.ROOK, chess.QUEEN) and any(
            a.color_at(s) == (not me) and a.piece_type_at(s) not in (chess.PAWN, chess.KING) and _pins(a, to, s) for s in a.attacks(to)) \
            and not any(board.color_at(s) == (not me) and _pins(board, move.from_square, s) for s in board.attacks(move.from_square)):
        return 'pin', 'A pinned piece cannot move freely, so it is a good target for a second attacker.'
    if opening and move.from_square in rest:
        return 'develop', 'One more piece has joined the party.' if len(rest) > 1 else 'And that was the last one, all your knights and bishops are out.'
    if opening and pt == chess.PAWN and (to in CENTER or cap and to in CENTER):
        return 'center', 'Whoever holds the center has more room for the pieces.'
    if pt == chess.PAWN and _passed(a, to, me) and _endgame(board):
        return 'passed', 'The closer it gets to promotion, the more pieces it ties down.'
    if pt == chess.KING and _endgame(board) and min(chess.square_distance(to, s) for s in CENTER) < min(chess.square_distance(move.from_square, s) for s in CENTER):
        return 'king_active', 'In the endgame the king belongs in the center.'
    if pt == chess.ROOK:
        f = chess.BB_FILES[chess.square_file(to)]
        if chess.square_rank(to) == (6 if me else 1):
            return 'seventh', 'From there the rook attacks pawns sideways and cuts off the king.'
        if any(_passed(a, s, me) and (chess.square_rank(s) > chess.square_rank(to)) == me for s in a.pieces(chess.PAWN, me) if chess.square_file(s) == chess.square_file(to)) and _endgame(board):
            return 'rook_behind', 'From behind, the rook gains room with every step of the pawn.'
        if not a.pawns & f:
            return 'open_file', 'Only an open file lets a rook use its full reach.'
    if pt == chess.KNIGHT and chess.square_rank(to) in ((3, 4, 5) if me else (2, 3, 4)) and a.is_attacked_by(me, to) \
            and any(a.piece_type_at(s) == chess.PAWN for s in a.attackers(me, to)) \
            and not any(abs(chess.square_file(q) - chess.square_file(to)) == 1 and (chess.square_rank(q) > chess.square_rank(to)) == me for q in a.pieces(chess.PAWN, not me)):
        return 'outpost', 'No enemy pawn can ever drive this knight away.'
    if cap and to != move.from_square and VAL.get(board.piece_type_at(to), 0) == VAL[pt] >= 3 and material(board, me) >= 2:
        return 'ahead', 'You are ahead, so every trade brings you closer to a win.'
    if pt == chess.PAWN and not cap and any(a.piece_type_at(s) == chess.PAWN and a.color_at(s) != me for s in a.attacks(to)):
        return 'break', 'A pawn that touches an enemy pawn opens lines for your pieces.'
    if _isolated_target(a, to, me):
        return 'weak_pawn', 'An isolated pawn needs pieces to protect it. Keep up the pressure.'
    return None


def _isolated_target(a, to, me):
    return a.piece_type_at(to) != chess.PAWN and any(a.piece_type_at(s) == chess.PAWN and a.color_at(s) != me and _isolated(a, s) for s in a.attacks(to))


def threats(board):
    """What the opponent would do if it were their turn (for the side to move)."""
    if board.is_check() or board.is_game_over():
        return ''
    b = board.copy(stack=False)
    me = b.turn
    b.push(chess.Move.null())
    for m in b.legal_moves:
        b.push(m)
        mate = b.is_checkmate()
        b.pop()
        if mate:
            return f'Careful: {SIDE[not me]} threatens mate with {names.san(b.san(m))}.'
    worst = max(((see(b, s, not me), s) for s in chess.SquareSet(b.occupied_co[me]) if b.piece_type_at(s) != chess.KING), default=(0, 0))
    if worst[0] >= 1:
        return f'{SIDE[not me]} is attacking your {N[board.piece_type_at(worst[1])]} on {sq(worst[1])}.'
    return ''


LOSS = {1: 'a pawn', 2: 'two pawns’ worth of material', 3: 'a piece', 4: 'a piece and a pawn', 5: 'a rook', 6: 'a rook and a pawn', 7: 'a lot of material', 8: 'the queen for a pawn', 9: 'the queen'}


def punish(before, move, pv):
    """What the best reply does to a weak move, from the engine's line after it."""
    me = before.turn
    b = before.copy()
    b.push(move)
    if not pv:
        return ''
    c, sans, start = b.copy(), [], material(before, me)
    worst_at, low = 0, start
    for i, m in enumerate(pv[:9]):
        if m not in c.legal_moves:
            break
        cap = c.is_capture(m)
        sans.append(c.san(m))
        c.push(m)
        quiet = not (cap and c.is_attacked_by(c.turn, m.to_square))
        if quiet and material(c, me) < low:
            low, worst_at = material(c, me), i + 1
        if c.is_checkmate():
            line = names.san_line(sans, b.ply())
            return f'It runs into mate: {line}' if c.turn == me else ''
    final = material(c, me)
    line = names.san_line(sans[:max(1, worst_at)], b.ply())
    lost = start - max(low, final - 1 if final < start else final)
    if worst_at and lost >= 1:
        return f'It loses {LOSS.get(lost, "a lot of material")}: {line}.'
    r = pv[0]
    return f'The reply {names.san(b.san(r))} is strong. It {lower(explain(b, r))}'


def plan(board, me):
    """One or two sensible next steps, read from the position."""
    b, out = board, []
    if _endgame(b):
        k = b.king(me)
        mine = [s for s in b.pieces(chess.PAWN, me) if _passed(b, s, me)]
        if mine:
            s = max(mine, key=lambda x: chess.square_rank(x) if me else -chess.square_rank(x))
            out.append(('passed', f'Support the passed pawn on {sq(s)}' + (' with a rook behind it.' if b.pieces(chess.ROOK, me) else ' and bring the king along.')))
        if min(chess.square_distance(k, s) for s in CENTER) > 1:
            out.append(('king_active', 'Bring your king towards the center.'))
    else:
        rest = _undeveloped(b, me)
        if rest and b.ply() < 40:
            out.append(('develop', f'Bring out {join(["the " + N[b.piece_type_at(s)] + " on " + sq(s) for s in rest])}.'))
        if b.has_castling_rights(me) and b.ply() < 40:
            out.append(('castle', 'Get the king castled soon.'))
        km, ko = chess.square_file(b.king(me)), chess.square_file(b.king(not me))
        if not out and (km <= 2 and ko >= 5 or km >= 5 and ko <= 2):
            out.append((None, f'The kings stand on opposite wings. Push the pawns in front of the {"black" if me else "white"} king.'))
        weak = [s for s in b.pieces(chess.PAWN, not me) if _isolated(b, s)]
        openf = [f for f in range(8) if not b.pawns & chess.BB_FILES[f]]
        rooks = {chess.square_file(s) for s in b.pieces(chess.ROOK, me)}
        if openf and not rooks & set(openf) and rooks:
            out.append(('open_file', f'Put a rook on the open {"abcdefgh"[openf[0]]}-file.'))
        if weak:
            out.append(('weak_pawn', f'The pawn on {sq(weak[0])} is isolated. Block it, then attack it.'))
    if len(out) < 2 and not b.is_game_over():
        pieces = [s for s in chess.SquareSet(b.occupied_co[me]) if b.piece_type_at(s) in ((chess.KNIGHT, chess.BISHOP) if _undeveloped(b, me) else (chess.KNIGHT, chess.BISHOP, chess.ROOK))]
        if pieces:
            reach = lambda s: len([t for t in b.attacks(s) if b.color_at(t) != me]) / {chess.KNIGHT: 8, chess.BISHOP: 13, chess.ROOK: 14}[b.piece_type_at(s)]
            s = min(pieces, key=reach)
            if reach(s) < .35:
                out.append(('worst', f'Your {N[b.piece_type_at(s)]} on {sq(s)} does little. Find it a better square.'))
    return out[:2]


PRAISE = {
    'brilliant': 'Wow, what a move! You gave up material, and it works.',
    'great': 'Well spotted! Nothing else would have held your position together.',
    'best': 'Exactly what I would have played.', 'excellent': 'Very good, it hardly gets stronger than that.',
    'good': 'Solid. There was something a bit better, though.', 'book': 'Straight from the book.', 'forced': 'Well, there was nothing else to play.',
    'inaccuracy': 'Not quite, that is a little too generous to your opponent.', 'miss': 'Oh, you had a big chance here and let it slip.',
    'mistake': 'That makes your life a lot harder.', 'blunder': 'Ouch, that one hurts.',
}
BAD = ('inaccuracy', 'miss', 'mistake', 'blunder')


def lesson(board, move, kind=None, pre=None, post=None, detail='full', side=None):
    """Full comment on a move: list of (heading, text, principle key or None).

    pre, post: engine.Info before and after the move, as far as known. side: the learner, for the plan."""
    after = board.copy()
    after.push(move)
    bad = kind in BAD
    if after.is_checkmate():
        return [('', 'Checkmate. Well played!', None)]
    out = [('', PRAISE.get(kind, ''), None)] if kind else []
    out.append(('Idea', explain(board, move), None))
    if bad:
        mated = False
        if post and post.pv and not after.is_game_over():
            t = punish(board, move, post.pv)
            mated = t.startswith('It runs into mate')
            if t:
                out.append(('What goes wrong', t, None))
        p = principle(board, move, False)
        if p and not mated:
            out.append(('Principle', p[1], p[0]))
        if pre and pre.best and pre.best != move:
            t = f'{names.san(board.san(pre.best))}. {explain(board, pre.best)}'
            good = principle(board, pre.best)
            out.append(('Better', t + (f' {good[1]}' if good and detail == 'full' else ''), good[0] if good else None))
    else:
        p = principle(board, move)
        if p:
            out.append(('Principle', p[1], p[0]))
        if kind == 'good' and pre and pre.best and pre.best != move:
            out.append(('Even better', f'{names.san(board.san(pre.best))}. {explain(board, pre.best)}', None))
    if detail != 'full':
        keep = ('', 'What goes wrong', 'Better') if bad else ('', 'Idea')
        return [x for x in out if x[0] in keep][:3]
    if not after.is_game_over():
        me = board.turn if side is None else side
        c = course_for(after, 'w' if me else 'b') if after.ply() <= 16 else None
        n = (after.ply() - len(c['line'].split())) // 2 if c else 9
        plans = [p for p in c['plans'] if not p.startswith('Against')] if c else []
        if n < min(2, len(plans)):
            out.append(('Plan', names.moves_in(plans[n]) + '.', None))
        elif not bad:
            pl = plan(after, me)
            if pl:
                out.append(('Plan', ' '.join(t for _, t in pl), pl[0][0]))
    return out


# ---------------------------------------------------------------- the horse speaks

VERBS = ('tucks brings recaptures takes promotes forks gives puts develops controls claims attacks hits opens advances reaches uses threatens pins protects steps gains '
         'activates moves repositions gets grabs plants stakes fights lets clears makes finds sends points wakes').split()
SORRY, THANKS = 'Sorry!', 'Thanks, coach!'
RULES = ('fork', 'pin', 'center', 'passed', 'king_active', 'open_file', 'ahead', 'break', 'weak_pawn', 'rook_behind')      # their sentences are rules, the others describe the move
GRUMBLE = ((), ('Hmm.', 'Wait a moment.', 'Not so fast.'), ('Hey, careful!', 'Slow down a little.', 'That was too quick.'), ('Oh, come on!', 'Not again!', 'You are testing my patience.'),
           ('My nostrils are steaming!', 'Look at the whole board, please!', 'I am this close to kicking something!'), ('NEIGH! My mane is on fire!', 'I need a bucket of water. Now!', 'Whoa! Hands off the pieces for a second!'))
CALM = ('All right. Before the next move, look at every check and every capture. For both sides.', 'Apology accepted. Take your time, the pieces are not running away.',
        'Fine. I was a foal once too. Ask yourself first what your opponent wants.', 'Good. Breathe in, breathe out, and then find the piece that has no protection.')
MODEST = ('You did the work. I only stand on my pedestal.', 'Keep going like that and I will have nothing left to say.', 'My pleasure. An apple would be fine.')


# The dry words of explain() and how a horse would put it.
SAY = (
    (r'\bdevelops the (\w+) and controls ', (r'brings the \1 out, keeping an eye on ', r'brings the \1 into the game, aiming at ', r'gets the \1 going, with an eye on ')),
    (r'\bdevelops the (\w+)', (r'brings the \1 into the game', r'gets the \1 off the back rank', r'brings the \1 out')),
    (r'\bclaims the center', ('grabs a share of the center', 'plants a pawn right in the center', 'stakes a claim in the center')),
    (r'\btakes control of ', ('gets a grip on ', 'fights for ', 'takes aim at ')),
    (r'\bopens a diagonal for the bishop', ('lets the bishop breathe', 'clears the way for the bishop')),
    (r'\bgains space', ('grabs some space', 'makes a little more room')),
    (r'\brepositions the (\w+)', (r'finds a better spot for the \1', r'sends the \1 somewhere more useful')),
    (r'\bsteps out of the attack', ('gets out of danger', 'steps out of the line of fire')),
    (r'\btucks the king away and brings a rook into play', ('tucks the king into safety and wakes up a rook', 'gets the king out of trouble and a rook into play')),
    (r'\bputs the bishop on the long diagonal', ('points the bishop down the long diagonal', 'puts the bishop on the long diagonal')),
    (r'\bactivates the king', ('gets the king into the fight', 'lets the king join in')),
)
SHORT = {'That is': 'That’s', 'It is': 'It’s', 'it is': 'it’s', 'There is': 'There’s', 'What is': 'What’s', 'I will': 'I’ll', 'you will': 'you’ll', 'You will': 'You’ll', 'I would have': 'I’d have', 'I would': 'I’d', 'I have': 'I’ve', 'You have': 'You’ve', 'I am': 'I’m', 'You are': 'You’re', 'you are': 'you’re', 'They are': 'They’re', 'do not': 'don’t', 'Do not': 'Don’t', 'does not': 'doesn’t', 'did not': 'didn’t', 'cannot': 'can’t', 'is not': 'isn’t', 'are not': 'aren’t', 'has not': 'hasn’t', 'will not': 'won’t', 'let us': 'let’s'}


def loosen(text):
    """The way people talk: do not becomes don't."""
    return re.sub(r'\b(' + '|'.join(sorted(SHORT, key=len, reverse=True)) + r')(?= \w)', lambda m: SHORT[m[0]], text)


def chat(board, move):
    """explain() in livelier words. The same position always gets the same ones."""
    t = lower(explain(board, move))
    for i, (dry, words) in enumerate(SAY):
        t = re.sub(dry, words[(board.ply() * 7 + move.from_square + 3 * move.to_square + i) % len(words)], t)
    return t


def does(board, move):
    """What the learner's move does, said to them."""
    return you(chat(board, move))


def own(text):
    """The learner's pieces are theirs: the knight becomes your knight."""
    text = re.sub(r'\b(tuck|develop|put|move|activate|reposition|advance|bring|get|let|point|send)(s?) the\b', r'\1\2 your', text)
    return re.sub(r'\bfor the (?=bishop|knight|rook|queen|king)', 'for your ', text)


def you(text):
    """'Develops the knight.' becomes 'develop your knight.'"""
    return own(re.sub(r'\b(' + '|'.join(VERBS) + r')\b', lambda m: 'reach' if m[0] == 'reaches' else m[0][:-1], lower(text)))


def that(board, move):
    """What somebody's move does, as a sentence of its own."""
    t = chat(board, move)
    return 'That is checkmate.' if t == 'checkmate.' else 'That ' + t


def pick(words, board, move):
    """The same position always gets the same words, the next one others."""
    return words[(board.ply() * 7 + move.from_square + 3 * move.to_square) % len(words)]


def rule(p, board, move):
    if p[0] not in RULES:
        return p[1]
    return pick(('{}', 'You know what they say: {}', 'My old trainer always said: {}', 'Remember: {}'), board, move).format(lower(p[1])) if (board.ply() * 7 + move.from_square + 3 * move.to_square) % 4 else p[1]


def lines(*texts):
    """Spoken sentences as sections for the speech bubble."""
    return [('', t, None) for t in texts if t]


def comment(board, move, kind=None, pre=None, post=None, detail='full', side=None, level=0, reply=None, others=(), mine=True):
    """What the horse says about the learner's move and what can be asked back: (sections, [(question, answer, principle key)]).

    kind None: the move is shown for the first time. level: how angry the horse is. reply: the usual answer. others: what else is played here. mine: the learner played it."""
    after = board.copy()
    after.push(move)
    if after.is_checkmate():
        return lines('Checkmate! The king has nowhere left to go. Well played!'), [(THANKS, pick(MODEST, board, move), None)]
    found = {h: (t, k) for h, t, k in lesson(board, move, kind, pre, post, 'full', side)}
    what, p = does(board, move), found.get('Principle')
    p = p and (p[1], p[0])
    full, asks, say = detail == 'full', [], []
    if not mine:
        wrong = found.get('What goes wrong', ('', None))[0]
        say.append(' '.join(x for x in (PRAISE.get(kind, ''), that(board, move), 'But ' + lower(wrong) if wrong else '') if x))
    elif kind is None:
        say.append(pick(('Here you {}', 'I like this one. You {}', 'See what happens? You {}', 'This is a good one: you {}'), board, move).format(what))
    elif kind in BAD:
        wrong = found.get('What goes wrong', ('', None))[0]
        first = pick(GRUMBLE[max(1, min(5, level))], board, move)
        say.append(f'{first} I get the idea, you {what}' + (f' But {lower(wrong)}' if wrong else ' ' + PRAISE[kind]))
    else:
        say.append(f'{PRAISE.get(kind, "")} You {what}'.strip())
    if say[0][-1] not in '.!?':
        say[0] += '.'
    if p and full:
        say.append(rule(p, board, move))
    if pre and pre.best and pre.best != move and kind in BAD + ('good',):
        good = principle(board, pre.best) if kind in BAD and full else None
        say.append(f'{"I would have played" if kind in BAD else "Even stronger was"} {names.san(board.san(pre.best))}. {own(that(board, pre.best))}' + (f' {good[1]}' if good else ''))
    if detail != 'off':
        if p:
            asks.append(('Which rule is that?' if kind in BAD else 'Why is that good?', f'{BY_KEY[p[0]][3]}. {names.moves_in(BY_KEY[p[0]][4])}', p[0]))
        if 'Plan' in found:
            asks.append(('What do I do next?', found['Plan'][0] if found['Plan'][1] else 'In this opening, this is what we go for: ' + found['Plan'][0], found['Plan'][1]))
        elif kind in BAD and not after.is_game_over():
            pl = plan(after, board.turn)
            if pl:
                asks.append(('How do I repair this?', 'Do not panic. ' + ' '.join(t for _, t in pl), pl[0][0]))
        reply = reply or post and post.best
        if reply and reply in after.legal_moves:
            asks.append((f'What will {SIDE[after.turn]} do?', f'Probably {names.san(after.san(reply))}. {that(after, reply)}', None))
        if others:
            asks.append(('What else can I play?', f'{join([names.san(board.san(m)) for m in others])} {"is" if len(others) == 1 else "are"} played here too. {names.san(board.san(others[0]))}, for example: you {does(board, others[0])} '
                         'But let us get one move right first.', None))
        if kind in BAD and level >= 2 and mine:
            asks.insert(0, (SORRY, pick(CALM, board, move), None))
        elif kind in ('brilliant', 'great'):
            asks.append((THANKS, pick(MODEST, board, move), None))
    return lines(*say), asks


def yours(board, move, kind, post):
    """A word on the learner's own move after another one was wanted."""
    after = board.copy()
    after.push(move)
    t = f'And your {names.san(board.san(move))}? {PRAISE[kind]}'
    if kind in BAD and post.pv and not after.is_game_over():
        t += ' ' + punish(board, move, post.pv)
    return lines(t if t[-1] in '.!?' else t + '.')


def answered(board, move, who):
    """The opponent's move, told to the learner. board: before the move"""
    after = board.copy()
    after.push(move)
    return f'{who} {pick(("answers", "replies", "goes"), board, move)} {names.san(board.san(move))}. {that(board, move)} {threats(after)}'.strip()


def chapter(c, side):
    """What a chapter of a course is about, told on its first position: sentences for the speech bubble."""
    who, b = 'Black' if side == 'w' else 'White', chess.Board()
    for u in c.uci[:len(c.uci) - (not c.rest)]:
        b.push_uci(u)
    if c.rest:
        first = list(dict.fromkeys(names.san_line(l.san[len(c.uci):len(c.uci) + 1], len(c.uci)) for l in c.lines if len(l.san) > len(c.uci)))
        return lines(f'{who} has rarer moves here too: {join(first[:6])}{" and more" if len(first) > 6 else ""}.', 'They come up now and then, so let us be ready for them.')
    m = chess.Move.from_uci(c.uci[-1])
    out = [f'{who} goes {names.san_line(c.san[-1:], len(c.san) - 1)} here. {that(b, m)}']
    b.push(m)
    if len(c.lines[0].uci) > len(c.uci):
        a = chess.Move.from_uci(c.lines[0].uci[len(c.uci)])
        out.append(f'You answer {names.san_line([b.san(a)], len(c.uci))}. You {does(b, a)}')
    return lines(*out)


def next_step(board, me):
    """A question about the plan for the position on the board, as a list for the speech bubble."""
    pl = [] if board.is_game_over() else plan(board, me)
    return [('What do I do next?', ' '.join(t for _, t in pl), pl[0][0])] if pl else []


def hint(board, best):
    """A nudge in words, without giving the move away."""
    me, pt = board.turn, board.piece_type_at(best.from_square)
    a = board.copy(stack=False)
    a.push(best)
    if a.is_checkmate():
        return 'There is a mate on the board.'
    if board.is_castling(best):
        return 'Think about your king.'
    p = principle(board, best)
    if p and p[0] in ('fork', 'pin'):
        return f'Look for a {p[0]} with your {N[pt]}.'
    if board.is_capture(best):
        return f'A capture with the {N[pt]} is worth a look.'
    if a.is_check():
        return 'Look at the checks first.'
    t = threats(board)
    if t:
        return t + ' What can you do about it?'
    if p:
        return f'{BY_KEY[p[0]][3]}. Which move does that?'
    return f'Your {N[pt]} on {sq(best.from_square)} can do more.'


def summary(marks, losses, moves, me):
    """Closing words after a game. marks: {ply index: kind}"""
    n = {k: list(marks.values()).count(k) for k in set(marks.values())}
    if not marks:
        return ''
    out = []
    worst = max(losses, key=losses.get) if losses else None
    good = sum(n.get(k, 0) for k in ('best', 'great', 'brilliant', 'excellent', 'book'))
    out.append(f'{good} of your {len(marks)} moves were first-rate.')
    if n.get('blunder') or n.get('mistake'):
        out.append(f'The turning point was {names.san(moves[worst])}. Go through that position again.' if worst is not None and losses[worst] >= .1 else '')
    elif len(marks) > 8:
        out.append('No serious mistakes. That is how games are won.')
    return ' '.join(x for x in out if x)
