# 002: chess where captured pieces come back

**If every captured piece returns after ten moves, can anyone still win? Yes, almost always. Two bots played 1,000 games: 996 checkmates, 4 draws. In normal chess, the same bots draw more than half of their games.**

<p>
<img src="images/question.jpg" width="260" alt="The black queen stands on her square again, with the text: nothing stays dead, the queen is back!?">
<img src="images/checkmate.jpg" width="260" alt="The black rook is back on a8 and covers the a-file, the white king has no square left">
</p>

## How do you win if nothing stays dead?
The king is the only piece that never comes back. Everything else returns, so the board never gets empty, and checkmate is still checkmate.

- With the rule, **996 of 1,000 games** ended in checkmate. In normal chess it was 443.
- In **24 checkmates**, a returning piece made the mate. That is what happens in the video (game 16): the rook comes back at the exact moment when its square decides the game.
- In the longest game, White's queen was captured **35 times**.

I did not test *why* the draws almost disappear, see [Limitations](#limitations).

## What is in this folder
| Path | What it is |
|---|---|
| [notable-games/](notable-games/) | Five games worth a look, one text file each |
| [data/undead/](data/undead/) | The main run, captured pieces come back. `games.jsonl`: one game per line. `results.json`: totals |
| [data/normal/](data/normal/) | 1,000 games of normal chess with the same code. The engine sees only the current position, as in the main run |
| [data/normal-history/](data/normal-history/) | Normal chess, but the engine also sees the earlier moves |
| [code/](code/) | `match.py`: plays the games. `run.sh`: starts all three runs. `verify.py`: checks them. `analyse.py`: collects the totals. `show_game.py`: prints one game as text |

**These games do not open in a normal chess viewer**, because pieces reappear on the board. So the games are text files. A line like `169... Qc3+    back: ra8#` means: after this move the black rook returns to a8, and that is checkmate. Capital letters are White's pieces. The FEN next to it is the position after the return, and any chess viewer can show it.

In `games.jsonl`, `returns` lists `[half-move, square]`, and `deaths` counts captures by the first square of the piece.

## Results
| Rule | Games | Checkmate | Draws |
|---|---|---|---|
| **Captured pieces come back** | 1,000 | 996 | 4 |
| Normal chess, the engine sees only the position | 1,000 | 443 | 557 |
| Normal chess, the engine also sees the earlier moves | 1,000 | 488 | 512 |

**The video shows 557**, because those bots play under the same conditions as in the main run. An engine that sees the earlier moves can avoid or look for a repetition, and then it is 512. "More than half" holds for both.

| Draws ended by | Pieces come back | Normal, position only | Normal, earlier moves |
|---|---|---|---|
| Threefold repetition | 4 | 466 | 389 |
| 50-move rule | 0 | 81 | 99 |
| Stalemate | 0 | 10 | 24 |

| | Pieces come back | Normal, position only | Normal, earlier moves |
|---|---|---|---|
| White wins | 505 | 279 | 306 |
| Black wins | 491 | 164 | 182 |
| Half-moves, median | 325 | 141 | 153 |
| Half-moves, longest | 2,126 | 410 | 489 |
| Pieces left at the end, median | 24 | 6 | 5 |

All 1,000 games with the rule together had 132,689 captures and 125,055 returns.

## Surprises in the data
1. **In 24 of the 996 checkmates, a returning piece makes the mate.** Neither bot can plan it, because they do not know the rule.
2. **In 182 of the 996 checkmates the loser had more material.**
3. **In 671 checkmates, a returned piece of his own stands next to the losing king.** It can take away his way out, but this count alone does not show how often it matters.
4. The most captured piece is not a queen. It is the knight from b1 in game 554, captured 39 times.

## Five games worth a look
Games are numbered from 0 to 999. The counter in the video runs from 1 to 1,000.

| Game | Result | Half-moves | Why |
|---|---|---|---|
| [16](notable-games/016-the-rook-returns.txt) | Black wins | 338 | The comeback in the video. White takes a rook with 160. bxa3. On move 169 Black gives check with Qc3+, and the white king could only go to a4. In the same moment the rook returns to a8 and covers a4: checkmate. Before the return White had 31 points of material and Black 18. |
| [148](notable-games/148-the-queen-in-the-opening.txt) | White wins | 1,021 | The queen in the first seconds of the video. She is taken with 3. Bxd8 and returns after 12...f6. |
| [947](notable-games/947-longest-game-35-dead-queens.txt) | Black wins | 2,126 | The longest game, 1,063 moves by each side. White's queen is captured 35 times, the bishop from c1 37 times. |
| [554](notable-games/554-a-knight-captured-39-times.txt) | Black wins | 2,062 | The record for one piece: the knight from b1 is captured 39 times. |
| [25](notable-games/025-one-of-four-draws.txt) | Draw | 44 | One of only four draws. The same position appears three times before a single piece has returned. |

The other draws are games 279, 592 and 999. The shortest game is 402 with 5 half-moves: the random first moves already allow a checkmate.

Material: pawn 1, knight 3, bishop 3, rook 5, queen 9.

## Exact rules
- A captured piece comes back on its first square after ten moves of its owner. If that square is taken, it waits until the square is free.
- A captured promoted pawn comes back as a pawn.
- A piece returns right after a move of its owner, so a return can give check or checkmate.
- A game ends by checkmate, stalemate, the third occurrence of a position (the waiting pieces count as part of it), or 100 half-moves without a capture or pawn move.
- No resignations. No game reached the limit of 20,000 half-moves.

## Method
- Date: 2026-12-29. Both sides: Stockfish 19 (Homebrew), depth 8, 1 thread. Rules: python-chess.
- **The bots do not know the rule.** Before every move the engine gets only the current position, so it never sees that a piece is about to return.
- The first 4 half-moves are random, with the seed `undead/<game>` for all three rules. So game n starts with the same moves everywhere.
- The engine's memory is cleared before every game. Each game depends only on its number.
- Depth = how many half-moves the engine looks ahead. A half-move (ply) is one move by one side.

## What is real in the video
- Real: all moves on the small board, the position of the checkmate, and the 20 final positions that flash by. Those are all checkmates, spread over the 1,000 games.
- Symbols: the 35 fallen queens lie on one board to show the count. The scene about draws leaves 7 pieces standing, the median of the 557 drawn games, but it is not a real position. The armies that rise again are not real positions either.
- Some moves between the captures of game 16 are left out or play faster.

## Limitations
- **I did not test why draws almost disappear.** The board stays full, which may be the reason, but nothing here proves it.
- Bots that know the rule would play differently, for example by giving up a piece on purpose. This test says nothing about them.
- Depth 8 is a shallow search. Another depth or engine can give other numbers.
- 999 of the 1,000 games are distinct in each run. Very short games can repeat.
- Other Stockfish versions or builds may play different games.

## Checks
- `code/verify.py` replayed all 3,000 games without the code of `match.py`. It recomputed every return, capture count and ending: 0 problems.
- Some games, including 16, 148 and 947, were played again. All of them came out identical.

## Repeat it yourself
Run these in this folder. You need Python 3 and Stockfish 19. Another Stockfish version can play different games.

```sh
brew install stockfish            # macOS, or get it from stockfishchess.org
python3 -m venv .venv && .venv/bin/pip install -r code/requirements.txt

# check the data in this folder, no Stockfish needed
.venv/bin/python code/verify.py data

# print a game
.venv/bin/python code/show_game.py 16

# play all 3,000 games again, 7 at a time
PYTHON=.venv/bin/python code/run.sh my-run
.venv/bin/python code/analyse.py my-run
```
