# 001: a bot that always plays the worst move

**Can it lose every game? No. It played 1,000 games against a bot that moves at random: 0 wins, 178 draws, 822 losses.**

<p>
<img src="images/question.jpg" width="260" alt="The white king of the worst bot, with the text: 1,000 games, failed to lose: 178">
<img src="images/stalemate.jpg" width="260" alt="Stalemate: the white king has no square left to go to, but is not in check">
</p>

## Why does it fail to lose?
To lose at chess, someone has to checkmate you. The worst bot does its part: it gives its pieces away and walks its king into the open. But its opponent picks every move at random, so it does not know that it is winning.

- The random bot could have checkmated in one move **23,331 times**. It did it 822 times.
- In **all 178 draws** it had missed at least one checkmate in one.
- In the game of the video (number 28) it missed 77 of them. On move 419 it had a queen and a rook against a lonely king, and played a stalemate.

## What is in this folder
| Path | What it is |
|---|---|
| [notable-games/](notable-games/) | Five games worth a look, one file each |
| [data/depth-10/](data/depth-10/) | The main run. `results.json`: totals and one entry per game. `games.pgn`: all moves. `facts.json`: missed checkmates and more, per game. `depth-check.json`: comparison with depth 8 |
| [data/depth-8/](data/depth-8/) | The same 1,000 games with a shallower search, for comparison |
| [code/](code/) | `players.py`: the two bots. `match.py`: plays the games. `verify.py`: checks them. `analyse.py`: collects the facts. `depth_test.py`: compares two depths on 24 positions |

In the PGN files, a comment like `played -1.19, best 0.25, ties 1 of 20` means: the move played has a score of -1.19 pawns for the worst bot, the best move had 0.25, and 1 of 20 legal moves shared the lowest score. `#-1` means it can be checkmated in one move.

## Results
| Worst bot | Games | Wins | Draws | Losses |
|---|---|---|---|---|
| As White | 500 | 0 | 95 | 405 |
| As Black | 500 | 0 | 83 | 417 |
| Total | 1,000 | 0 | 178 | 822 |

| Ended by | Games |
|---|---|
| Checkmate | 822 |
| Stalemate | 88 |
| 50-move rule | 73 |
| Insufficient material | 14 |
| Threefold repetition | 3 |

Length in half-moves: shortest 4, median 99, mean 160.11, longest 838.

## Surprises in the data
1. **The random bot had mate in one 23,331 times and played it 822 times.** It missed it 22,509 times.
2. **In all 178 draws the random bot had missed at least one mate in one.** Every draw was a win it did not see.
3. **In 172 of the 822 losses the worst bot had more material when it was mated.** It loses by exposing its king, not only by giving pieces away.
4. The quickest loss takes 4 half-moves. It happened in games 345, 402 and 448.

## Five games worth a look
Material: pawn 1, knight 3, bishop 3, rook 5, queen 9. Chosen by hand from the extremes in `facts.json`. The worst bot is White in all five.

| Game | Result | Half-moves | Why |
|---|---|---|---|
| [345](notable-games/345-fastest-loss.pgn) | Loss | 4 | The fastest possible defeat: 1. g4 e5 2. f4 Qh4#. Pure luck for the random bot. |
| [458](notable-games/458-king-walk.pgn) | Loss | 42 | The king walks to e4 by move 6. The random bot misses 13 mates in one, then a pawn mates with 21...exf5#. The worst bot is ahead 38 to 21. On move 14 its only legal move is to take the queen. |
| [208](notable-games/208-stalemate-31-points-up.pgn) | Draw | 236 | The biggest wasted advantage in a stalemate: 31 points against a bare king, after 50 missed mates in one. 118...Nxd3 takes the last rook and leaves no legal move. |
| [119](notable-games/119-97-missed-mates.pgn) | Draw | 594 | The most missed mates in one of any game: 97. It ends by the 50-move rule with a queen and pawn against a bare king. |
| [28](notable-games/028-longest-game-in-the-video.pgn) | Draw | 838 | The longest game, 419 moves and 77 missed mates in one. On the last move the random bot has mate in one and plays 419...Re1, stalemate. |

Spare: game 646, where the worst bot is Black and is mated while ahead 32 to 13, the biggest lead in any loss.

