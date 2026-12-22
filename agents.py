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


class QLearningAgent(RandomAgent):
    """Share estimates across X and O by treating the mover as +1."""

    def __init__(self, seed=None, alpha=0.3, gamma=0.95):
        super().__init__(seed)
        if not (0 < alpha <= 1 and 0 <= gamma <= 1):
            raise ValueError("Invalid learning rate or discount")
        self.alpha, self.gamma = alpha, gamma
        self.q = {}

    def key(self, state, action):
        board, player = state
        return tuple(x * player for x in board), action

    def values(self, state):
        return {a: self.q.get(self.key(state, a), 0.0) for a in legal(state)}

    def choose_action(self, state, epsilon=0):
        if not 0 <= epsilon <= 1:
            raise ValueError("epsilon must be in [0, 1]")
        if epsilon and self.rng.random() < epsilon:
            return super().choose_action(state)
        values = self.values(state)
        best = max(values.values())
        return self.rng.choice([a for a, v in values.items() if v == best])

    def update(self, state, action, reward, new):
        # new is the SAME player's next turn, or a terminal observation.
        if action not in legal(state) or new[1] not in (0, state[1]):
            raise ValueError("Expected legal action and same-player transition")
        target = reward
        if new[1]:
            target += self.gamma * max(self.values(new).values())
        key = self.key(state, action)
        old = self.q.get(key, 0.0)
        self.q[key] = old + self.alpha * (target - old)


class SymmetricAgent(QLearningAgent):
    def key(self, state, action):
        from symmetry import canonical
        return canonical(*super().key(state, action))
