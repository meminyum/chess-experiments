"""Replays the line and tests every statement of the video and the README about the position on the board. Stops at the first one that does not hold.
Needs no engine. Run from this experiment's folder: python code/verify.py"""
import pathlib
import sys

import chess
import chess.pgn

HERE = pathlib.Path(__file__).resolve().parent.parent


def main():
    with open(HERE / "notable-games/shilling-gambit-line.pgn", encoding="utf-8") as f:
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
    legal = lambda b: {b.san(m) for m in b.legal_moves}
    bait, queen, fork, take, block = at["3...Nd4"], at["4...Qg5"], at["5.Nxf7"], at["5...Qxg2"], at["7.Be2"]

    # what White could move after 7.Be2 if it were his turn
    white_again = block.copy()
    white_again.turn = W
    can_move = {m.from_square for m in white_again.legal_moves}

    # the final position, with the white pawn back on g2
    with_pawn = board.copy()
    with_pawn.set_piece_at(chess.G2, chess.Piece(chess.PAWN, W))

    # after 7.Qe2 instead of 7.Be2
    other = at["6...Qxe4+"].copy()
    other.push_san("Qe2")

    claims = {
        "the line has 14 half-moves": len(line) == 14,
        "his knight attacks your pawn": chess.E5 in at["2.Nf3"].attacks(chess.F3),
        "only your knight guards it": set(at["2...Nc6"].attackers(B, chess.E5)) == {chess.C6},
        "after 3...Nd4 nobody guards it": not bait.attackers(B, chess.E5),
        "your queen attacks his knight and the small pawn": {chess.E5, chess.G2} <= set(queen.attacks(chess.G5)),
        "he could castle": "O-O" in legal(queen),
        "his knight hits your queen and your rook": {chess.G5, chess.H8} <= set(fork.attacks(chess.F7)),
        "your queen takes the pawn and attacks his rook": chess.H1 in take.attacks(chess.G2),
        "6...Qxe4+ takes a pawn and gives check": at["6...Qxe4+"].is_check() and at["6.Rf1"].piece_at(chess.E4) == chess.Piece(chess.PAWN, W),
        "he has two answers, Be2 and Qe2": legal(at["6...Qxe4+"]) == {"Be2", "Qe2"},
        "7.Qe2 is no mate, but you can take the queen": not any(m.endswith("#") for m in legal(other)) and "Nxe2" in legal(other),
        "after 7.Be2 his bishop can not move": chess.E2 not in can_move,
        "and his king can not move": chess.E1 not in can_move,
        "every square around the king is taken by his own pieces": all(block.color_at(s) == W for s in chess.SquareSet(chess.BB_KING_ATTACKS[chess.E1])),
        "the bishop on e2 is pinned": board.is_pinned(W, chess.E2),
        "the mating knight is the one from 3...Nd4": line[-1].from_square == chess.D4 and line[5].to_square == chess.D4,
        "the end is checkmate": board.is_checkmate(),
        "with the pawn on g2 it is no mate, only gxf3 stops it": legal(with_pawn) == {"gxf3"},
        "that pawn fell two moves before the mate": line[9].to_square == chess.G2 and board.fullmove_number - 1 - 5 == 2,
    }
    for text, ok in claims.items():
        print("ok  " if ok else "FAIL", text)
        if not ok:
            sys.exit(1)
    print(f"PASS: {len(line)} half-moves, {len(claims)} statements")


if __name__ == "__main__":
    main()
