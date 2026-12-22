"""Policies use immutable (board, player) observations."""
from random import Random

from environment import TicTacToeEnvironment


def legal(state):
    board, player = state
    if not player:
        raise ValueError("No move after game over")
    return [i for i, cell in enumerate(board) if not cell]


class RandomAgent:
    def __init__(self, seed=None):
        self.rng = Random(seed)

    def choose_action(self, state):
        return self.rng.choice(legal(state))


if __name__ == "__main__":
    env = TicTacToeEnvironment()
    agent = RandomAgent(7)
    while not env.done:
        env.step(agent.choose_action(env.state))
        print(env.render(), "\n")
    print({1: "X wins", -1: "O wins", 0: "Draw"}[env.winner])
