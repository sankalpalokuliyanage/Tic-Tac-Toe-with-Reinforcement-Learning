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


class LearningTests(unittest.TestCase):
    def test_backup(self):
        from agents import QLearningAgent
        agent = QLearningAgent(7, alpha=0.5, gamma=0.9)
        env = TicTacToeEnvironment()
        start = env.state
        env.step(0)
        with self.assertRaises(ValueError):
            agent.update(start, 0, 0, env.state)
        env.step(1)
        agent.q[agent.key(env.state, 2)] = 1
        agent.update(start, 0, 0, env.state)
        self.assertEqual(agent.values(start)[0], 0.45)
        self.assertEqual(agent.choose_action(env.state), 2)
        for _ in range(30):
            self.assertIn(agent.choose_action(env.state, 1), env.available_actions())
