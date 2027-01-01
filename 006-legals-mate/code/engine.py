"""Stockfish on the line and its side lines: depth 24, one thread, a fresh engine for every position.
First the three best moves before every half-move from 3...d6 on, then the positions of SIDE (what happens without 5.h3, and when Black stays calm).
Run from this experiment's folder: python code/engine.py OUT.json
Scores are pawns from White's side. "#+2" means: White mates in 2. "played" is the score of the move in the video, searched on its own."""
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
PIN = "e4 e5 Nf3 Nc6 Bc4 d6 Nc3 Bg4 "
SIDE = {
    "without 5.h3: 5.Nxe5": PIN + "Nxe5",
    "without 5.h3: 5.Nxe5 Bxd1": PIN + "Nxe5 Bxd1",
    "5.h3 Bxf3": PIN + "h3 Bxf3",
    "6...Nxe5 7.Qxh5": PIN + "h3 Bh5 Nxe5 Nxe5 Qxh5",
    "6...Nxe5 7.Qxh5 Nxc4": PIN + "h3 Bh5 Nxe5 Nxe5 Qxh5 Nxc4",
    "6...dxe5 7.Qxh5": PIN + "h3 Bh5 Nxe5 dxe5 Qxh5",
}


def text(score):
    return str(score) if score.is_mate() else f"{score.score() / 100:+.2f}"


def look(name, sans, played=None):
    """Best three lines after the moves `sans`, and the score of the move `played`, if there is one."""
    board = chess.Board()
    for san in sans:
        board.push_san(san)
    limit = chess.engine.Limit(depth=DEPTH)
    with chess.engine.SimpleEngine.popen_uci(STOCKFISH) as engine:
        engine.configure({"Hash": 128, "Threads": 1})
        info = engine.analyse(board, limit, multipv=3)
        one = played and text(engine.analyse(board, limit, root_moves=[board.parse_san(played)])["score"].white())
        return dict(position=name, fen=board.fen(), engine=engine.id["name"], depth=info[0]["depth"], legal=board.legal_moves.count(),
                    played=one, best=[[board.variation_san(x["pv"][:6]), text(x["score"].white())] for x in info])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python code/engine.py OUT.json")
    if not STOCKFISH:
        sys.exit("stockfish not found, see the README")
    with open(HERE / "notable-games/legals-mate-line.pgn", encoding="utf-8") as f:
        sans = [node.san() for node in chess.pgn.read_game(f).mainline()]
    jobs = [(f"before {i // 2 + 1}{'...' if i % 2 else '.'}{sans[i]}", sans[:i], sans[i]) for i in range(START, len(sans))]
    jobs += [("after " + name, line.split()) for name, line in SIDE.items()]
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(lambda job: look(*job), jobs))
    pathlib.Path(sys.argv[1]).write_text(json.dumps(rows, indent=1) + "\n")
    for r in rows:
        print(r["position"], r["engine"], r["depth"], "played", r["played"], "best", r["best"])
