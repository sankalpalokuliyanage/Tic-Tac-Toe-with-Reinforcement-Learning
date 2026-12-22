"""Two-player Tic-Tac-Toe with one move per environment step."""

State = tuple[tuple[int, ...], int]  # Board and next player (0 when finished)


class TicTacToeEnvironment:
    X, O, EMPTY = 1, -1, 0
    num_actions = 9
    WIN_LINES = (
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6),
    )

    def __init__(self):
        self.reset()

    @property
    def state(self) -> State:
        return self.board, self.current_player

    def reset(self) -> State:
        self.board = (self.EMPTY,) * self.num_actions
        self.current_player = self.X
        self.winner = self.EMPTY
        self.done = False
        return self.state

    def available_actions(self) -> list[int]:
        """Return legal cell indices in row-major order."""
        if self.done:
            return []
        return [i for i, cell in enumerate(self.board) if cell == self.EMPTY]

    def action_mask(self) -> tuple[bool, ...]:
        return tuple(not self.done and cell == self.EMPTY for cell in self.board)

    def reward_for(self, player: int) -> int:
        """Return +1 for the winner, -1 for the loser, otherwise 0."""
        if type(player) is not int or player not in (self.X, self.O):
            raise ValueError("Player must be X (1) or O (-1).")
        return self.winner * player

    def step(self, action: int) -> tuple[State, int, bool]:
        """Return next state, reward for the player who moved, and game over.

        On a win, use reward_for(opponent) to score the opponent's last move.
        """
        if self.done:
            raise RuntimeError("Game over. Call reset() to play again.")
        if type(action) is not int or not 0 <= action < self.num_actions:
            raise ValueError("Choose an integer from 0 to 8.")
        if self.board[action] != self.EMPTY:
            raise ValueError("That cell is occupied.")

        player = self.current_player
        self.board = self.board[:action] + (player,) + self.board[action + 1:]
        for a, b, c in self.WIN_LINES:
            if self.board[a] == self.board[b] == self.board[c] == player:
                self.winner = player
                break

        self.done = self.winner != self.EMPTY or self.EMPTY not in self.board
        self.current_player = self.EMPTY if self.done else -player
        return self.state, self.reward_for(player), self.done

    def render(self) -> str:
        """Show the action number in every free cell."""
        marks = {self.X: "X", self.O: "O"}
        cells = [marks.get(value, str(i)) for i, value in enumerate(self.board)]
        rows = [" | ".join(cells[i:i + 3]) for i in range(0, 9, 3)]
        return "\n--+---+--\n".join(rows)


def play():
    env = TicTacToeEnvironment()
    marks = {env.X: "X", env.O: "O"}
    print("Tic-Tac-Toe   |   0-8 move   R restart   Q quit")
    while True:
        print("\n" + env.render())
        if env.done:
            print(f"{marks[env.winner]} wins!" if env.winner else "Draw!")
            prompt = "R restart or Q quit: "
        else:
            prompt = f"{marks[env.current_player]} to move: "
        try:
            choice = input(prompt).strip().lower()
        except (EOFError, KeyboardInterrupt):
            return
        if choice == "q":
            return
        if choice == "r":
            env.reset()
        elif not env.done:
            if choice not in {str(i) for i in env.available_actions()}:
                print("Choose a free cell from the board.")
                continue
            env.step(int(choice))


if __name__ == "__main__":
    play()
