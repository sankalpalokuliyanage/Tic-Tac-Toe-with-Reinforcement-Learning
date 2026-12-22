import unittest
from training import train, episode, QLearningAgent, RandomAgent


class TrainingTests(unittest.TestCase):
    def test_both_terminal_rewards(self):
        class Scripted(QLearningAgent):
            moves = iter([0, 3, 1, 4, 2])

            def choose_action(self, state, epsilon=0):
                return next(self.moves)

        agent = Scripted(alpha=1)
        self.assertEqual(episode(agent, 0), (1, 5))
        self.assertEqual(sorted(agent.q.values()), [-1, 0, 0, 0, 1])

    def test_repeatable(self):
        for fixed in (False, True):
            def run():
                return train(QLearningAgent(7), 50, RandomAgent(8) if fixed else None)
            history = run()
            self.assertEqual(history, run())
            self.assertEqual(history[-1]["epsilon"], 0.05)
            self.assertTrue(all(h["x_reward"] == -h["o_reward"] for h in history))
