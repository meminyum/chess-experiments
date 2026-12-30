"""The two best moves in nine key positions, by Stockfish: depth 24, one thread, a fresh engine for every position.
Run from this experiment's folder: python code/engine.py OUT.json
Scores are pawns from White's side. "#-2" would mean: Black mates in 2."""
import json
import pathlib
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

import chess
import chess.engine
import chess.pgn

HERE = pathlib.Path(__file__).resolve().parent.parent
WANT = [20, 21, 22, 23, 24, 30, 37, 42, 58]  # half-moves played before the position
STOCKFISH = shutil.which("stockfish")


def look(moves, i):
    """Best two moves before half-move i."""
    board = chess.Board()
    for m in moves[:i]:
        board.push(m)
    with chess.engine.SimpleEngine.popen_uci(STOCKFISH) as engine:
        engine.configure({"Hash": 128, "Threads": 1})
        info = engine.analyse(board, chess.engine.Limit(depth=24), multipv=2)
        name = engine.id["name"]
    text = lambda s: str(s) if s.is_mate() else f"{s.score() / 100:+.2f}"
    return dict(before=f"{i // 2 + 1}{'.' if board.turn else '...'}{board.san(moves[i])}", fen=board.fen(), engine=name, depth=info[0]["depth"],
                best=[[board.san(x["pv"][0]), text(x["score"].white())] for x in info])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python code/engine.py OUT.json")
    if not STOCKFISH:
        sys.exit("stockfish not found, see the README")
    with open(HERE / "notable-games/bobotsov-tal-1958.pgn", encoding="utf-8") as f:
        moves = list(chess.pgn.read_game(f).mainline_moves())
    with ThreadPoolExecutor(5) as pool:
        rows = list(pool.map(lambda i: look(moves, i), WANT))
    pathlib.Path(sys.argv[1]).write_text(json.dumps(rows, indent=1) + "\n")
    for r in rows:
        print(r["before"], r["engine"], r["depth"], r["best"])
