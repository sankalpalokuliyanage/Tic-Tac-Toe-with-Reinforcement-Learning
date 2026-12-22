import unittest

from environment import TicTacToeEnvironment


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        self.env = TicTacToeEnvironment()

    def test_turns_and_mask(self):
        env = self.env
        initial = env.state
        state, reward, done = env.step(4)
        self.assertEqual(initial, ((0,) * 9, 1))
        self.assertEqual(state, ((0, 0, 0, 0, 1, 0, 0, 0, 0), -1))
        self.assertEqual((reward, done), (0, False))
        self.assertEqual(env.available_actions(), [0, 1, 2, 3, 5, 6, 7, 8])
        self.assertEqual(env.action_mask(), (True,) * 4 + (False,) + (True,) * 4)
        env.step(0)
        self.assertEqual(env.current_player, env.X)
        self.assertEqual(env.board[0], env.O)

    def test_invalid_moves_preserve_state(self):
        self.env.step(3)
        before = self.env.state
        for move in (-1, 9, 3, True, 1.5, "2", None):
            with self.assertRaises(ValueError):
                self.env.step(move)
            self.assertEqual(self.env.state, before)

    def test_every_winning_line_for_both_players(self):
        env = self.env
        for line in ("012", "345", "678", "036", "147", "258", "048", "246"):
            a, b, c = map(int, line)
            d, e, f = [i for i in range(9) if i not in (a, b, c)][:3]
            # Pick three opposing cells that cannot win first.
            if (d, e, f) in env.WIN_LINES:
                f = next(i for i in range(9) if i not in (a, b, c, d, e, f))
            for player, moves in [(env.X, [a, d, b, e, c]), (env.O, [d, a, e, b, f, c])]:
                with self.subTest(line=line, player=player):
                    env.reset()
                    for move in moves[:-1]:
                        self.assertFalse(env.step(move)[2])
                    self.assertEqual(env.step(c)[1:], (1, True))
                    self.assertEqual(env.winner, player)
                    self.assertEqual(env.reward_for(-player), -1)
                    self.assertEqual(env.available_actions(), [])
                    self.assertFalse(any(env.action_mask()))
                    with self.assertRaises(RuntimeError):
                        env.step(0)

    def test_full_board_and_reset(self):
        env = self.env
        for moves, winner in [("012435768", 0), ("014235768", 1)]:
            for move in moves:
                env.step(int(move))
            self.assertTrue(env.done)
            self.assertEqual(env.winner, winner)
            self.assertEqual(env.current_player, 0)
            self.assertEqual(env.reset(), ((0,) * 9, env.X))
            self.assertFalse(env.done)
            self.assertEqual(env.winner, 0)


if __name__ == "__main__":
    unittest.main()
