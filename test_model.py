import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from model import save, load, SymmetricAgent, QLearningAgent
from symmetry import TRANSFORMS, canonical
from training import train


class ModelTests(unittest.TestCase):
    def test_symmetries(self):
        self.assertEqual(len(set(TRANSFORMS)), 8)
        b = (1, -1, 0, 0, 1, 0, -1, 0, 0)
        for order in TRANSFORMS:
            self.assertEqual(canonical(b, 2),
                             canonical(tuple(b[i] for i in order), order.index(2)))
        self.assertEqual(len({canonical((0,)*9, a) for a in range(9)}), 3)

    def test_round_trip(self):
        with TemporaryDirectory() as folder:
            for cls in (QLearningAgent, SymmetricAgent):
                agent = cls(7)
                train(agent, 30)
                path = Path(folder) / "model.json"
                save(agent, path)
                copy = load(path)
                self.assertIs(type(copy), cls)
                self.assertEqual(agent.q, copy.q)
