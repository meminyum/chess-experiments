"""analyse.py [DIR]: totals of the three rules and the extreme games. Writes DIR/RULE/results.json."""
import json
import statistics as st
import sys
from collections import Counter

import chess

VALUE = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}
folder = sys.argv[1] if len(sys.argv) > 1 else "data"


def load(rule):
    return [json.loads(l) for l in open(f"{folder}/{rule}/games.jsonl")]


def material(board, color):
    return sum(VALUE[p.piece_type] for p in board.piece_map().values() if p.color == color)


def ending(g):
    """What the mate looks like: did a returning piece make it, and who blocks the king's own squares?"""
    b = chess.Board(g["fen"])
    loser = b.turn
    king = b.king(loser)
    last = [chess.parse_square(s) for p, s in g["returns"] if p == g["plies"]]
    by_return = False
    if last:
        before = b.copy()
        for s in last:
            before.remove_piece_at(s)
        by_return = not before.is_checkmate()
    back = {chess.parse_square(s) for _, s in g["returns"]}
    near = [s for s in chess.SquareSet(chess.BB_KING_ATTACKS[king]) if b.color_at(s) == loser]
    # still on its first square and has been dead before
    ghosts = [chess.square_name(s) for s in near if s in back and b.piece_at(s) == chess.Board().piece_at(s)]
    return dict(by_return=by_return, check_by_return=any(s in b.checkers() for s in last), ghosts=ghosts, near=len(near),
                king=chess.square_name(king), lead=material(b, loser) - material(b, not loser))


for rule in ("undead", "normal", "normal-history"):
    G = load(rule)
    ends = Counter(g["end"] for g in G)
    drawn = [g["left"] for g in G if g["end"] != "checkmate"]
    with open(f"{folder}/{rule}/results.json", "w") as f:
        json.dump(dict(rule=rule, games=len(G), checkmates=ends["checkmate"], draws=len(drawn), ended_by=dict(ends),
                       winner={c: sum(g["winner"] == c for g in G) for c in ("white", "black")},
                       plies=dict(shortest=min(g["plies"] for g in G), median=st.median(g["plies"] for g in G), longest=max(g["plies"] for g in G)),
                       pieces_left_median=dict(all=st.median(g["left"] for g in G), draws=st.median(drawn)),
                       captures=sum(g["captures"] for g in G), returns=sum(len(g["returns"]) for g in G)), f, indent=1)
    print(f"{rule}: {len(G)} games", dict(ends), "winner", dict(Counter(g["winner"] for g in G)),
          "| moves each: median", st.median(g["plies"] for g in G) / 2, "longest", max(g["plies"] for g in G) / 2,
          "| pieces left median", st.median(g["left"] for g in G))

G = load("undead")
print("\nlongest games:")
for g in sorted(G, key=lambda g: -g["plies"])[:4]:
    print(g["game"], g["end"], "plies", g["plies"], "captures", g["captures"], "returns", len(g["returns"]), "left", g["left"],
          "queens", g["deaths"].get("d1", 0), g["deaths"].get("d8", 0), "most", max(g["deaths"].items(), key=lambda x: x[1]))
print("most deaths of one piece:", max(((n, s, g["game"]) for g in G for s, n in g["deaths"].items())),
      "of one queen:", max((g["deaths"].get(s, 0), s, g["game"]) for g in G for s in ("d1", "d8")))
mates = [(g, ending(g)) for g in G if g["end"] == "checkmate"]
print("\nmates", len(mates), "| made by a returning piece", sum(e["by_return"] for _, e in mates),
      "| loser had more material", sum(e["lead"] > 0 for _, e in mates),
      "| king next to an own returned piece", sum(bool(e["ghosts"]) for _, e in mates),
      "| own returned pieces next to king, mean", round(st.mean(len(e["ghosts"]) for _, e in mates), 2))
print("\nmate by a returning piece:")
for g, e in sorted((x for x in mates if x[1]["by_return"]), key=lambda x: -x[0]["plies"])[:12]:
    print(g["game"], "moves", g["plies"] // 2, "returned", [s for p, s in g["returns"] if p == g["plies"]], e, g["fen"])
print("\nlong games, loser ahead, king blocked by own returned pieces:")
for g, e in sorted((x for x in mates if x[1]["lead"] >= 5 and len(x[1]["ghosts"]) >= 2), key=lambda x: -x[0]["plies"])[:8]:
    print(g["game"], "moves", g["plies"] // 2, "last", g["moves"].split()[-1], e, g["fen"])
