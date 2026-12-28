"""verify.py DIR: replay every game in games.pgn and compare with results.json. Exits 1 on any mismatch.

Ends are recomputed here without match.py. The random bot's moves are also regenerated from its seed.
"""
import collections
import json
import pathlib
import random
import re
import statistics
import sys

import chess
import chess.pgn


def ending(board, seen):
    out = board.outcome(claim_draw=False)
    if out and out.termination in (chess.Termination.CHECKMATE, chess.Termination.STALEMATE,
                                   chess.Termination.INSUFFICIENT_MATERIAL):
        return out.termination.name.lower().replace("_", " "), out.result()
    if seen[board.epd()] >= 3:
        return "threefold repetition", "1/2-1/2"
    if board.halfmove_clock >= 100:
        return "50-move rule", "1/2-1/2"
    return None


folder = pathlib.Path(sys.argv[1])
data = json.loads((folder / "results.json").read_text())
cfg, rows, bad = data["config"], data["games"], []
tally = {k: collections.Counter() for k in ("total", "as_white", "as_black")}
plies = {k: [] for k in tally}
count = worst_moves = 0
with open(folder / "games.pgn") as f:
    while game := chess.pgn.read_game(f):
        row = rows[count]
        count += 1
        h, n = game.headers, int(game.headers["Round"])

        def check(ok, what):
            if not ok:
                bad.append(f"game {n}: {what}")

        check(n == count == row["game"], "number")
        check(not game.errors, f"illegal or unreadable: {game.errors}")
        white = h["White"] == "Worst Bot"
        check(white == (n <= cfg["games"] // 2) and row["worst_bot_color"] == ("white" if white else "black"), "color")
        rng, board, seen = random.Random(row["random_seed"]), game.board(), collections.Counter()
        seen[board.epd()] += 1
        for node in game.mainline():
            check(ending(board, seen) is None, f"went on after the end at ply {board.ply()}")
            check(node.move in board.legal_moves, f"illegal move at ply {board.ply()}")
            if board.turn != white:
                want = rng.choice(sorted(board.legal_moves, key=chess.Move.uci))
                check(node.move == want, f"random bot move at ply {board.ply()} does not match its seed")
            else:
                worst_moves += 1
                m = re.fullmatch(r"played (\S+), best (\S+), ties (\d+) of (\d+)", " ".join(node.comments))
                check(m and int(m[4]) == board.legal_moves.count(), f"note at ply {board.ply()}")
            board.push(node.move)
            seen[board.epd()] += 1
        end = ending(board, seen)
        check(end == (h["Termination"], h["Result"]) == (row["ended_by"], row["result"]), f"end {end}")
        side = "draw" if h["Result"] == "1/2-1/2" else "win" if (h["Result"] == "1-0") == white else "loss"
        check(side == row["worst_bot"], "winner")
        check(board.ply() == row["plies"] and (board.ply() + 1) // 2 == row["moves"], "length")
        for key in ("total", "as_white" if white else "as_black"):
            tally[key].update([side, h["Termination"]])
            plies[key].append(board.ply())

if count != cfg["games"] or len(rows) != count:
    bad.append(f"{count} games in PGN, {len(rows)} in results.json, expected {cfg['games']}")
for key, c in tally.items():
    s, p = data[key], plies[key]
    want = {"min": min(p), "median": statistics.median(p), "mean": round(statistics.mean(p), 2), "max": max(p)}
    if s["games"] != len(p) or s["plies"] != want or any(s[k] != c[k] for k in ("win", "draw", "loss")) \
            or any(c[k] != v for k, v in s["ended_by"].items()) or sum(s["ended_by"].values()) != len(p):
        bad.append(f"summary {key} does not match the games")
print("\n".join(bad[:20]))
print(f"{count} games, {sum(plies['total'])} plies, {worst_moves} worst-bot moves, {len(bad)} problems")
sys.exit(bool(bad))
