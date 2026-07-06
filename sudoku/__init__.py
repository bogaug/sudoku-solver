"""Sudoku package: board model and solving engine."""

from .board import Board
from .solver import solve, UnsolvableError

__all__ = ["Board", "solve", "UnsolvableError"]
