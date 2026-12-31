"""Replays the line and tests every statement of the video and the README about the position on the board. Stops at the first one that does not hold.
Needs no engine. Run from this experiment's folder: python code/verify.py"""
import pathlib
import sys

import chess
import chess.pgn

HERE = pathlib.Path(__file__).resolve().parent.parent


def mates_in(board, n):
    """True if the side to move gives checkmate in at most n moves against every defence. Tries all legal moves."""
    for move in list(board.legal_moves):
        board.push(move)
        won = board.is_checkmate() or (n > 1 and any(board.legal_moves) and all(answer(board, reply, n - 1) for reply in list(board.legal_moves)))
        board.pop()
        if won:
            return True
    return False


def answer(board, reply, n):
    """True if the attacker still mates in at most n moves after this reply."""
    board.push(reply)
    won = mates_in(board, n)
    board.pop()
    return won


def after(board, san):
    """Position after one more move."""
    b = board.copy()
    b.push_san(san)
    return b


def main():
    with open(HERE / "notable-games/fried-liver-line.pgn", encoding="utf-8") as f:
        game = chess.pgn.read_game(f)
    if game.errors:
        sys.exit(f"FAIL: the PGN has errors: {game.errors}")
    board, at = game.board(), {}
    line = list(game.mainline_moves())
    for move in line:
        name = f"{board.fullmove_number}{'.' if board.turn else '...'}{board.san(move)}"
        board.push(move)
        at[name] = board.copy()

    W, B = chess.WHITE, chess.BLACK
    aim, block, fork, check, back = at["4.Ng5"], at["4...d5"], at["6.Nxf7"], at["7.Qf3+"], at["7...Kg8"]
    legal = lambda b: {b.san(m) for m in b.legal_moves}
    # black answers to 7.Qf3+ after which the knight on d5 has two defenders against its two attackers
    holds = [s for s in legal(check) if len(after(check, s).attackers(B, chess.D5)) >= 2]

    claims = {
        "the line has 19 half-moves": len(line) == 19,
        "only your knight and your bishop aim at f7": set(aim.attackers(W, chess.F7)) == {chess.G5, chess.C4},
        "only the king guards it": set(aim.attackers(B, chess.F7)) == {chess.E8},
        "his pawn is in the bishop's way": set(block.attackers(W, chess.F7)) == {chess.G5},
        "the knight hits his queen and his rook": {chess.D8, chess.H8} <= set(fork.attacks(chess.F7)),
        "the king can take the knight": "Kxf7" in legal(fork),
        "your queen gives check": check.is_check(),
        "she is after his knight, and so is your bishop": set(check.attackers(W, chess.D5)) == {chess.F3, chess.C4},
        "he has 7 legal moves": check.legal_moves.count() == 7,
        "only Ke6 gives the knight a second defender": holds == ["Ke6"],
        "after Kg8 it is mate in 3 against every defence": mates_in(back.copy(), 3),
        "and not in 2": not mates_in(back.copy(), 2),
        "after 8.Bxd5+ he has two moves, Qxd5 and Be6": legal(at["8.Bxd5+"]) == {"Qxd5", "Be6"},
        "8...Be6 is mate at once": after(after(at["8.Bxd5+"], "Be6"), "Bxe6").is_checkmate(),
        "after 9.Qxd5+ only his bishop can jump in the way": legal(at["9.Qxd5+"]) == {"Be6"},
        "the end is checkmate": board.is_checkmate(),
    }
    for text, ok in claims.items():
        print("ok  " if ok else "FAIL", text)
        if not ok:
            sys.exit(1)
    print(f"PASS: {len(line)} half-moves, {len(claims)} statements")


if __name__ == "__main__":
    main()
