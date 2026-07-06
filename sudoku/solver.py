"""Sudoku solving engine.

The solver combines two classic techniques:

1. Constraint propagation. Every cell that has exactly one legal
   candidate is filled immediately, which often solves easy puzzles
   without any search at all.
2. Backtracking search guided by the minimum remaining values
   heuristic. Among the empty cells the solver always branches on the
   one with the fewest candidates, which keeps the search tree small.
"""

from .board import Board


class UnsolvableError(Exception):
    """Raised when a puzzle has no solution."""


def propagate(board):
    """Fill every cell that has a single candidate, repeatedly.

    Returns False if a contradiction is found, meaning some empty cell
    has no legal candidate at all.
    """
    changed = True
    while changed:
        changed = False
        for row, col in board.empty_cells():
            options = board.candidates(row, col)
            if not options:
                return False
            if len(options) == 1:
                board.set(row, col, options.pop())
                changed = True
    return True


def _best_cell(board):
    """Return the empty cell with the fewest candidates, or None."""
    best = None
    best_options = None
    for row, col in board.empty_cells():
        options = board.candidates(row, col)
        if best is None or len(options) < len(best_options):
            best = (row, col)
            best_options = options
            if len(options) <= 2:
                # Two candidates is already near optimal, stop early.
                break
    return best, best_options


def _search(board, stats):
    """Recursive backtracking search. Returns a solved board or None."""
    if not propagate(board):
        return None
    if board.is_complete():
        return board

    cell, options = _best_cell(board)
    row, col = cell
    for value in sorted(options):
        stats["guesses"] += 1
        attempt = board.copy()
        attempt.set(row, col, value)
        result = _search(attempt, stats)
        if result is not None:
            return result
    return None


def solve(board):
    """Solve a board and return a tuple of (solution, stats).

    The input board is never modified. Raises UnsolvableError when the
    puzzle is invalid or has no solution.
    """
    if not board.is_valid():
        raise UnsolvableError("The starting board breaks the Sudoku rules")

    stats = {"guesses": 0}
    solution = _search(board.copy(), stats)
    if solution is None:
        raise UnsolvableError("This puzzle has no solution")
    return solution, stats
