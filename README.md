# Chess experiments: findings

I make short videos about chess bots with weird rules, and about chess and math. A video has room for one story and a few numbers. This repository has the rest: the full results, the data, the code, and what the results do not prove.

| No. | Question | Short answer |
|---|---|---|
| [001](001-worst-move-bot/) | Can a bot that always plays the worst move lose every game? | No. Against a random bot it lost 822 of 1,000 games and drew 178. It never won. |
| [002](002-pieces-come-back/) | If captured pieces come back after ten moves, can anyone still win? | Yes. 996 of 1,000 games ended in checkmate. In normal chess, the same bots draw more than half. |
| [003](003-tals-queen/) | Did Mikhail Tal really give away his queen for free in 1958? | No. He got a knight and a bishop for her, and the engine says it was his best move. |
| [004](004-fried-liver/) | Does the Fried Liver Attack win by force? | No. If the black king steps forward, White is only about 0.7 pawns better. If he runs back, it is checkmate in three. |
| [005](005-shilling-gambit/) | Is the Blackburne Shilling Gambit a good opening? | No. It costs Black about one pawn if White stays calm. It only wins if White takes two baits in a row. |
| [006](006-legals-mate/) | Can you really give away your queen and win by move 8? | Yes, if he takes her. If he takes the knight, you are a pawn up. But chase the bishop with a small pawn first: without that move, the same idea loses a piece. |

More experiments are added when their videos are out.

## How to look around
- **Just curious?** Open the folder of an experiment. Its README starts with the answer and explains it.
- **Want to see the games?** They are in `notable-games/`, as PGN files for any chess viewer. If the rules are too strange for a viewer, they are text files.
- **Want to check me?** The raw data is in `data/`, the code is in `code/`, and each README ends with the commands to repeat the run.

Found a mistake? Please open an issue.
