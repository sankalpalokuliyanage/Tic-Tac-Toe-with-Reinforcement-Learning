"""Reproduce the checked-in model and experiments with Python 3.11."""
import csv
from pathlib import Path
from time import perf_counter

from agents import QLearningAgent, RandomAgent, SymmetricAgent
from evaluation import evaluate, MinimaxAgent
from model import save
from training import train

OUT = Path(__file__).parent / "results"


def write(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    comparison, curve, sweep = [], [], []

    def checkpoint(game, agent):
        if game in (0, 100, 500, 1000, 2500, 5000, 10000, 15000, 20000):
            curve.append(dict(game=game, **evaluate(agent, MinimaxAgent())))

    for name, agent in [("Random", RandomAgent(7)), ("Q vs random", QLearningAgent(7)),
                        ("Self-play", QLearningAgent(7)), ("Symmetric", SymmetricAgent(7))]:
        if isinstance(agent, QLearningAgent):
            start = perf_counter()
            shared = isinstance(agent, SymmetricAgent)
            if shared:
                checkpoint(0, agent)
            history = train(agent, opponent=RandomAgent(8) if name == "Q vs random" else None,
                            watch=checkpoint if shared else None)
            print(name, round(perf_counter()-start, 2), "seconds including any checkpoints")
            if shared:
                save(agent, OUT / "policy.json")
                write("training.csv", history)
        for label, opponent in [("Random", RandomAgent()), ("Minimax", MinimaxAgent())]:
            comparison.append(dict(agent=name, opponent=label, **evaluate(agent, opponent)))
    write("comparison.csv", comparison)
    write("curve.csv", curve)
    for alpha in (0.1, 0.3, 0.7):
        for end in (0.05, 1.0):
            agent = SymmetricAgent(7, alpha=alpha)
            train(agent, games=5000, end=end)
            sweep.append(dict(alpha=alpha, epsilon_end=end, **evaluate(agent, MinimaxAgent())))
    write("sweep.csv", sweep)


if __name__ == "__main__":
    main()
