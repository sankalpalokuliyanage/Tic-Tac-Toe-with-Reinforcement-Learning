import unittest
from evaluation import evaluate, MinimaxAgent, solve, RandomAgent


class EvaluationTests(unittest.TestCase):
    def test_perfect_play(self):
        self.assertEqual(solve((0,)*9, 1)[0], 0)
        self.assertEqual(evaluate(MinimaxAgent(), MinimaxAgent(), 100)["draws"], 100)
        self.assertEqual(evaluate(RandomAgent(), MinimaxAgent(), 500)["wins"], 0)

    def test_tactics(self):
        agent = MinimaxAgent()
        self.assertEqual(agent.choose_action(((1,1,0,-1,-1,0,0,0,0),1)), 2)
        self.assertEqual(agent.choose_action(((1,1,0,0,-1,0,0,0,0),-1)), 2)
