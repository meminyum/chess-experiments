"""Chess where a captured piece comes back on its first square after ten moves of its owner.

match.py RULE SHARD SHARDS GAMES OUT   plays the games SHARD, SHARD + SHARDS, ... below GAMES. run.sh starts it
RULE   undead          captured pieces come back, the engine does not know it
       normal          normal chess, same code: the engine sees only the current position, as in undead
       normal-history  normal chess, the engine also sees the earlier moves, so it can avoid or seek repetition
Both sides: Stockfish, depth 8, one thread, memory cleared before every game. First 4 half-moves random, seeded per game.
So each game depends only on its number, not on the shard or the order.
"""
import json
import random
import shutil
import sys

import chess
import chess.engine

DEPTH, WAIT, RANDOM_PLIES, CAP = 8, 10, 4, 20000
ENGINE = shutil.which("stockfish")


def play(number, rule, engine):
    rng = random.Random(f"undead/{number}")
    board = chess.Board()
    home = {s: (s, p.piece_type) for s, p in board.piece_map().items()}  # square now -> (first square, first type)
    waiting = []  # [own move count when due, color, first square, type]
    moves_made = {True: 0, False: 0}
    deaths, seen, moves, returns = {}, {}, [], []
    captures = 0
    end = "cap"
    for ply in range(CAP + 1):
        due = tuple(sorted((max(0, w[0] - moves_made[w[1]]), w[1], w[2]) for w in waiting))
        ep = board.ep_square if board.has_legal_en_passant() else None
        key = (board.board_fen(), board.turn, board.castling_rights, ep, due)
        seen[key] = seen.get(key, 0) + 1
        if board.is_checkmate():
            end = "checkmate"
        elif board.is_stalemate():
            end = "stalemate"
        elif seen[key] >= 3:
            end = "repetition"
        elif board.halfmove_clock >= 100:
            end = "50 moves"
        if end != "cap" or ply == CAP:
            break
        if ply < RANDOM_PLIES:
            move = rng.choice(sorted(board.legal_moves, key=chess.Move.uci))
        else:
            move = engine.play(board, chess.engine.Limit(depth=DEPTH), game=number).move
        us = board.turn
        if board.is_capture(move):
            square = move.to_square + ((-8 if us else 8) if board.is_en_passant(move) else 0)
            first, kind = home.pop(square)
            deaths[chess.square_name(first)] = deaths.get(chess.square_name(first), 0) + 1
            captures += 1
            if rule == "undead":
                waiting.append([moves_made[not us] + WAIT, not us, first, kind])
        if board.is_castling(move):
            short = chess.square_file(move.to_square) == 6
            home[move.to_square + (-1 if short else 1)] = home.pop(move.to_square + (1 if short else -2))
        home[move.to_square] = home.pop(move.from_square)
        board.push(move)
        moves.append(move.uci())
        moves_made[us] += 1
        for w in sorted(waiting):
            if w[1] == us and w[0] <= moves_made[us] and board.piece_at(w[2]) is None:
                board.set_piece_at(w[2], chess.Piece(w[3], us))
                home[w[2]] = (w[2], w[3])
                waiting.remove(w)
                returns.append([ply + 1, chess.square_name(w[2])])
        if rule != "normal-history":
            board.clear_stack()
    winner = ("black" if board.turn else "white") if end == "checkmate" else None
    return dict(game=number, end=end, winner=winner, plies=len(moves), captures=captures, returns=returns,
                deaths=deaths, left=len(board.piece_map()), fen=board.fen(), moves=" ".join(moves))


def main():
    rule, shard, shards, games, out = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]
    with chess.engine.SimpleEngine.popen_uci(ENGINE) as engine, open(out, "w") as f:
        for number in range(shard, games, shards):
            f.write(json.dumps(play(number, rule, engine)) + "\n")
            f.flush()


main()
