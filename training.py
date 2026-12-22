"""Train both sides, or train against a fixed opponent on alternating sides."""
from agents import QLearningAgent, RandomAgent
from environment import TicTacToeEnvironment


def episode(agent, epsilon, opponent=None, side=1):
    env = TicTacToeEnvironment()
    pending = {}
    while not env.done:
        player = env.current_player
        if opponent is not None and player != side:
            action = opponent.choose_action(env.state)
        else:
            if player in pending:
                agent.update(*pending.pop(player), 0, env.state)
            action = agent.choose_action(env.state, epsilon)
            pending[player] = (env.state, action)
        env.step(action)
    for player, move in pending.items():
        agent.update(*move, env.reward_for(player), env.state)
    return env.winner, sum(bool(x) for x in env.board)


def train(agent, games=20000, opponent=None, start=1.0, end=0.05, watch=None):
    if games < 1 or not 0 <= end <= start <= 1:
        raise ValueError("Check episode count and epsilon range")
    history = []
    for i in range(games):
        epsilon = start + (end - start) * (i / max(1, games - 1))
        side = 1 if i % 2 == 0 else -1
        winner, moves = episode(agent, epsilon, opponent, side)
        history.append(dict(game=i+1, epsilon=round(epsilon, 5), moves=moves,
                            x_reward=winner, o_reward=-winner, entries=len(agent.q)))
        if watch:
            watch(i+1, agent)
    return history
