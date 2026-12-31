# 005: the terrible move that wins

**Is the Blackburne Shilling Gambit a good opening? No. The trap move costs Black about one pawn if White stays calm. It only wins if White takes two baits in a row, and it is the second one that loses the game.**

<p>
<img src="images/bait.jpg" width="260" alt="A black pawn glows in the middle of the board, a white knight looks at it, with the text: next to an unguarded pawn?">
<img src="images/checkmate.jpg" width="260" alt="The white king starts to fall between his own pieces, the black knight and the black queen in front of him, with the text: checkmate.">
</p>

The video shows the trap of the Blackburne Shilling Gambit. You, the viewer, play Black. This is an example line, not a game between two known players.

## What is in this folder
| Path | What it is |
|---|---|
| [notable-games/](notable-games/) | The line as a PGN file, for any chess viewer |
| [data/engine.json](data/engine.json) | The three best moves before every half-move from 3...Nd4 on, by Stockfish 19 |
| [code/](code/) | `verify.py`: replays the line and tests what the video says. `engine.py`: makes `engine.json` |

## The line
```
1.e4 e5 2.Nf3 Nc6 3.Bc4 Nd4 4.Nxe5 Qg5 5.Nxf7 Qxg2 6.Rf1 Qxe4+ 7.Be2 Nf3#
```

## The lines of the video
| Line | On the board |
|---|---|
| Your knight walks off, and your pawn has nobody | 3...Nd4 leaves e5 without a defender |
| He grabs it | 4.Nxe5 |
| She attacks his knight, and this small pawn | 4...Qg5 attacks e5 and g2 |
| He should hide his king | 5.O-O, castling, is the best move |
| His knight hits your queen and your rook at once | 5.Nxf7 attacks g5 and h8 |
| Your queen takes the small pawn. Now she wants his rook | 5...Qxg2 attacks h1 |
| It steps aside, right next to his king | 6.Rf1 |
| She takes another pawn. Check. | 6...Qxe4+ |
| His bishop is stuck, his king is stuck too | After 7.Be2 neither of them has a legal move |
| His own army has locked him in | All five squares around the king are taken by white pieces |
| Checkmate | 7...Nf3# |
| Only the small pawn could stop this now | The bishop on e2 is pinned. With the pawn still on g2, gxf3 would be legal, and it would not be mate |
| You took it two moves ago | The pawn fell on move 5, the mate is on move 7 |

## What the engine says
Stockfish 19, depth 24. Scores in pawns, + is good for White, - is good for Black. "Played" is the move of the video.

| Move | Played | Best other move |
|---|---|---|
| 3...Nd4, the terrible move | +1.26 | 3...Bc5 +0.22 |
| 4.Nxe5, he takes the pawn | -0.54 | 4.Nxd4 +1.20 |
| 5.Nxf7, he attacks queen and rook | **-8.26** | **5.O-O -0.56** |
| 6.Rf1, he saves the rook | -9.09 | 6.d3 -7.97 |
| 7.Be2, he blocks the check | **mate in 1** | 7.Qe2 -9.07 |

- **"If he stays calm, you're simply worse" is true.** After 4.Nxd4 or 4.O-O, White is about one pawn better.
- **Taking the pawn is a mistake, but not the end.** White is only a little worse after it.
- **The move that loses is 5.Nxf7**, the one that looks best.

## What the video leaves out
- **The mate is not forced.** 7.Qe2 stops it, but then you can take his queen. White is lost either way.
- 6.Rf1 is natural, not forced. The engine finds nothing that saves White there.
- This is a trap, not a good opening. Against someone who knows it, you start with a worse position.

## Did Blackburne really play it?
There is no proof: no game of his with it is known. That is why the video says "the story goes".
- The story: the English master Joseph Henry Blackburne used this trap to win a shilling a game from visitors of a café [1].
- Rick Kennedy wrote to the chess historian Edward Winter that he had not found a single game in which Blackburne played it [2]. Bill Wall also says that no such game is recorded [1].
- The first known mention of the move is by Wilhelm Steinitz in 1895 [1]. He does not name Blackburne [2].
- The earliest game found is Dunlop against Hicks, New Zealand Championship, 1911 [1].
- Kennedy also writes that the Oxford Companion to Chess has the name in its second edition (1992), but not in the first (1984) [2]. I have not seen the books.

## What is a symbol
- The town and the stone statues are the usual scenery of my videos.
- The voice is an AI clone of my own voice, and the music is AI-made too, both with ElevenLabs.

## Limitations
- This is one line of the opening, chosen because it ends in checkmate. It does not show how often the trap works in real games.
- The engine scores move with another depth, version or build. At depth 18 to 20 the engine still gave about +0.2 after 4.Nxe5, so "a little worse" is a close call. That 5.Nxf7 loses was clear at every depth I tried.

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
Read on 2026-12-31 and 2027-01-01.
1. https://en.wikipedia.org/wiki/Blackburne_Shilling_Gambit
2. https://www.chesshistory.com/winter/extra/blackburne.html (Edward Winter, Chess Notes 3786, a letter by Rick Kennedy)