## Exact rules
**"Worst move" means the legal move with the lowest Stockfish score at depth 10. It is not proven to be the worst move.**
- Worst bot: one MultiPV search scores all legal moves at depth 10. The hash is cleared before each move. The lowest score is played. Any "gets mated" score is below any normal score, and a sooner mate is lower. Ties are broken by the seeded generator.
- Random bot: every legal move is equally likely.
- A game ends by checkmate, stalemate, insufficient material, the third occurrence of a position, or 100 half-moves without a capture or pawn move. The last two are claimed as soon as the position is on the board.
- No resignations and no move cap.

## Method
- Date: 2026-12-27. Engine: Stockfish 19 (Homebrew), 1 thread, 16 MB hash, no tablebases. Rules: python-chess 2.1.0.
- 1,000 games, worst bot as White in games 1-500 and as Black in 501-1,000. Base seed 1.
- Each bot has its own generator per game, seeded `1/<game>/worst` and `1/<game>/random`.
- Depth = how many half-moves the engine looks ahead. A half-move (ply) is one move by one side.
- 8 games run in parallel, each with its own engine.

## Does the depth matter?
Percent of games, with 95% Wilson intervals:

| Worst bot | Depth 10 (main) | Depth 8 (comparison) | Difference, 10 minus 8 |
|---|---|---|---|
| Win | 0.00 (0.00 to 0.38) | 0.00 (0.00 to 0.38) | 0 |
| Draw | 17.80 (15.55 to 20.29) | 20.10 (17.73 to 22.70) | -2.30 points (-5.63 to 1.03) |
| Loss | 82.20 (79.71 to 84.45) | 79.90 (77.30 to 82.27) | +2.30 points (-1.03 to 5.63) |

**The depth does not change the result in any way this test can show.** There are no wins at either depth. The draw and loss differences are within chance. A real difference of up to about 5.6 points is not ruled out.

- The difference is paired by game number, because game n uses the same random-bot seed at both depths. 35 games have identical moves at both depths, and 711 have the same outcome.
- Single moves depend on depth more than results do: on 24 positions from random play, depths 8 and 10 agreed on a worst move in 17.

### When depth 10 became the main result
- Depth 8 ran first. A 20-game depth 8 pilot (17 losses, 3 draws) was seen before the decision.
- The switch was decided at about 14:54, with 299 of 1,000 depth 8 games finished and before the full depth 8 results were seen.
- Some depth 10 games already existed. A separate test of the script used the same seed and stopped at 14:51 after 48 games. 30 of them (games 1-30) are the same as in the main run.
- The rule was set in advance: depth 10 stays the main result whatever it shows.

## Limitations
- **Stockfish assumes a perfect opponent, but this one is random.** The lowest score is the worst move against best play, not the move most likely to lose to a random mover. A bot built to lose to random play might lose more often.
- "Worst" depends on Stockfish 19 at depth 10. A deeper search can choose another move.
- Ties are common: 32,409 of 79,828 worst-bot moves were picked among equal lowest scores. When many moves allow mate in one, the choice among them is random.
- No wins in 1,000 games does not prove that a win is impossible. The 95% upper limit is 0.38%.
- 999 of the 1,000 games are distinct. Very short games can repeat.
- Other Stockfish versions or builds may play different games.

## Checks
- `code/verify.py` replayed all games at both depths. It recomputed every ending, regenerated every random-bot move from its seed and compared the totals with `results.json`: 0 problems.
- 35 depth 10 games, including the five above, were played again with 6 workers. All 35 PGNs were byte-identical.

## Repeat it yourself
Run these in this folder. You need Python 3 and Stockfish 19. Another Stockfish version can play different games.

```sh
brew install stockfish            # macOS, or get it from stockfishchess.org
python3 -m venv .venv && .venv/bin/pip install -r code/requirements.txt

# check the data in this folder, no Stockfish needed
.venv/bin/python code/verify.py data/depth-10

# play all 1,000 games again (about 31 minutes on an M1 Pro)
.venv/bin/python code/match.py run my-run/depth-10 --depth 10 --games 1000 --workers 8 --seed 1
.venv/bin/python code/match.py run my-run/depth-8 --depth 8 --games 1000 --workers 8 --seed 1
.venv/bin/python code/analyse.py my-run/depth-10 my-run/depth-8
.venv/bin/python code/depth_test.py
```
