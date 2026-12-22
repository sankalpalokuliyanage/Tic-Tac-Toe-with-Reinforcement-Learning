import unittest

from agents import RandomAgent, TicTacToeEnvironment


class RandomTests(unittest.TestCase):
    def test_seed_and_legality(self):
        env = TicTacToeEnvironment()
        a, b = RandomAgent(7), RandomAgent(7)
        while not env.done:
            move = a.choose_action(env.state)
            self.assertEqual(move, b.choose_action(env.state))
            self.assertIn(move, env.available_actions())
            env.step(move)
        with self.assertRaises(ValueError):
            a.choose_action(env.state)
