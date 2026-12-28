"""Worst-move bot vs random bot.

  match.py run DIR --depth 8 [--games 1000] [--workers 8]   play, resumes where it stopped
  match.py results DIR                                       build games.pgn and results.json

The first half of the games has the worst bot as White, the second half as Black. Each game is
seeded by its number alone, so worker count and order do not change any game.
"""
import argparse
import collections
import concurrent.futures as cf
import json
import os
import pathlib
import shutil
import statistics
import time

import chess
import chess.pgn

from players import RandomBot, WorstBot, open_engine

NAMES = {"worst": "Worst Bot", "random": "Random Bot"}


def ending(board):
    """Why the game is over, or None. Draw claims are made as soon as the position is on the board."""
    if board.is_checkmate():
        return "checkmate"
    if board.is_stalemate():
        return "stalemate"
    if board.is_insufficient_material():
        return "insufficient material"
    if board.is_repetition(3):
        return "threefold repetition"
    if board.halfmove_clock >= 100:
        return "50-move rule"
    return None


def note(info):
    def f(s):
        if abs(s) > 900_000:
            return f"#{'-' if s < 0 else ''}{1_000_000 - abs(s)}"
        return f"{s / 100:.2f}"
    return f"played {f(info['worst'])}, best {f(info['best'])}, ties {info['ties']} of {info['legal']}"


def play(number, cfg, folder):
    # One engine per game, always closed here: an open engine's thread would keep the worker alive
    with open_engine(cfg["engine_path"], cfg["hash_mb"]) as engine:
        return play_game(engine, number, cfg, folder)


def play_game(engine, number, cfg, folder):
    began = time.time()
    seeds = {side: f"{cfg['seed']}/{number}/{side}" for side in NAMES}
    worst_color = chess.WHITE if number <= cfg["games"] // 2 else chess.BLACK
    bots = {worst_color: WorstBot(engine, cfg["depth"], seeds["worst"]),
            not worst_color: RandomBot(seeds["random"])}
    board = chess.Board()
    game = chess.pgn.Game()
    white, black = ("worst", "random") if worst_color else ("random", "worst")
    game.headers.update({"Event": "Worst Bot vs Random Bot", "Site": "local", "Date": "????.??.??",
                         "Round": str(number), "White": NAMES[white], "Black": NAMES[black]})
    node = game
    while not (end := ending(board)):
        move, info = bots[board.turn].choose(board)
        board.push(move)
        node = node.add_variation(move)
        if info:
            node.comments = [note(info)]
    if end == "checkmate":
        result = "0-1" if board.turn else "1-0"
    else:
        result = "1/2-1/2"
    game.headers["Result"] = result
    game.headers["Termination"] = end
    game.headers["Depth"] = str(cfg["depth"])
    game.headers["WorstSeed"], game.headers["RandomSeed"] = seeds["worst"], seeds["random"]
    path = folder / "games" / f"{number:04d}.pgn"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(f"{game}\n\n")
    os.replace(tmp, path)  # a crash never leaves half a game behind
    return number, result, end, board.ply(), time.time() - began


def run(args):
    folder = pathlib.Path(args.dir)
    (folder / "games").mkdir(parents=True, exist_ok=True)
    path = shutil.which("stockfish")
    engine = open_engine(path, args.hash)
    cfg = {"games": args.games, "depth": args.depth, "seed": args.seed, "hash_mb": args.hash,
           "threads": 1, "engine": engine.id["name"], "engine_path": path,
           "python_chess": chess.__version__}
    engine.quit()
    lock = folder / "config.json"
    if lock.exists() and json.loads(lock.read_text()) != cfg:
        raise SystemExit(f"{lock} has other settings. Use a new folder.")
    lock.write_text(json.dumps(cfg, indent=1) + "\n")
    todo = [n for n in range(1, args.games + 1) if not (folder / "games" / f"{n:04d}.pgn").exists()]
    began = time.time()
    with cf.ProcessPoolExecutor(args.workers) as pool:
        jobs = [pool.submit(play, n, cfg, folder) for n in todo]
        for done, job in enumerate(cf.as_completed(jobs), 1):
            n, result, end, plies, secs = job.result()
            print(f"{done}/{len(todo)} game {n}: {result} {end}, {plies} plies, {secs:.1f} s", flush=True)
    print(f"played {len(todo)} games in {time.time() - began:.1f} s", flush=True)
    results(args)


def outcome(result, worst_white):
    if result == "1/2-1/2":
        return "draw"
    return "win" if (result == "1-0") == worst_white else "loss"


def results(args):
    folder = pathlib.Path(args.dir)
    cfg = json.loads((folder / "config.json").read_text())
    texts, rows = [], []
    for n in range(1, cfg["games"] + 1):
        text = (folder / "games" / f"{n:04d}.pgn").read_text()
        texts.append(text)
        with open(folder / "games" / f"{n:04d}.pgn") as f:
            game = chess.pgn.read_game(f)
        h = game.headers
        white = h["White"] == NAMES["worst"]
        plies = game.end().board().ply()
        rows.append({"game": n, "worst_bot_color": "white" if white else "black", "result": h["Result"],
                     "worst_bot": outcome(h["Result"], white), "ended_by": h["Termination"],
                     "plies": plies, "moves": (plies + 1) // 2,
                     "worst_seed": h["WorstSeed"], "random_seed": h["RandomSeed"]})

    def summary(part):
        plies = [r["plies"] for r in part]
        count = collections.Counter(r["worst_bot"] for r in part)
        return {"games": len(part), **{k: count[k] for k in ("win", "draw", "loss")},
                "ended_by": dict(collections.Counter(r["ended_by"] for r in part).most_common()),
                "plies": {"min": min(plies), "median": statistics.median(plies),
                          "mean": round(statistics.mean(plies), 2), "max": max(plies)}}

    data = {"config": cfg, "note": "win, draw and loss are from the worst bot's side",
            "total": summary(rows),
            "as_white": summary([r for r in rows if r["worst_bot_color"] == "white"]),
            "as_black": summary([r for r in rows if r["worst_bot_color"] == "black"]), "games": rows}
    (folder / "games.pgn").write_text("".join(texts))
    (folder / "results.json").write_text(json.dumps(data, indent=1) + "\n")
    print(json.dumps({k: data[k] for k in ("total", "as_white", "as_black")}, indent=1))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    r = sub.add_parser("run")
    r.add_argument("dir")
    r.add_argument("--depth", type=int, required=True)
    r.add_argument("--games", type=int, default=1000)
    r.add_argument("--workers", type=int, default=8)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--hash", type=int, default=16)
    r.set_defaults(do=run)
    s = sub.add_parser("results")
    s.add_argument("dir")
    s.set_defaults(do=results)
    a = p.parse_args()
    a.do(a)
