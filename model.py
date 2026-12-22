"""Portable JSON checkpoints. Only the table and learner settings are saved."""
import json
from pathlib import Path

from agents import QLearningAgent, SymmetricAgent


def save(agent, path):
    data = dict(symmetry=isinstance(agent, SymmetricAgent),
                alpha=agent.alpha, gamma=agent.gamma,
                entries=[[list(b), a, v] for (b, a), v in sorted(agent.q.items())])
    Path(path).write_text(json.dumps(data, separators=(",", ":")), encoding="utf8")


def load(path, seed=7):
    data = json.loads(Path(path).read_text(encoding="utf8"))
    cls = SymmetricAgent if data["symmetry"] else QLearningAgent
    agent = cls(seed, data["alpha"], data["gamma"])
    agent.q = {(tuple(b), a): v for b, a, v in data["entries"]}
    return agent
