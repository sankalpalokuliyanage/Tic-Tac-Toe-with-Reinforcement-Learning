"""Exact game-tree opponent and alternating-seat evaluation."""
from functools import lru_cache
from agents import RandomAgent, legal
from environment import TicTacToeEnvironment


@lru_cache(None)
def solve(board, player):
    """Negamax returns the best attainable result and all optimal moves."""
    if any(board[a] == board[b] == board[c] == -player
           for a, b, c in TicTacToeEnvironment.WIN_LINES):
        return -1, ()
    if 0 not in board:
        return 0, ()
    scores = {}
    for move in legal((board, player)):
        new = board[:move] + (player,) + board[move+1:]
        scores[move] = -solve(new, -player)[0]
    best = max(scores.values())
    return best, tuple(a for a in scores if scores[a] == best)


class MinimaxAgent(RandomAgent):
    def choose_action(self, state):
        if not state[1]:
            raise ValueError("Game over")
        return self.rng.choice(solve(*state)[1])


def evaluate(agent, opponent, games=500):
    """Use fresh random streams without disturbing subsequent training."""
    from copy import copy
    from random import Random
    a, b = copy(agent), copy(opponent)
    a.rng, b.rng = Random(101), Random(102)
    totals = [0, 0, 0]
    env = TicTacToeEnvironment()
    for i in range(games):
        env.reset()
        side = 1 if i % 2 == 0 else -1
        while not env.done:
            mover = a if env.current_player == side else b
            env.step(mover.choose_action(env.state))
        totals[1 - env.reward_for(side)] += 1
    wins, draws, losses = totals
    return dict(wins=wins, draws=draws, losses=losses,
                mean_reward=(wins-losses)/games, entries=len(getattr(a, "q", {})))
