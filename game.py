"""Rules shared by the desktop interface and its tests."""
from random import choice

LINES = ((1, 2, 3), (4, 5, 6), (7, 8, 9),
         (1, 4, 7), (2, 5, 8), (3, 6, 9),
         (1, 5, 9), (3, 5, 7))


class Game:
    def __init__(self, solo=True, streak=0):
        self.level = difficulty(streak)
        self.solo = solo
        self.board = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        self.turn = "X"
        self.result = None
        self.line = ()
        if solo:
            self.play(choice(self.free()))

    def at(self, number):
        row, col = divmod(number - 1, 3)
        return self.board[row][col]

    def play(self, number):
        if self.result or type(number) is not int or not 1 <= number <= 9:
            return False
        if self.at(number) != number:
            return False
        row, col = divmod(number - 1, 3)
        self.board[row][col] = self.turn
        for line in LINES:
            if all(self.at(i) == self.turn for i in line):
                self.line = line
                self.result = self.turn
                return True
        if not self.free():
            self.result = "tie"
        else:
            self.turn = "O" if self.turn == "X" else "X"
        return True

    def free(self):
        return [i for i in range(1, 10) if self.at(i) == i]

    def computer_move(self):
        if self.solo and self.turn == "X" and not self.result:
            return self.play(choose_move(self.board, self.level))
        return False


def next_streak(streak, result):
    return streak + 1 if result == "O" else 0


def difficulty(streak):
    if streak >= 6:
        return "Expert"
    if streak >= 4:
        return "Hard"
    if streak >= 2:
        return "Medium"
    return "Normal"


def evaluate(cells, turn):
    """Minimax. Prefer faster wins and delay losses."""
    free = [i for i in range(1, 10) if cells[i] == i]
    for a, b, c in LINES:
        if cells[a] == cells[b] == cells[c]:
            return (1 + len(free)) * (1 if cells[a] == "X" else -1)
    if not free:
        return 0
    values = []
    for i in free:
        cells[i] = turn
        values.append(evaluate(cells, "O" if turn == "X" else "X"))
        cells[i] = i
    return max(values) if turn == "X" else min(values)


def choose_move(board, level):
    # Index 0 is unused so that the line numbers match the printed board.
    cells = [None] + [value for row in board for value in row]
    free = [i for i in range(1, 10) if cells[i] == i]
    if len(free) == 9 or level == "Normal":
        return choice(free)

    if level == "Expert":
        scores = {}
        for i in free:
            cells[i] = "X"
            scores[i] = evaluate(cells, "O")
            cells[i] = i
        best = max(scores.values())
        return choice([i for i in free if scores[i] == best])

    # Try to win first. Hard also blocks an immediate opponent win.
    for sign in ("X", "O") if level == "Hard" else ("X",):
        for line in LINES:
            if sum(cells[i] == sign for i in line) == 2:
                for i in line:
                    if i in free:
                        return i
    return choice(free)
