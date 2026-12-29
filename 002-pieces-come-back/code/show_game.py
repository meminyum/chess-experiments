"""show_game.py NUMBER [FILE]: prints one game as text. Normal chess viewers can not play these games, because pieces reappear.

"back: Ra8" = after this move the piece returned to its first square. FEN lines hold the position after a return, copy one into any
chess viewer to see the board.
"""
import json
import sys

import chess

number, path = int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "data/undead/games.jsonl"
game = next(g for g in map(json.loads, open(path)) if g["game"] == number)
start, board, back = chess.Board(), chess.Board(), {}
for ply, square in game["returns"]:
    back.setdefault(ply, []).append(chess.parse_square(square))
won = f"{game['winner'].capitalize()} wins" if game["winner"] else "Draw"
print(f"Game {number}: {won}, {game['end']}. {game['plies']} half-moves, {game['captures']} captures, {len(game['returns'])} returns.")
print("Captured most often:", ", ".join(f"{start.piece_at(chess.parse_square(s)).symbol()} from {s} ({n}x)" for s, n in sorted(game["deaths"].items(), key=lambda x: -x[1])[:3]) or "nothing")
print("Capital letters are White's pieces.\n")
for i, uci in enumerate(game["moves"].split(), 1):
    move, white = chess.Move.from_uci(uci), board.turn
    san = f"{(i + 1) // 2}{'.' if white else '...'} {board.san(move)}"
    board.push(move)
    for s in back.get(i, []):
        board.set_piece_at(s, start.piece_at(s))
    if i in back:
        mate = "#" if board.is_checkmate() and not san.endswith("#") else ""
        san = f"{san.ljust(14)} back: {', '.join(start.piece_at(s).symbol() + chess.square_name(s) for s in back[i])}{mate}".ljust(40) + f" FEN {board.fen()}"
    print(san)
    board.clear_stack()
assert board.fen() == game["fen"]
print("\nFinal position:", game["fen"])
