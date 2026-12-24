# Three in a Row

A Python Tic-Tac-Toe game for one or two players. Play against an adaptive computer opponent or share a keyboard with a friend. Built with Tkinter and the Python standard library.

<p align="center">
  <img src="docs/preview.svg" width="350" alt="Desktop interface preview showing O winning the left column">
</p>

## Quick start

Use Python 3.10 or newer with Tkinter. The game runs locally and requires no pip packages.

Open the project folder in VS Code, select **Terminal → New Terminal**, then run on Windows

```powershell
py main.py
```

On macOS or Linux, use `python3 main.py`. If a Linux installation lacks Tkinter, install the Python Tk package for your distribution.

## How to play

| Control | Action |
| --- | --- |
| Click a square or press 1–9 | Place your mark. Numbers run left to right, starting at the top left. |
| Vs computer | The computer starts with X on a random square. You play O. |
| Two players | X starts on an empty board. Players alternate on one device. |
| R or New round | Start over without changing the score. |
| Reset scores | Confirm to clear the current mode's totals. |

Complete a row, column or diagonal to win. Switching modes starts a new round. The game saves each mode's totals separately in `scores.json` beside the program. Keep the folder writable for scores to persist.

## Adaptive difficulty

Every solo round starts with a random X on any of the nine squares. The same opening can occur twice. Consecutive solo wins determine the level at the start of the next round.

| Win streak | Level | Computer strategy after the opening |
| --- | --- | --- |
| 0–1 | Normal | Picks a random free square |
| 2–3 | Medium | Takes an immediate win when available |
| 4–5 | Hard | Takes a win or blocks your next win |
| 6+ | Expert | Searches remaining moves using minimax |

A draw or loss resets the streak to zero. Your total wins stay on the scoreboard. Unfinished rounds and two-player games do not affect your solo streak. Resetting solo scores returns the next round to Normal. The desktop edition saves progress between sessions. The terminal edition tracks your streak until you exit.

## Inside the project

| File | Purpose |
| --- | --- |
| `main.py` | Desktop interface, keyboard shortcuts, computer turn timer and local scores |
| `game.py` | Three-by-three board, move validation and win detection |
| `terminal.py` | Console edition with session scores. Run with `py terminal.py` on Windows. |
| `test_game.py` | Rules and control tests using a simulated canvas |
| `.github/workflows/tests.yml` | Runs tests on Windows for pushes and pull requests |

The board stores each row as a list. For example, square 7 maps to row 2, column 0 using `divmod(7 - 1, 3)`. Each move checks the eight winning lines before checking for a draw, so a win on the last square counts.

## Testing

```sh
python -m unittest -v
```

Tests cover invalid input, winning lines, draws, final-square wins, interrupted turns, mode switching and saved scores. The SVG above illustrates a sample round. Font rendering varies by platform.
