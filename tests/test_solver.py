"""Unit tests for the board model and the solving engine.

Run them from the project root with:

    python -m unittest discover tests
"""

import unittest

from sudoku import Board, solve, UnsolvableError

EASY = (
    "53..7...."
    "6..195..."
    ".98....6."
    "8...6...3"
    "4..8.3..1"
    "7...2...6"
    ".6....28."
    "...419..5"
    "....8..79"
)

HARD = (
    "8........"
    "..36....."
    ".7..9.2.."
    ".5...7..."
    "....457.."
    "...1...3."
    "..1....68"
    "..85...1."
    ".9....4.."
)

NO_SOLUTION = (
    "55.......".replace(".", "0")
    + "0" * 72
)


class BoardTests(unittest.TestCase):
    def test_parse_and_render_round_trip(self):
        board = Board.from_string(EASY)
        self.assertEqual(board.get(0, 0), 5)
        self.assertEqual(board.get(8, 8), 9)
        self.assertEqual(len(board.empty_cells()), EASY.count("."))

    def test_rejects_wrong_length(self):
        with self.assertRaises(ValueError):
            Board.from_string("123")

    def test_candidates_respect_all_constraints(self):
        board = Board.from_string(EASY)
        # Cell (0, 2) shares a row with 5 3 7, a column with 9 8
        # and a box with 5 3 6 9 8, so those digits are excluded.
        options = board.candidates(0, 2)
        self.assertNotIn(5, options)
        self.assertNotIn(3, options)
        self.assertNotIn(7, options)
        self.assertNotIn(6, options)
        self.assertNotIn(9, options)
        self.assertNotIn(8, options)

    def test_duplicate_in_row_is_invalid(self):
        board = Board.from_string(NO_SOLUTION)
        self.assertFalse(board.is_valid())


class SolverTests(unittest.TestCase):
    def assert_solved(self, solution):
        self.assertTrue(solution.is_complete())
        self.assertTrue(solution.is_valid())

    def test_solves_easy_puzzle(self):
        solution, _ = solve(Board.from_string(EASY))
        self.assert_solved(solution)
        # A known cell of the unique solution of this classic puzzle.
        self.assertEqual(solution.get(0, 2), 4)

    def test_solves_hard_puzzle(self):
        solution, stats = solve(Board.from_string(HARD))
        self.assert_solved(solution)
        self.assertGreaterEqual(stats["guesses"], 1)

    def test_input_board_is_not_modified(self):
        board = Board.from_string(EASY)
        before = list(board.cells)
        solve(board)
        self.assertEqual(board.cells, before)

    def test_unsolvable_puzzle_raises(self):
        with self.assertRaises(UnsolvableError):
            solve(Board.from_string(NO_SOLUTION))

    def test_empty_board_is_solvable(self):
        solution, _ = solve(Board([0] * 81))
        self.assert_solved(solution)


if __name__ == "__main__":
    unittest.main()
