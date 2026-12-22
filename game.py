"""Play as X or O, or watch any two policies."""
import tkinter as tk
from tkinter import ttk

from environment import TicTacToeEnvironment
from evaluation import MinimaxAgent, RandomAgent
from main import OUT
from model import load

BG, TILE, MINT, GOLD = "#101c34", "#223553", "#64f1cb", "#ffbd72"


class Game:
    def __init__(self, root):
        self.root = root
        root.title("Tic-Tac-Toe  /  Self-play lab")
        root.configure(bg=BG, padx=22, pady=16)
        self.env = TicTacToeEnvironment()
        self.timer = None
        self.ai = load(OUT / "policy.json", seed=None)
        self.players = {"Human": None, "Self-play": self.ai,
                        "Minimax": MinimaxAgent(), "Random": RandomAgent()}
        self.seats = {}
        self.show = tk.BooleanVar()
        self.score = {1: 0, 0: 0, -1: 0}
        self.status = tk.Label(root, bg=BG, fg=MINT, font=("Segoe UI", 19, "bold"))
        self.status.pack(pady=8)
        bar = tk.Frame(root, bg=BG)
        bar.pack()
        for p, label, color, mode in [(1, "X", MINT, "Human"), (-1, "O", GOLD, "Self-play")]:
            tk.Label(bar, text=label, fg=color, bg=BG, font=("Segoe UI", 15, "bold")).pack(side="left", padx=9)
            box = ttk.Combobox(bar, values=list(self.players), width=11, state="readonly")
            box.set(mode)
            box.pack(side="left")
            box.bind("<<ComboboxSelected>>", self.reset_match)
            self.seats[p] = box
        self.board = tk.Canvas(root, width=360, height=360, highlightthickness=0, bg=BG)
        self.board.pack(pady=12)
        self.board.bind("<Button-1>", self.click)
        self.stats = tk.Label(root, bg=BG, fg="white", font=("Segoe UI", 12))
        self.stats.pack(pady=6)
        ttk.Checkbutton(root, text="Show self-play Q-values for current turn",
                        variable=self.show, command=self.draw).pack(pady=6)
        ttk.Button(root, text="New game", command=self.reset).pack(fill="x", pady=6)
        self.reset()

    def reset_match(self, event=None):
        self.score = {1: 0, 0: 0, -1: 0}
        self.reset()

    def reset(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.env.reset()
        self.turn()

    def click(self, event):
        if self.env.done or self.timer is not None:
            return
        move = event.y // 120 * 3 + event.x // 120
        if move in self.env.available_actions():
            self.env.step(move)
            self.turn()

    def turn(self):
        if self.env.done:
            self.score[self.env.winner] += 1
        else:
            agent = self.players[self.seats[self.env.current_player].get()]
            if agent:
                self.timer = self.root.after(540, self.computer_move, agent)
        self.draw()

    def computer_move(self, agent):
        self.timer = None
        self.env.step(agent.choose_action(self.env.state))
        self.turn()

    def draw(self):
        env, c = self.env, self.board
        c.delete("all")
        values = self.ai.values(env.state) if self.show.get() and not env.done else {}
        best = max(values.values(), default=None)
        line = set()
        if env.winner:
            for cells in env.WIN_LINES:
                if all(env.board[i] == env.winner for i in cells):
                    line.update(cells)
        for i, mark in enumerate(env.board):
            x, y = 60 + 120*(i%3), 60 + 120*(i//3)
            color = MINT if mark == 1 else GOLD
            border = color if i in line else MINT if i in values and values[i] == best else TILE
            c.create_rectangle(x-54, y-54, x+54, y+54, fill=TILE, outline=border, width=3)
            if mark == 1:
                for sign in (-1, 1):
                    c.create_line(x-28, y-28*sign, x+28, y+28*sign, fill=color, width=9, capstyle="round")
            elif mark == -1:
                c.create_oval(x-31, y-31, x+31, y+31, outline=color, width=9)
            elif i in values:
                c.create_text(x, y, text=f"{values[i]:+.3f}", fill="white", font=("Segoe UI", 15))
        status = {1:"X wins", -1:"O wins", 0:"Draw"}[env.winner] if env.done else (
            ("X" if env.current_player == 1 else "O") + " to move")
        self.status.configure(text=status)
        self.stats.configure(text=f"X   {self.score[1]}      Draws   {self.score[0]}      O   {self.score[-1]}")


if __name__ == "__main__":
    window = tk.Tk()
    Game(window)
    window.mainloop()
