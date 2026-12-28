"""How often do two depths agree on a worst move? 24 positions from random play, fixed seed."""
import random

import chess

from match import ending
from players import WorstBot, open_engine

rng, positions = random.Random(5), []
while len(positions) < 24:
    board = chess.Board()
    for _ in range(rng.randrange(4, 120)):
        if ending(board):
            break
        board.push(rng.choice(list(board.legal_moves)))
    if not ending(board):
        positions.append(board)

lowest = {}
with open_engine("stockfish", 16) as engine:
    for depth in (8, 10):
        lowest[depth] = []
        for board in positions:
            scores = WorstBot(engine, depth, 0).scores(board)
            lowest[depth].append({m for m, s in scores.items() if s == min(scores.values())})
same = sum(bool(a & b) for a, b in zip(lowest[8], lowest[10]))
print(f"depths 8 and 10 share a lowest move in {same} of {len(positions)} positions")
