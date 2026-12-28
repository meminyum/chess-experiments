"""The two bots. Both take a board and return a legal move."""
import random

import chess
import chess.engine

MATE = 1_000_000  # mate in n scores as +-(MATE - n), so being mated soonest is lowest


class RandomBot:
    """Any legal move, uniformly, from its own seeded generator."""

    def __init__(self, seed):
        self.rng = random.Random(seed)

    def choose(self, board):
        # sorted: the pick depends only on the position and the seed, not on generator order
        return self.rng.choice(sorted(board.legal_moves, key=chess.Move.uci)), None


class WorstBot:
    """Stockfish scores every legal move in one MultiPV search at a fixed depth. Plays the lowest."""

    def __init__(self, engine, depth, seed):
        self.engine, self.depth, self.rng = engine, depth, random.Random(seed)

    def scores(self, board):
        n = board.legal_moves.count()
        self.engine.configure({"Clear Hash": None})
        lines = self.engine.analyse(board, chess.engine.Limit(depth=self.depth), multipv=n)
        out = {}
        for line in lines:
            if line["depth"] != self.depth or "lowerbound" in line or "upperbound" in line:
                raise RuntimeError(f"incomplete search: {board.fen()} {line}")
            out[line["pv"][0]] = line["score"].pov(board.turn).score(mate_score=MATE)
        if set(out) != set(board.legal_moves):
            raise RuntimeError(f"{len(out)} of {n} moves scored: {board.fen()}")
        return out

    def choose(self, board):
        scores = self.scores(board)
        low = min(scores.values())
        worst = sorted((m for m, s in scores.items() if s == low), key=chess.Move.uci)
        info = {"worst": low, "best": max(scores.values()), "ties": len(worst), "legal": len(scores)}
        return self.rng.choice(worst), info


def open_engine(path, hash_mb):
    engine = chess.engine.SimpleEngine.popen_uci(path)
    engine.configure({"Threads": 1, "Hash": hash_mb})
    return engine
