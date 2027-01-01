# 006: the small pawn that makes the trap work

**Can you really give away your queen and win by move 8? Yes, if he takes her, and only because of a quiet pawn move before it. After 5.h3 Bh5, White wins at least a pawn, and if Black takes the queen it is checkmate in two. Without 5.h3, the same idea loses a piece.**

The video shows Légal's Mate. You, the viewer, play White. This is an example line, not a report of one game.

## What is in this folder
| Path | What it is |
|---|---|
| [notable-games/](notable-games/) | The line as a PGN file, for any chess viewer |
| [data/engine.json](data/engine.json) | The three best moves before every half-move from 3...d6 on, and in six side lines, by Stockfish 19 |
| [code/](code/) | `verify.py`: replays the line and tests what the video says. `engine.py`: makes `engine.json` |

## The line
```
1.e4 e5 2.Nf3 Nc6 3.Bc4 d6 4.Nc3 Bg4 5.h3 Bh5 6.Nxe5 Bxd1 7.Bxf7+ Ke7 8.Nd5#
```

## If you want to play it: chase the bishop first
| | Black takes the queen | Black takes the knight |
|---|---|---|
| With 5.h3 Bh5, then 6.Nxe5 | Checkmate in two | 6...Nxe5 7.Qxh5. Nobody guards the bishop on h5, and you are a pawn up (+2.30) |
| Without it, 5.Nxe5 at once | Checkmate in two | **5...Nxe5. The knight now guards the bishop on g4, and you have lost a piece for a pawn (-4.86)** |

Without the pawn move, you need your opponent to make a mistake. With it, and the bishop on h5, you are better whatever he does.

If he answers 5.h3 with 5...Bxf3, there is no trap, and the game is about even.

## The lines of the video
| Line | On the board |
|---|---|
| He guards his pawn again | 3...d6. After 2...Nc6 it is the second guard of e5 |
| His bishop freezes one of your knights | 4...Bg4. The rules let the knight move, but then the queen on d1 can be taken |
| Your pawn chases the bishop away | 5.h3 |
| It steps back one square. Out there, nobody guards it | 5...Bh5 |
| Big mistake | 5...Bh5 again, see the next table |
| The frozen knight moves. It grabs his pawn, and leaves your queen wide open | 6.Nxe5 |
| If he takes the knight, your queen takes his bishop, and you're a pawn up | 6...Nxe5 or 6...dxe5, then 7.Qxh5 |
| He takes her | 6...Bxd1 |
| The frozen knight guards the bishop, so the king has one single move | After 7.Bxf7+, 7...Ke7 is the only legal move |
| Checkmate. Without a queen. | 8.Nd5#, with two knights and a bishop |

## What the engine says
Stockfish 19, depth 24. Scores in pawns, + is good for White. "Played" is the move of the video.

| Move | Played | Best other move |
|---|---|---|
| 4...Bg4, he freezes the knight | +0.56 | 4...Na5 +0.30 |
| 5.h3, the small pawn | +0.48 | 5.Bb5 +0.38 |
| 5...Bh5, he steps back | **+2.19** | **5...Bxf3 +0.39** |
| 6.Nxe5, you give up the queen | +2.28 | 6.a3 +1.07 |
| 6...Bxd1, he takes her | **mate in 2** | 6...Nxe5 +2.30 |

- **The mistake is the step back, not the pin.** Black could still take the knight, or go back with 5...Be6 (+0.43).
- **Giving up the queen is the best move on the board,** not a gamble.
- **"A pawn up" counts the pieces.** The engine gives White more than one pawn, because White's pieces are also out faster.

## Why the king can not escape
- The knight on d5 gives check and covers f6.
- The bishop on f7 covers e6 and e8.
- The knight on e5 covers d7 and guards the bishop.
- His own pawn, queen and bishop stand on d6, d8 and f8.

## What the video leaves out
- After 6...Nxe5 7.Qxh5, Black can take the bishop on c4. Then 8.Qb5+ and 9.Qxc4 win the piece back. You have to know this check, or you are a piece down.
- The knight on c3 is part of the trap too. It is the one that gives the mate on d5.
- This is a trap, not a whole opening plan. A careful opponent plays 5...Bxf3.

## Did Légal play it like this?
Probably not.
- The name comes from the French player Légal, also written Legall de Kermeur (1702-1792) [1][2].
- His game against Saint Brie in Paris is usually dated 1750. Wikipedia calls the year and the usual moves doubtful, and gives 1787 as more likely [1].
- In the order of moves that it gives as the original, Black's knight stood on c6 and White had not played h3. So his own trap had the hole from the first table: 5...Nxe5 would have won a piece [1].
- The same article gives exactly the moves of this video for a game that André Chéron won in a simultaneous exhibition in Paris. It cites a 1975 book by André Bjerke for the moves, but no source for the game itself.

## What is a symbol
- The town and the stone statues are the usual scenery of my videos.
- The voice is an AI clone of my own voice, and the music is AI-made too, both with ElevenLabs.

## Limitations
- This is one line of the opening, chosen because it ends in checkmate. It does not show how often the trap works in real games.
- The engine scores move by a few tenths with another depth, version or build. At depth 20 the engine gave about +2.5 for 5...Bh5 and +0.5 for 5...Bxf3.
- The history comes from Wikipedia only. I have not seen the books it cites.

## Repeat it yourself
Run these in this folder. You need Python 3, and Stockfish 19 for the last step only.

```sh
python3 -m venv .venv && .venv/bin/pip install -r code/requirements.txt

# replay the line and test the statements of the video, no Stockfish needed
.venv/bin/python code/verify.py

# ask the engine again, about 2 minutes
brew install stockfish            # macOS, or get it from stockfishchess.org
.venv/bin/python code/engine.py my-engine.json
```

## Sources
Read on 2027-01-01.
1. https://en.wikipedia.org/wiki/Legal_Trap
2. https://en.wikipedia.org/wiki/Legall_de_Kermeur
