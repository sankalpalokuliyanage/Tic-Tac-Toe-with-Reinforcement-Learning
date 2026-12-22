# Tic-Tac-Toe with Reinforcement Learning

**Can a player learn to avoid defeat by playing against itself?** In this experiment, yes. After 20,000 games the saved self-play table can draw or win from either seat. An exhaustive test checks every legal opponent response and every tie between the learner's highest-valued moves.

![Draw rate across training checkpoints and Q-values for an immediate win](results/learning.svg)

[Play](#play) · [How it learns](#how-it-learns) · [Results](#results) · [Reproduce](#reproduce)

## Play

Use Python 3.11 with Tkinter. No pip packages or training required. Run from the repository directory.

```bash
python game.py
```

Choose **Human**, **Random**, **Self-play** or **Minimax** independently for X and O. X starts. Click an empty square to play, or choose two computer players to watch a game. New game keeps the score. Changing a seat resets the match.

Turn on **Show self-play Q-values** to see what the trained table thinks about each legal move, even during a human turn. Mint borders mark the highest estimates before rounding. These numbers estimate discounted rewards, not win probabilities. In the example above, X can win immediately in the top right.

For two players in a terminal, run `python environment.py`. Enter 0–8 as shown on the board, R to restart or Q to quit. For a seeded random game run `python agents.py`.

## How it learns

Each observation contains nine cells and the next player. X is +1, O is −1 and empty cells are 0. A next player of 0 signals game over. Only empty cells on an active board are legal.

Imagine X plays a corner. O can still win on the next move. Scoring X's corner before O responds would miss that loss. The trainer keeps one pending action per player until that player moves again or the game ends.

- During play the target is **0 + 0.95 × the best legal Q-value on the same player's next turn**.
- At the end, both pending actions receive their own terminal result. A win gives +1, a loss −1 and a draw 0.
- Each update moves the old estimate 30% of the way toward the target. Unseen moves start at zero.

Both players use the same table in self-play. Multiplying each cell by the current player's sign makes your own marks +1. The symmetric learner then transforms the board and proposed move together under four rotations and their reflections. On an empty board this leaves just three distinct choices — corner, edge and center.

Training starts with random play and reduces exploration linearly to 5%. Evaluation disables exploration and breaks ties randomly. Minimax searches the game tree separately and never supplies training moves.

## Results

Each row covers **500 games per opponent**, split evenly between X and O. Counts are wins / draws / losses from the row player's perspective. Each trained player used 20,000 games with seed 7.

| Player | vs Random | vs Minimax | Stored moves |
| --- | ---: | ---: | ---: |
| Random | 235 / 62 / 203 | 0 / 70 / 430 | 0 |
| Q-learning against random | 468 / 29 / 3 | 0 / 480 / 20 | 12,017 |
| Self-play | 471 / 29 / 0 | 0 / 499 / 1 | 14,358 |
| Self-play with symmetry | 441 / 59 / 0 | 0 / 500 / 0 | 2,096 |

The symmetric player used about 85% fewer entries than ordinary self-play. It also won fewer games against Random. A move that guarantees a draw against perfect defense can miss a chance to exploit a weaker opponent.

The stronger evidence comes from [the policy test](test_policy.py). Starting from the empty board, it branches over every opponent move and every greedy tie for both seats. The no-loss result applies to [this saved table](results/policy.json) with exploration off. Retraining with different settings can change it.

### Does exploration decay matter?

After 5,000 games of symmetric self-play, we tested each setting against Minimax. Each cell shows losses in 500 games. All remaining games were draws.

| Learning rate | Exploration 100% → 5% | Exploration fixed at 100% |
| --- | ---: | ---: |
| 0.1 | 0 | 118 |
| 0.3 | 0 | 192 |
| 0.7 | 0 | 352 |

This is a single-seed comparison. The 5,000-game sweep finishes decay at game 5,000. The chart's 5,000-game checkpoint is only a quarter of the way through a longer schedule, which explains why the two runs use different exploration rates.

## Reproduce

```bash
python -m unittest -v
python main.py
python visualize.py
python -m unittest -v
```

The first test run checks the published policy. The next two commands replace the saved model, CSV files and SVG. The final test checks the regenerated policy. Training times printed in the terminal depend on hardware and include checkpoint evaluation where enabled.

- [Training log](results/training.csv) records moves, exploration, X and O rewards and table size per game.
- [Comparison](results/comparison.csv) includes average reward, calculated as (wins − losses) / games.
- [Learning curve](results/curve.csv) and [parameter sweep](results/sweep.csv) contain the evaluation counts.

To explore the implementation, start with [the game rules](environment.py), then follow [one self-play episode](training.py), [the Q update](agents.py) and [the symmetry mapping](symmetry.py).
