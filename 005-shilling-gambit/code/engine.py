"""The three best moves before every half-move from 3...Nd4 on, by Stockfish: depth 24, one thread, a fresh engine for every position.
Run from this experiment's folder: python code/engine.py OUT.json
Scores are pawns from White's side. "#-1" means: Black mates in 1. "played" is the score of the move in the video, searched on its own."""
import json
import pathlib
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

import chess
import chess.engine
import chess.pgn

HERE = pathlib.Path(__file__).resolve().parent.parent
START, DEPTH = 5, 24  # half-moves played before the first position, search depth
STOCKFISH = shutil.which("stockfish")


def look(moves, i):
    """Best three moves before half-move i, and the score of the move that was played."""
    board = chess.Board()
    for m in moves[:i]:
        board.push(m)
    limit = chess.engine.Limit(depth=DEPTH)
    with chess.engine.SimpleEngine.popen_uci(STOCKFISH) as engine:
        engine.configure({"Hash": 128, "Threads": 1})
        info = engine.analyse(board, limit, multipv=3)
        one = engine.analyse(board, limit, root_moves=[moves[i]])
        name = engine.id["name"]
    text = lambda s: str(s) if s.is_mate() else f"{s.score() / 100:+.2f}"
    return dict(before=f"{i // 2 + 1}{'.' if board.turn else '...'}{board.san(moves[i])}", fen=board.fen(), engine=name, depth=info[0]["depth"],
                legal=board.legal_moves.count(), played=text(one["score"].white()), best=[[board.san(x["pv"][0]), text(x["score"].white())] for x in info])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python code/engine.py OUT.json")
    if not STOCKFISH:
        sys.exit("stockfish not found, see the README")
    with open(HERE / "notable-games/shilling-gambit-line.pgn", encoding="utf-8") as f:
        moves = list(chess.pgn.read_game(f).mainline_moves())
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(lambda i: look(moves, i), range(START, len(moves))))
    pathlib.Path(sys.argv[1]).write_text(json.dumps(rows, indent=1) + "\n")
    for r in rows:
        print(r["before"], r["engine"], r["depth"], "played", r["played"], "best", r["best"])
