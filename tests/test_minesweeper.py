import pathlib
import subprocess
import sys
import unittest

FRONTEND = pathlib.Path(__file__).resolve().parents[1] / "frontend"
sys.path.insert(0, str(FRONTEND))
from backend_api import Minesweeper, _lib


class BoardCreationTests(unittest.TestCase):
    def test_dimension_and_mine_boundaries(self):
        # Expected validity follows the documented [5, 30] and [1, floor(r*c/3)] ranges.
        cases = (
            (5, 5, 1, True),
            (5, 5, 8, True),
            (5, 5, 9, False),
            (5, 5, 0, False),
            (4, 5, 1, False),
            (5, 4, 1, False),
            (31, 5, 1, False),
            (5, 31, 1, False),
            (30, 30, 300, True),
            (30, 30, 301, False),
            (5, 30, 50, True),
            (30, 5, 51, False),
        )
        for rows, cols, mines, expected in cases:
            with self.subTest(rows=rows, cols=cols, mines=mines):
                handle = _lib.my_create(rows, cols, mines)
                try:
                    self.assertEqual(bool(handle), expected)
                finally:
                    if handle:
                        _lib.my_free(handle)
        print(f"Board creation: {len(cases)} boundary cases")


class FrontendBackendIntegrationTests(unittest.TestCase):
    def test_import_does_not_open_gui(self):
        command = (
            "import tkinter; from unittest.mock import patch; "
            "guard = patch.object(tkinter, 'Tk', side_effect=AssertionError('Tk called on import')); "
            "guard.start(); import main"
        )
        process = subprocess.run(
            [sys.executable, "-c", command], cwd=FRONTEND,
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(process.returncode, 0, process.stderr)

    def test_play_from_flag_to_victory(self):
        board = Minesweeper(5, 5, 1)
        self.addCleanup(board.close)
        self.assertEqual(board.check_result(), 0)
        self.assertEqual(board.get_score(), -1)
        self.assertEqual(board.on_right(0, 0), 1)
        self.assertEqual(board.get_flags(0, 0), 1)
        self.assertEqual(board.on_left(0, 0), -1)
        self.assertEqual(board.on_right(0, 0), 1)
        self.assertEqual(board.on_left(0, 0), 1)
        self.assertEqual(board.get_bomb(0, 0), 0)
        self.assertEqual(board.get_clicked(0, 0), 1)
        with self.assertRaises(ValueError):
            board.get_bomb(5, 0)

        mines = []
        for row in range(5):
            for col in range(5):
                if board.get_bomb(row, col):
                    mines.append((row, col))
                elif not board.get_clicked(row, col):
                    self.assertEqual(board.on_left(row, col), 1)
        self.assertEqual(len(mines), 1)
        self.assertEqual(board.check_result(), 0)
        self.assertEqual(board.on_right(*mines[0]), 1)
        self.assertEqual(board.check_result(), 1)
        self.assertGreater(board.get_score(), 100)
        self.assertEqual(board.on_left(*mines[0]), -1)
