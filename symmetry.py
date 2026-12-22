"""Merge equivalent board AND action pairs under all eight square symmetries."""
from functools import lru_cache


def permutations():
    grid = list(range(9))
    for _ in range(4):
        yield tuple(grid)
        yield tuple(grid[i] for i in (2, 1, 0, 5, 4, 3, 8, 7, 6))
        grid = [grid[i] for i in (6, 3, 0, 7, 4, 1, 8, 5, 2)]


TRANSFORMS = tuple(permutations())


@lru_cache(None)
def canonical(board, action):
    return min((tuple(board[i] for i in order), order.index(action))
               for order in TRANSFORMS)
