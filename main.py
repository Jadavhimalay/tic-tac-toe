"""Three in a Row • a local Tkinter game."""
import json
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from game import Game, next_streak, difficulty

SAVE = Path(__file__).with_name("scores.json")
BG, PANEL, HOVER = "#101523", "#202a40", "#303f59"
WHITE, MUTED = "#f7f8ff", "#aab9d3"
MINT, GOLD = "#69ebcc", "#ffb878"
INK = {"X": GOLD, "O": MINT, "tie": WHITE}
W, H = 440, 664


def load_scores(path):
    scores = {mode: dict(X=0, O=0, tie=0) for mode in ("solo", "duo")}
    scores["solo"]["streak"] = 0
    try:
        data = json.loads(path.read_text(encoding="utf8"))
        for mode in scores:
            for key in scores[mode]:
                value = data[mode].get(key, 0)
                if type(value) is int and 0 <= value < 100000000:
                    scores[mode][key] = value
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return scores


class App:
    def __init__(self, root):
        self.root = root
        root.title("Three in a Row | Tic-Tac-Toe")
        root.configure(bg=BG)
        root.minsize(330, 498)
        self.canvas = tk.Canvas(root, bg=BG, highlightthickness=0, width=W, height=H)
        self.canvas.pack(expand=True, fill="both")
        self.scores = load_scores(SAVE)
        self.saved = True
        self.pending = self.hover = None
        self.scale, self.dx, self.dy = 1, 0, 0
        self.canvas.bind("<Configure>", self.resize)
        self.canvas.bind("<Motion>", self.motion)
        self.canvas.bind("<Leave>", lambda e: self.highlight(None))
        self.canvas.bind("<Button-1>", self.click)
        root.bind("<Key>", self.key)
        self.start("solo")

    def resize(self, event):
        self.scale = min(event.width / W, event.height / H)
        self.dx = (event.width - W * self.scale) / 2
        self.dy = (event.height - H * self.scale) / 2
        self.draw()

    def start(self, mode):
        if self.pending is not None:
            self.root.after_cancel(self.pending)
        self.pending = self.hover = None
        self.mode = mode
        self.game = Game(mode == "solo", self.scores[mode].get("streak", 0))
        self.draw()

    def save(self):
        try:
            temp = SAVE.with_suffix(".json.tmp")
            temp.write_text(json.dumps(self.scores, indent=2), encoding="utf8")
            temp.replace(SAVE)
            self.saved = True
        except OSError:
            self.saved = False

    def move(self, number):
        if self.pending is not None or not self.game.play(number):
            return
        if self.game.solo and not self.game.result:
            self.pending = self.root.after(420, self.reply)
        self.finish_turn()

    def reply(self):
        self.pending = None
        if self.game.computer_move():
            self.finish_turn()

    def finish_turn(self):
        self.hover = None
        if self.game.result:
            scores = self.scores[self.mode]
            scores[self.game.result] += 1
            if self.game.solo:
                scores["streak"] = next_streak(scores["streak"], self.game.result)
            self.save()
        self.draw()

    def key(self, event):
        if event.char in tuple("123456789"):
            self.move(int(event.char))
        elif event.keysym.lower() == "r":
            self.start(self.mode)

    def target(self, event):
        x = (event.x - self.dx) / self.scale
        y = (event.y - self.dy) / self.scale
        for name, (a, b, c, d) in self.buttons.items():
            if a <= x <= c and b <= y <= d:
                return name
        return None

    def click(self, event):
        name = self.target(event)
        if isinstance(name, int):
            self.move(name)
        elif name == "new":
            self.start(self.mode)
        elif name in ("solo", "duo") and name != self.mode:
            self.start(name)
        elif name == "reset" and messagebox.askyesno(
                "Reset scores", "Clear the scores for this mode?"):
            for key in self.scores[self.mode]:
                self.scores[self.mode][key] = 0
            self.save()
            self.draw()

    def motion(self, event):
        self.highlight(self.target(event))

    def highlight(self, name):
        if self.hover != name:
            self.hover = name
            self.draw()

    def points(self, *coords):
        return [v * self.scale + (self.dy if i % 2 else self.dx)
                for i, v in enumerate(coords)]

    def box(self, x, y, w, h, color, name=None):
        if name is not None:
            self.buttons[name] = (x, y, x+w, y+h)
            if name == self.hover:
                color = "#a2f8e4" if color == MINT else HOVER
        r = 12
        coords = self.points(x+r,y, x+w-r,y, x+w,y, x+w,y+r,
                             x+w,y+h-r, x+w,y+h, x+w-r,y+h, x+r,y+h,
                             x,y+h, x,y+h-r, x,y+r, x,y)
        self.canvas.create_polygon(*coords, fill=color, smooth=True)

    def text(self, x, y, label, size=15, color=WHITE, anchor="center"):
        font = ("Segoe UI", -round(size*self.scale), "bold")
        self.canvas.create_text(*self.points(x,y), text=label, fill=color,
                                font=font, anchor=anchor)

    def mark(self, x, y, sign):
        width = 9*self.scale
        if sign == "O":
            self.canvas.create_oval(*self.points(x-29,y-29,x+29,y+29),
                                    outline=MINT, width=width)
        elif sign == "X":
            for d in (-25, 25):
                self.canvas.create_line(*self.points(x-25,y-d,x+25,y+d),
                                        fill=GOLD, width=width, capstyle="round")
        else:
            self.text(x, y, sign, 19, MUTED)

    def draw(self):
        self.canvas.delete("all")
        self.buttons = {}
        g = self.game
        self.text(28, 34, "Three in a Row", 28, WHITE, "w")
        if g.solo:
            streak = self.scores["solo"]["streak"]
            label = "Next: " + difficulty(streak) if g.result else g.level
            self.text(412, 24, label.upper(), 12, MINT, "e")
            self.text(412, 43, f"Win streak: {streak}", 12, MUTED, "e")
        else:
            self.text(412, 36, "TWO PLAYERS", 12, MINT, "e")
        for x, mode, label in [(28,"solo","Vs computer"), (224,"duo","Two players")]:
            active = mode == self.mode
            self.box(x, 66, 188, 40, MINT if active else PANEL,
                     None if active else mode)
            self.text(x+94, 86, label, 15, BG if active else WHITE)

        names = {"X": "Computer", "O": "You"} if g.solo else {"X":"Player X", "O":"Player O"}
        for x, key in zip((88, 220, 352), ("O","tie","X")):
            self.text(x, 132, names.get(key, "Ties"), 14, MUTED)
            self.text(x, 158, self.scores[self.mode][key], 23, INK[key])

        if g.result == "tie":
            status = "It's a tie!"
        elif g.result:
            status = "You won!" if g.solo and g.result == "O" else names[g.result]+" wins!"
        elif g.solo:
            status = "Computer is thinking..." if self.pending is not None else "Your turn  /  O"
        else:
            status = names[g.turn]+"'s turn"
        self.text(220, 196, status, 18, INK[g.result or g.turn])

        for n in range(1, 10):
            row, col = divmod(n-1, 3)
            x, y = 44+120*col, 219+120*row
            enabled = g.at(n) == n and not g.result and self.pending is None
            color = PANEL
            if n in g.line:
                color = "#164f4d" if g.result == "O" else "#593e32"
            self.box(x, y, 112, 112, color, n if enabled else None)
            self.mark(x+56, y+56, g.at(n))

        self.box(44, 588, 212, 42, MINT, "new")
        self.text(150, 609, "Play again" if g.result else "New round", 16, BG)
        self.box(264, 588, 132, 42, PANEL, "reset")
        self.text(330, 609, "Reset scores", 14)
        hint = "Keys 1-9 to play    /    R for a new round" if self.saved else "Scores could not be saved to disk"
        self.text(220, 647, hint, 12, MUTED)
        self.canvas.configure(cursor="hand2" if self.hover in self.buttons else "")


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
