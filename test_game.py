import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import main
from game import Game, LINES, difficulty, choose_move


class Rules(unittest.TestCase):
    def test_opening_and_invalid_moves(self):
        with patch("game.choice", return_value=5):
            game = Game()
        self.assertEqual(game.at(5), "X")
        for value in [0, 10, "1", 1.5, 5, None]:
            self.assertFalse(game.play(value))
        self.assertEqual(game.turn, "O")
        self.assertEqual(len(game.free()), 8)

    def test_levels(self):
        self.assertEqual([difficulty(i) for i in range(8)],
                         ["Normal"]*2 + ["Medium"]*2 + ["Hard"]*2 + ["Expert"]*2)

    def test_openings(self):
        for i in range(1, 10):
            with patch("game.choice", return_value=i) as pick:
                game = Game(streak=6)
                pick.assert_called_once_with(list(range(1, 10)))
                self.assertEqual(game.at(i), "X")

    def test_tactics(self):
        board = [["O", "O", 3], ["X", "X", 6], [7, 8, 9]]
        for level in ("Medium", "Hard", "Expert"):
            self.assertEqual(choose_move(board, level), 6)
        board = [["O", "O", 3], [4, "X", 6], [7, 8, "X"]]
        for level in ("Hard", "Expert"):
            self.assertEqual(choose_move(board, level), 3)

    def test_all_lines(self):
        for a, b, c in LINES:
            game = Game(False)
            other = [n for n in game.free() if n not in (a, b, c)]
            for move in (a, other[0], b, other[1], c):
                self.assertTrue(game.play(move))
            self.assertEqual(game.result, "X")
            self.assertEqual(game.line, (a, b, c))
            self.assertFalse(game.play(other[2]))

    def test_tie(self):
        with patch("game.choice", return_value=5):
            game = Game()
        for n in [1, 2, 6, 3, 7, 4, 8, 9]:
            self.assertTrue(game.play(n))
        self.assertEqual(game.result, "tie")
        self.assertFalse(game.computer_move())

    def test_last_move_win(self):
        game = Game(False)
        for n in [1, 2, 3, 4, 5, 6, 8, 7, 9]:
            self.assertTrue(game.play(n))
        self.assertEqual(game.result, "X")


class Controls(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "scores.json"
        for target, value in [("main.SAVE", self.path), ("main.tk.Canvas", MagicMock())]:
            patcher = patch(target, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.root = MagicMock()
        with patch("game.choice", return_value=5):
            self.app = main.App(self.root)

    def test_restart_cancels_pending_turn(self):
        self.app.click(MagicMock(x=100, y=275))
        self.app.move(2)
        self.assertEqual(self.app.game.at(2), 2)
        self.app.key(MagicMock(char="r", keysym="r"))
        self.root.after_cancel.assert_called_once()
        self.assertEqual(len(self.app.game.free()), 8)

    def test_scores_and_modes(self):
        with patch("game.choice", side_effect=[2, 6, 3]):
            for n in [1, 8, 4]:
                self.app.move(n)
                self.app.reply()
            self.app.move(7)
        self.assertEqual(self.app.game.result, "O")
        self.app.click(MagicMock(x=300, y=85))
        self.assertFalse(self.app.game.solo)
        for n in [1, 4, 2, 5, 3]:
            self.app.key(MagicMock(char=str(n)))
        scores = main.load_scores(self.path)
        self.assertEqual(scores["solo"]["O"], 1)
        self.assertEqual(scores["duo"]["X"], 1)
        with patch("main.messagebox.askyesno", return_value=True):
            self.app.click(MagicMock(x=330, y=609))
        scores = main.load_scores(self.path)
        self.assertEqual(scores["duo"]["X"], 0)
        self.assertEqual(scores["solo"]["O"], 1)

    def test_level_up(self):
        self.app.scores["solo"].update(O=1, streak=1)
        with patch("game.choice", side_effect=[2, 6, 3]):
            for n in [1, 8, 4]:
                self.app.move(n)
                self.app.reply()
            self.app.move(7)
        self.app.start("solo")
        self.assertEqual(self.app.game.level, "Medium")
        self.assertEqual(main.App(self.root).game.level, "Medium")

    def test_streak_breaks(self):
        for result in ("X", "tie"):
            self.app.scores["solo"].update(O=20, streak=6)
            self.app.start("solo")
            self.assertEqual(self.app.game.level, "Expert")
            self.app.game.result = result
            self.app.finish_turn()
            self.app.start("solo")
            self.assertEqual(self.app.game.level, "Normal")
            self.assertEqual(self.app.scores["solo"]["O"], 20)
            self.assertEqual(main.load_scores(self.path)["solo"]["streak"], 0)

    def test_old_scores(self):
        self.path.write_text('{"solo":{"O":30},"duo":{"X":9}}')
        app = main.App(self.root)
        self.assertEqual(app.game.level, "Normal")
        self.assertEqual(app.scores["duo"]["X"], 9)
        self.assertEqual(app.scores["solo"]["O"], 30)

    def test_bad_save(self):
        self.path.write_text("broken")
        self.assertEqual(main.load_scores(self.path)["solo"]["X"], 0)


if __name__ == "__main__":
    unittest.main()
