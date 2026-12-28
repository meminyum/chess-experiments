"""analyse.py MAIN_DIR OTHER_DIR: compare two runs and collect facts about each main game from the PGNs.

Writes MAIN_DIR/depth-check.json and MAIN_DIR/facts.json. Both runs must use the same base seed.
"""
import collections
import json
import math
import pathlib
import re
import sys

import chess
import chess.pgn

Z = 1.959964
VALUE = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}
OUTCOMES = ("win", "draw", "loss")


def wilson(k, n):
    p, d = k / n, 1 + Z * Z / n
    mid, half = (p + Z * Z / (2 * n)) / d, Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return [round(100 * max(0, mid - half), 2), round(100 * min(1, mid + half), 2)]


def rates(rows):
    n = len(rows)
    count = collections.Counter(r["worst_bot"] for r in rows)
    return {"games": n, **{k: {"count": count[k], "percent": round(100 * count[k] / n, 2),
                               "ci95_percent": wilson(count[k], n)} for k in OUTCOMES}}


def difference(a, b, k):
    """Main minus other in points. Paired, because game n uses the same random-bot seed in both runs."""
    d = [(x["worst_bot"] == k) - (y["worst_bot"] == k) for x, y in zip(a, b)]
    n, mean = len(d), sum(d) / len(d)
    half = Z * math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1) / n)
    return {"points": round(100 * mean, 2), "ci95_points": [round(100 * (mean - half), 2), round(100 * (mean + half), 2)]}


def games(folder):
    with open(folder / "games.pgn") as f:
        while g := chess.pgn.read_game(f):
            yield g


def material(board, color):
    return sum(VALUE[p.piece_type] for p in board.piece_map().values() if p.color == color)


def mates_in_one(board):
    out = []
    for m in list(board.legal_moves):
        board.push(m)
        if board.is_checkmate():
            out.append(m)
        board.pop()
    return out


def facts(game):
    worst, board = game.headers["White"] == "Worst Bot", game.board()
    f = {"game": int(game.headers["Round"]), "random_missed_mate_in_1": 0, "random_played_mate_in_1": 0,
         "worst_only_move": 0, "worst_moves": 0, "worst_tied_moves": 0, "worst_promotions": 0, "random_promotions": 0,
         "worst_best_lead": 0, "worst_biggest_deficit": 0}
    for node in game.mainline():
        if board.turn == worst:
            f["worst_moves"] += 1
            f["worst_tied_moves"] += int(re.search(r"ties (\d+)", node.comments[0])[1]) > 1
            f["worst_only_move"] += board.legal_moves.count() == 1
            f["worst_promotions"] += bool(node.move.promotion)
        else:
            f["random_promotions"] += bool(node.move.promotion)
            if mates := mates_in_one(board):
                f["random_played_mate_in_1" if node.move in mates else "random_missed_mate_in_1"] += 1
        f["last_move"] = board.san(node.move)
        board.push(node.move)
        lead = material(board, worst) - material(board, not worst)
        f["worst_best_lead"] = max(f["worst_best_lead"], lead)
        f["worst_biggest_deficit"] = max(f["worst_biggest_deficit"], -lead)
    f.update(final_material_worst=material(board, worst), final_material_random=material(board, not worst),
             final_fen=board.fen())
    return f


if __name__ == "__main__":
    main, other = map(pathlib.Path, sys.argv[1:3])
    A, B = (json.loads((d / "results.json").read_text()) for d in (main, other))
    assert A["config"]["seed"] == B["config"]["seed"] and len(A["games"]) == len(B["games"])
    moves = [[" ".join(m.uci() for m in g.mainline_moves()) for g in games(d)] for d in (main, other)]
    split = {"total": None, "as_white": "white", "as_black": "black"}
    pick = lambda R, c: [r for r in R["games"] if c in (None, r["worst_bot_color"])]
    out = {"main_depth": A["config"]["depth"], "comparison_depth": B["config"]["depth"],
           "intervals": "rates: Wilson 95%. differences: paired by game number, normal approximation 95%",
           "main": {k: rates(pick(A, c)) for k, c in split.items()},
           "comparison": {k: rates(pick(B, c)) for k, c in split.items()},
           "main_minus_comparison": {s: {k: difference(pick(A, c), pick(B, c), k) for k in OUTCOMES}
                                     for s, c in split.items()},
           "games_with_identical_moves": sum(x == y for x, y in zip(*moves)),
           "games_with_same_outcome": sum(x["worst_bot"] == y["worst_bot"] for x, y in zip(A["games"], B["games"]))}
    (main / "depth-check.json").write_text(json.dumps(out, indent=1) + "\n")
    F = [facts(g) for g in games(main)]
    missed, played = (sum(f[k] for f in F) for k in ("random_missed_mate_in_1", "random_played_mate_in_1"))
    total = {"distinct_games": len(set(moves[0])), "random_had_mate_in_1": missed + played,
             "random_missed_mate_in_1": missed, "random_played_mate_in_1": played,
             **{k: sum(f[k] for f in F) for k in ("worst_moves", "worst_tied_moves", "worst_only_move")},
             "games_with_a_missed_mate_in_1": sum(f["random_missed_mate_in_1"] > 0 for f in F),
             "draws_with_a_missed_mate_in_1": sum(f["random_missed_mate_in_1"] > 0 and r["worst_bot"] == "draw"
                                                   for f, r in zip(F, A["games"])),
             "losses_with_more_material_at_the_end": sum(f["final_material_worst"] > f["final_material_random"]
                                                          and r["worst_bot"] == "loss" for f, r in zip(F, A["games"]))}
    (main / "facts.json").write_text(json.dumps({"total": total, "games": F}, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items()}, indent=None), json.dumps(total, indent=1), sep="\n")
