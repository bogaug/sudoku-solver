"""Command line interface for the Sudoku solver.

Usage examples:

    python main.py examples/easy.txt
    python main.py --puzzle "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
    cat examples/hard.txt | python main.py
"""

import argparse
import sys
import time

from sudoku import Board, solve, UnsolvableError


def read_puzzle(args):
    """Read the puzzle text from a file, an inline string or stdin."""
    if args.puzzle:
        return args.puzzle
    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            return handle.read()
    return sys.stdin.read()


def main():
    parser = argparse.ArgumentParser(description="Solve a Sudoku puzzle.")
    parser.add_argument("file", nargs="?", help="Path to a puzzle file")
    parser.add_argument(
        "--puzzle",
        help="Puzzle as a single string, dots or zeros for empty cells",
    )
    args = parser.parse_args()

    try:
        board = Board.from_string(read_puzzle(args))
    except ValueError as err:
        print(f"Input error: {err}", file=sys.stderr)
        return 1

    print("Puzzle:")
    print(board)
    print()

    start = time.perf_counter()
    try:
        solution, stats = solve(board)
    except UnsolvableError as err:
        print(f"No solution: {err}", file=sys.stderr)
        return 2
    elapsed = (time.perf_counter() - start) * 1000

    print("Solution:")
    print(solution)
    print()
    print(f"Solved in {elapsed:.1f} ms with {stats['guesses']} guesses")
    return 0


if __name__ == "__main__":
    sys.exit(main())
