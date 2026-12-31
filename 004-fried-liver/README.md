# 004: the king who was safer outside

**Does the Fried Liver Attack win by force? No. After you give away your knight, the black king has one good move: forward, into the open. Then you are only about 0.7 pawns better. If he runs back, it is checkmate in three moves, whatever he does.**

<p>
<img src="images/question.jpg" width="260" alt="The black king glows, and so does the empty square in front of him, with the text: who would do that?">
<img src="images/checkmate.jpg" width="260" alt="The black king falls over next to his own pieces, the white queen in front of him, with the text: checkmate.">
</p>

The video shows the Fried Liver Attack, a line of the Two Knights Defence. You, the viewer, play White. This is an example line, not a game between two known players.

## What is in this folder
| Path | What it is |
|---|---|
| [notable-games/](notable-games/) | The line as a PGN file, for any chess viewer |
| [data/engine.json](data/engine.json) | The three best moves before every half-move from 3...Nf6 on, by Stockfish 19 |
| [code/](code/) | `verify.py`: replays the line and tests what the video says. `engine.py`: makes `engine.json` |

## The line
```
1.e4 e5 2.Nf3 Nc6 3.Bc4 Nf6 4.Ng5 d5 5.exd5 Nxd5 6.Nxf7 Kxf7 7.Qf3+ Kg8
8.Bxd5+ Qxd5 9.Qxd5+ Be6 10.Qxe6#
```

## The lines of the video
| Line | On the board |
|---|---|
| Both aim at the same small pawn, only the king guards it | After 4.Ng5 the knight g5 and the bishop c4 attack f7. The king on e8 is its only defender |
| He throws a pawn in your bishop's way | 4...d5 |
| His knight takes back. Natural. And risky. | 5...Nxd5 |
| You feed him your knight. It hits his queen and his rook at once | 6.Nxf7 attacks d8 and h8 |
| The king eats it himself | 6...Kxf7 |
| Check. And she's after his knight, too | 7.Qf3+ also attacks d5 |
| One move still holds it all together | 7...Ke6. It is the only one of his 7 legal moves that gives the knight a second defender |
| He runs back. That's the mistake. | 7...Kg8 |
| His bishop jumps in the way | 9...Be6, his only legal move |
| Checkmate | 10.Qxe6# |

## What the engine says
Stockfish 19, depth 24. Scores in pawns, + is good for White. "Played" is the move of the video.

| Move | Played | Best other move |
|---|---|---|
| 5...Nxd5, he takes back | +0.97 | 5...Na5 0.00 |
| 6.Nxf7, you give the knight | +0.79 | 6.d4 +0.86 |
| 6...Kxf7, he takes it | +0.76 | 6...Qh4 +5.51 |
| 7...Kg8, he runs back | **mate in 3** | **7...Ke6 +0.67** |

- **Taking back on d5 is risky, not losing.**
- **Giving the knight is a good move, not a winning one.** The quiet 6.d4 is about as strong.
- **Taking the knight was right.** Every other move is much worse for Black.
- **The king really was safer outside.** The next best move after 7...Ke6 is 7...Ke7, and that is already +2.95.
- **The checkmate does not depend on the engine.** `verify.py` tries every defence after 7...Kg8, and White always mates in three moves or fewer.

## What the video leaves out
- 7...Ke6 does not end Black's problems. White is still a little better, and Black has to defend well.
- 8...Qxd5 was not forced. The only other legal move, 8...Be6, is checkmate at once (9.Bxe6#).
- "Out into the open" is e6, next to the middle of the board, not the middle itself.
- Black can avoid all of this with 5...Na5, or earlier with 3...Bc5.

## Why "fried liver"?
- The Italian name is Fegatello, after a dish: pork liver wrapped in fat and cooked over a fire. One explanation is that the king is wrapped in the same way [1]. I found no early source that proves it.
- The oldest known game is Polerio against Domenico, played in Rome. It is often dated about 1610, but it must be older than 1606 if the last trace of Polerio is from that year [1].
- "Now you know who the liver is" is my joke about the name.

## What is a symbol
- The town and the stone statues are the usual scenery of my videos.
- The voice is an AI clone of my own voice, and the music is AI-made too, both with ElevenLabs.

## Limitations
- This is one line of the opening, chosen because it ends in checkmate. It does not show how often the attack works in real games.
- The engine scores move by a few tenths with another depth, version or build. At depth 18 to 20 the engine gave 6.Nxf7 and 7...Ke6 between +0.8 and +1.3.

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
1. https://en.wikipedia.org/wiki/Fried_Liver_Attack (read on 2026-12-31. For the date it cites Peter Monté, The Classical Era of Modern Chess, 2014, p. 273. I have not seen the book.)
