"""Verify every opponent response and every tied greedy move in the saved policy."""
import unittest
from copy import copy

from environment import TicTacToeEnvironment
from main import OUT
from model import load


class PolicyTests(unittest.TestCase):
    def test_no_losing_branch(self):
        agent = load(OUT / "policy.json")

        def visit(env, side, path):
            if env.done:
                self.assertNotEqual(env.winner, -side, (side, path))
                return
            moves = env.available_actions()
            if env.current_player == side:
                values = agent.values(env.state)
                best = max(values.values())
                moves = [a for a in moves if values[a] == best]
            for move in moves:
                child = copy(env)
                child.step(move)
                visit(child, side, path + [move])

        for side in (1, -1):
            visit(TicTacToeEnvironment(), side, [])
