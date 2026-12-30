"""Replays the game and tests every statement of the video and the README about the position on the board. Stops at the first one that does not hold.
Needs no engine. Run from this experiment's folder: python code/verify.py"""
import pathlib
import sys

import chess
import chess.pgn

HERE = pathlib.Path(__file__).resolve().parent.parent
UNPLAYED = ["Ka2", "b1=Q#"]  # shown in the video, not part of the real game
VALUE = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 0}


def material(board):
    """[White, Black] in the usual points."""
    return [sum(VALUE[p.symbol().upper()] for p in board.piece_map().values() if p.color == c) for c in (chess.WHITE, chess.BLACK)]


def at(boards, name):
    """Position after a move, such as "11.Nd5" or "11...Nxd5"."""
    return boards[name].copy()


def main():
    with open(HERE / "notable-games/bobotsov-tal-1958.pgn", encoding="utf-8") as f:
        game = chess.pgn.read_game(f)
    if game.errors:
        sys.exit(f"FAIL: the PGN has errors: {game.errors}")
    board, boards, moves = game.board(), {}, {}
    sans = list(game.mainline_moves())
    played = len(sans)
    for move in sans:
        name = f"{board.fullmove_number}{'.' if board.turn else '...'}{board.san(move)}"
        moves[name] = (move, board.piece_at(move.from_square).symbol(), board.piece_at(move.to_square))
        board.push(move)
        boards[name] = board.copy()
    end = board.copy()
    for san in UNPLAYED:
        board.push_san(san)

    uci = chess.Move.from_uci
    knight, taken, bishop = at(boards, "11.Nd5"), at(boards, "11...Nxd5"), at(boards, "12...Nxe3")
    step1, step2, step3 = at(boards, "19...c4"), at(boards, "20...c3"), at(boards, "21...cxb2")
    no_pawn = end.copy()
    no_pawn.remove_piece_at(chess.B2)
    mates = set()
    after = end.copy()
    after.push_san("Ka2")
    for m in after.legal_moves:
        san = after.san(m)
        if san.endswith("#"):
            mates.add(san.rstrip("#"))
    # own moves at which the white king could have taken the pawn on b2
    free = [b.fullmove_number for b in boards.values() if b.turn == chess.WHITE and b.piece_at(chess.B2) == chess.Piece.from_symbol("p") and uci("b1b2") in b.legal_moves]

    claims = {
        "the game has 60 half-moves": played == 60,
        "11.Nd5 attacks the queen": knight.is_attacked_by(chess.WHITE, chess.A5),
        "she could be saved: Qd8 and Qxd2 are legal": all(uci(m) in knight.legal_moves for m in ("a5d8", "a5d2")),
        "he takes a knight instead": moves["11...Nxd5"][2].symbol() == "N" and taken.is_attacked_by(chess.WHITE, chess.A5),
        "you take the queen": moves["12.Qxa5"][2].symbol() == "q",
        "he takes a bishop, and White has 33 points, Black 30": moves["12...Nxe3"][2].symbol() == "B" and material(bishop) == [33, 30],
        "material is level (26-26) when the pawn starts": material(step1) == [26, 26],
        "first step attacks the bishop, and it leaves": chess.B3 in step1.attacks(chess.C4) and moves["20.Bc2"][1] == "B",
        "second step attacks the queen, and she leaves": chess.D2 in step2.attacks(chess.C3) and moves["21.Qd3"][1] == "Q",
        "third step: in front of the king on b1, who cannot take": step3.king(chess.WHITE) == chess.B1 and uci("b1b2") not in step3.legal_moves,
        "later the king could have taken, at moves 23, 24, 27, 28, 29": free == [23, 24, 27, 28, 29],
        "Tal's king stands on g8 from move 5 to the end": all(b.king(chess.BLACK) == chess.G8 for b in list(boards.values())[9:]),
        "the last move of the real game is check": end.is_check() and not end.is_checkmate(),
        "the queen could take the rook if the pawn were gone": uci("a3c1") not in end.legal_moves and uci("a3c1") in no_pawn.legal_moves,
        "only one legal move is left: Ka2": [end.san(m) for m in end.legal_moves] == ["Ka2"],
        "then three moves give checkmate: b1=Q, b1=B, Ra1": mates == {"b1=Q", "b1=B", "Ra1"},
        "the end of the video is checkmate": board.is_checkmate(),
    }
    for text, ok in claims.items():
        print("ok  " if ok else "FAIL", text)
        if not ok:
            sys.exit(1)
    print(f"PASS: {played} half-moves, {len(claims)} statements")


if __name__ == "__main__":
    main()
