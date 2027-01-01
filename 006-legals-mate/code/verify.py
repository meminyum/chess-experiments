"""Replays the line and tests the statements of the video and the README about the position on the board. Stops at the first one that does not hold.
Needs no engine. Run from this experiment's folder: python code/verify.py"""
import pathlib
import sys

import chess
import chess.pgn

HERE = pathlib.Path(__file__).resolve().parent.parent
VALUE = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}


def main():
    with open(HERE / "notable-games/legals-mate-line.pgn", encoding="utf-8") as f:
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
    guards = lambda b, color, square: {chess.square_name(s) for s in b.attackers(color, square)}
    ahead = lambda b: sum(VALUE[p.piece_type] * (1 if p.color == W else -1) for p in b.piece_map().values())

    def after(b, moves):
        b = b.copy()
        for san in moves.split():
            b.push_san(san)
        return b

    pin, step, give, check = at["4...Bg4"], at["5...Bh5"], at["6.Nxe5"], at["7.Bxf7+"]
    early = after(pin, "Nxe5")  # the same idea without 5.h3
    king = board.king(B)

    claims = {
        "the line has 15 half-moves": len(line) == 15,
        "after 3...d6 his pawn has two guards": guards(at["3...d6"], B, chess.E5) == {"c6", "d6"},
        "the knight on f3 may move, but then the queen can be taken": "Nxe5" in legal(pin) and "Bxd1" in legal(early),
        "your pawn attacks the bishop": "h3" in guards(at["5.h3"], W, chess.G4),
        "he could have taken the knight": "Bxf3" in legal(at["5.h3"]),
        "on h5 the bishop still aims at the knight": chess.F3 in step.attacks(chess.H5),
        "nobody guards the bishop on h5": not guards(step, B, chess.H5),
        "6.Nxe5 takes a pawn and leaves the queen open": step.piece_at(chess.E5) == chess.Piece(chess.PAWN, B) and "h5" in guards(give, B, chess.D1),
        "after 6...Nxe5 7.Qxh5 you are a pawn up": ahead(after(give, "Nxe5 Qxh5")) == 1,
        "after 6...dxe5 7.Qxh5 you are a pawn up": ahead(after(give, "dxe5 Qxh5")) == 1,
        "after 7...Nxc4 8.Qb5+ c6 9.Qxc4 you are still a pawn up": ahead(after(give, "Nxe5 Qxh5 Nxc4 Qb5+ c6 Qxc4")) == 1,
        "7.Bxf7+ is check, and the knight guards the bishop": check.is_check() and guards(check, W, chess.F7) == {"e5"},
        "the king has one single move": legal(check) == {"Ke7"},
        "the end is checkmate": board.is_checkmate(),
        "you have no queen, he still has his": not board.pieces(chess.QUEEN, W) and len(board.pieces(chess.QUEEN, B)) == 1,
        "the mating knight is the one from 4.Nc3": line[-1].from_square == line[6].to_square == chess.C3,
        "the knight on d5 gives check and covers f6": [chess.square_name(s) for s in board.checkers()] == ["d5"] and guards(board, W, chess.F6) == {"d5"},
        "the bishop covers e6 and e8": all(guards(board, W, s) == {"f7"} for s in (chess.E6, chess.E8)),
        "the other knight covers d7 and guards the bishop": guards(board, W, chess.D7) == guards(board, W, chess.F7) == {"e5"},
        "d6, d8 and f8 are taken by his own pieces": {chess.square_name(s) for s in chess.SquareSet(chess.BB_KING_ATTACKS[king]) if board.color_at(s) == B} == {"d6", "d8", "f8"},
        "without 5.h3, his knight guards the bishop on g4 after 5...Nxe5": guards(after(early, "Nxe5"), B, chess.G4) == {"e5"},
        "there you have lost a piece for a pawn": ahead(after(early, "Nxe5")) == -2,
        "without 5.h3, taking the queen still ends in checkmate": after(early, "Bxd1 Bxf7+ Ke7 Nd5#").is_checkmate(),
    }
    for text, ok in claims.items():
        print("ok  " if ok else "FAIL", text)
        if not ok:
            sys.exit(1)
    print(f"PASS: {len(line)} half-moves, {len(claims)} statements")


if __name__ == "__main__":
    main()
