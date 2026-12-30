# 003: the queen Tal only lent

**Did Mikhail Tal give away his queen for free? No. In 1958 he let his opponent take her, and got a knight and a bishop. Stockfish says it was his best move. Eight moves later a single pawn started to run, and it finished the game.**

<p>
<img src="images/question.jpg" width="260" alt="The black queen stands alone at the edge of the board, Tal's pieces behind her, with the text: free queen, it's a free queen.">
<img src="images/checkmate.jpg" width="260" alt="The white king next to a new black queen and a black rook, with the text: checkmate. This position was never played.">
</p>

The video shows a real game: Milko Bobotsov against Mikhail Tal, 0-1. You, the viewer, are Bobotsov with the white pieces.

## What is in this folder
| Path | What it is |
|---|---|
| [notable-games/](notable-games/) | The game as a PGN file, for any chess viewer |
| [data/engine.json](data/engine.json) | The two best moves in nine key positions, by Stockfish 19 |
| [code/](code/) | `verify.py`: replays the game and tests what the video says. `engine.py`: makes `engine.json` |

## The game
- World Student Team Championship, Varna (Bulgaria), 5 to 20 July 1958 [1]. King's Indian Defence, 30 moves.
- Tal was born in Riga on 9 November 1936, so he was 21. He became world champion in 1960.
- The game was played in Varna, not in Riga. The town in the video is the usual scenery of my videos.

```
1.d4 Nf6 2.c4 g6 3.Nc3 Bg7 4.e4 d6 5.f3 O-O 6.Nge2 c5 7.Be3 Nbd7 8.Qd2 a6
9.O-O-O Qa5 10.Kb1 b5 11.Nd5 Nxd5 12.Qxa5 Nxe3 13.Rc1 Nxc4 14.Rxc4 bxc4
15.Nc1 Rb8 16.Bxc4 Nb6 17.Bb3 Bxd4 18.Qd2 Bg7 19.Ne2 c4 20.Bc2 c3 21.Qd3 cxb2
22.Nd4 Bd7 23.Rd1 Rfc8 24.Bb3 Na4 25.Bxa4 Bxa4 26.Nb3 Rc3 27.Qxa6 Bxb3
28.axb3 Rbc8 29.Qa3 Rc1+ 30.Rxc1 Rxc1+ 0-1
```

The moves come from pgnmentor.com. A second source has the same 60 half-moves [2].

## The lines of the video
| Line | In the game |
|---|---|
| You attacked his queen | 11.Nd5 opens the line from d2 to a5 |
| He could save her | 11...Qd8 and 11...Qxd2 were possible |
| He takes a knight instead | 11...Nxd5 |
| So you take the queen | 12.Qxa5 |
| He takes a bishop. You're still ahead. For now. | 12...Nxe3. White has 33 points, Black 30. This is the "+3" on screen |
| One step. Your bishop runs away. | 19...c4 20.Bc2 |
| Another step. Your queen runs away. | 20...c3 21.Qd3 |
| Right in front of you, and you can't take it | 21...cxb2. The bishop on g7 guards the pawn |
| Tal doesn't even move | His king stays on g8 from move 5 to the end |
| He sends his rooks. Check. | 26...Rc3 to 30...Rxc1+ |
| She could take that rook, but the pawn is in her way | Queen a3, pawn b2, rook c1. Without the pawn, Qxc1 would be legal |
| One legal move left | 31.Ka2. **Not played**, see below |
| The pawn becomes a queen. Checkmate. | 31...b1=Q#. **Not played**, see below |

Material: pawn 1, knight 3, bishop 3, rook 5, queen 9.

## The checkmate was never played
- The game stops after 30...Rxc1+. The only legal move was 31.Ka2, and then Black has three ways to give checkmate at once: b1=Q, b1=B and Ra1.
- The video shows 31.Ka2 b1=Q#, runs both moves backwards and says "This mate never happened".
- White probably resigned, but none of the sources I read says so. They only give the result, 0-1.

## What the engine says
Stockfish 19, depth 24. Scores in pawns, + is good for White. Moves in bold were played.

| Position | Best move | Second best |
|---|---|---|
| Before 11.Nd5 | h4 +0.60 | dxc5 +0.51 |
| Before 11...Nxd5 | **Nxd5 -0.36** | Qd8 +1.30 |
| Before 12.Qxa5 | **Qxa5 -0.63** | cxd5 -0.82 |
| Before 16.Bxc4 | **Bxc4 -2.32** | Kc2 -4.53 |
| Before 19...c4 | **c4 -6.32** | a5 -2.79 |

- **Giving up the queen was the best move.** Saving her with Qd8 would have left White better.
- **Taking her was not the mistake.** It was still White's best move. The mistake came one move earlier, with 11.Nd5.
- **The pawn did not turn the game around.** When it starts to run, Tal is already about six pawns better, although material is level. The pawn is how he won it.

## What the video leaves out
- **Between "for now" and the pawn there are 13 half-moves** (13.Rc1 to 19.Ne2). White gives back a rook for a knight there. When the pawn starts to run, material is level (26-26), so White is no longer ahead.
- **"You can't take it" is true at that moment.** One move later the bishop's line is blocked. At moves 23, 24, 27, 28 and 29 the king could legally have taken the pawn.
- Between the pawn and the rooks, 9 more half-moves are skipped (22.Nd4 to 26.Nb3).

## Was it Tal's own idea?
Not completely. Two blog posts say that Rashid Nezhmetdinov played almost the same sacrifice in 1956 and got a draw [3][4]. One of them quotes Tal himself, who names the game Zamikhovsky - Nezhmetdinov [4]. I have not checked the moves of that game.

## What is a symbol
- The black king has Tal's face. It follows photos of the older Tal, although he was 21 in this game.
- The town, the ashtray and the cigarette are scenery, not facts about this game.
- "He only lent her to you" is a picture. The queen on b1 would be a new one, made from the pawn.
- The voice is an AI clone of my own voice, and the music is AI-made too, both with ElevenLabs. The music is not a recording from 1958.

## Limitations
- This is one game, chosen because it is famous. It does not show how good queen sacrifices are in general.
- The engine scores move by a few tenths with another depth. Depth 20 gave the same best moves at 11...Nxd5 and 12.Qxa5.
- Other Stockfish versions or builds can give other scores.

## Repeat it yourself
Run these in this folder. You need Python 3, and Stockfish 19 for the last step only.

```sh
python3 -m venv .venv && .venv/bin/pip install -r code/requirements.txt

# replay the game and test the lines of the video, no Stockfish needed
.venv/bin/python code/verify.py

# ask the engine again
brew install stockfish            # macOS, or get it from stockfishchess.org
.venv/bin/python code/engine.py my-engine.json
```

## Sources
1. https://www.olimpbase.org/1958y/1958in.html (event, place, dates, result of the game)
2. https://tartajubow.blogspot.com/2022/07/bobotsov-gets-squashed-like-grape.html (all moves)
3. https://www.chess.com/blog/SamCopeland/tal-sacs-queen-in-the-kings-indian-bobotsov-vs-tal-1958
4. https://www.chess.com/blog/kamalakanta/unearthing-a-masterpiece-with-a-great-background-story-bobotsov-tal-1958
