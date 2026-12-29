"""Replays every saved game without the code of match.py and checks moves, returns, deaths and the ending.
verify.py [DIR]   DIR holds undead/, normal/ and normal-history/. Pieces are tracked by name here, not by square, so both programs would need the same mistake."""
import json
import sys
from collections import Counter

import chess


def check(g, undead):
    board = chess.Board()
    at = {chess.square_name(s): chess.square_name(s) for s in board.piece_map()}  # square -> name (= first square)
    start = {chess.square_name(s): p for s, p in board.piece_map().items()}
    own = {True: 0, False: 0}
    dead_since, deaths, returns, seen = {}, Counter(), [], Counter()

    def state():
        ep = board.ep_square if board.has_legal_en_passant() else None
        wait = frozenset((n, max(0, 10 - (own[start[n].color] - t))) for n, t in dead_since.items())
        return board.board_fen(), board.turn, board.castling_rights, ep, wait

    moves = g["moves"].split()
    for i, u in enumerate(moves):
        seen[state()] += 1
        assert seen[state()] < 3 and board.halfmove_clock < 100, "should have ended earlier"
        m = chess.Move.from_uci(u)
        assert m in board.legal_moves, f"illegal {u}"
        us, a, z = board.turn, u[:2], u[2:4]
        victim = z if z in at else (z[0] + a[1] if board.is_en_passant(m) else None)
        castle = board.is_castling(m)
        if victim:
            name = at.pop(victim)
            assert start[name].color != us
            deaths[name] += 1
            if undead:
                dead_since[name] = own[not us]
        at[z] = at.pop(a)
        if castle:
            r = "1" if us else "8"
            old, new = (("h", "f") if z[0] == "g" else ("a", "d"))
            at[new + r] = at.pop(old + r)
        board.push(m)
        own[us] += 1
        for n in sorted(dead_since, key=chess.parse_square):
            if start[n].color == us and own[us] - dead_since[n] >= 10 and n not in at:
                board.set_piece_at(chess.parse_square(n), start[n])
                at[n] = n
                del dead_since[n]
                returns.append((i + 1, n))
        board.clear_stack()
        assert {chess.square_name(s) for s in board.piece_map()} == set(at)
    seen[state()] += 1
    end = ("checkmate" if board.is_checkmate() else "stalemate" if board.is_stalemate()
           else "repetition" if seen[state()] >= 3 else "50 moves" if board.halfmove_clock >= 100 else "cap")
    assert end == g["end"], (end, g["end"])
    assert board.fen() == g["fen"] and len(at) == g["left"] and dict(deaths) == g["deaths"]
    assert sum(deaths.values()) == g["captures"] and sorted(returns) == sorted(map(tuple, g["returns"]))


folder = sys.argv[1] if len(sys.argv) > 1 else "data"
for rule in ("undead", "normal", "normal-history"):
    games = [json.loads(l) for l in open(f"{folder}/{rule}/games.jsonl")]
    ids = sorted(g["game"] for g in games)
    assert ids == list(range(len(ids))), "missing or double games"
    for g in games:
        try:
            check(g, rule == "undead")
        except AssertionError as e:
            sys.exit(f"{rule} game {g['game']}: FAIL {e}")
    print(rule, len(games), "games: PASS")
