"""Board model for a standard nine by nine Sudoku grid.

The board is stored as a flat list of eighty one integers where zero
means an empty cell. The class knows how to parse a puzzle from text,
validate the current state and render itself as a readable grid.
"""

SIZE = 9
BOX = 3
DIGITS = set(range(1, 10))


class Board:
    """A nine by nine Sudoku board."""

    def __init__(self, cells):
        if len(cells) != SIZE * SIZE:
            raise ValueError("A board needs exactly 81 cells")
        if any(c not in range(10) for c in cells):
            raise ValueError("Cells must be integers between 0 and 9")
        self.cells = list(cells)

    @classmethod
    def from_string(cls, text):
        """Build a board from text.

        Accepted formats are flexible: digits one to nine are values,
        zero and the dot character are empty cells, every other
        character is ignored. This allows both compact single line
        puzzles and pretty printed grids as input.
        """
        cells = []
        for ch in text:
            if ch.isdigit():
                cells.append(int(ch))
            elif ch == ".":
                cells.append(0)
        if len(cells) != SIZE * SIZE:
            raise ValueError(
                f"Expected 81 cells, found {len(cells)} in the input text"
            )
        return cls(cells)

    def get(self, row, col):
        return self.cells[row * SIZE + col]

    def set(self, row, col, value):
        self.cells[row * SIZE + col] = value

    def row_values(self, row):
        return [self.get(row, c) for c in range(SIZE)]

    def col_values(self, col):
        return [self.get(r, col) for r in range(SIZE)]

    def box_values(self, row, col):
        """Values of the three by three box containing the given cell."""
        top = (row // BOX) * BOX
        left = (col // BOX) * BOX
        return [
            self.get(r, c)
            for r in range(top, top + BOX)
            for c in range(left, left + BOX)
        ]

    def candidates(self, row, col):
        """Set of digits that can legally be placed in an empty cell."""
        used = set(self.row_values(row))
        used |= set(self.col_values(col))
        used |= set(self.box_values(row, col))
        return DIGITS - used

    def empty_cells(self):
        """List of coordinates of every empty cell."""
        return [
            (i // SIZE, i % SIZE)
            for i, v in enumerate(self.cells)
            if v == 0
        ]

    def is_valid(self):
        """True when no row, column or box contains a duplicate digit."""
        def clean(values):
            filled = [v for v in values if v != 0]
            return len(filled) == len(set(filled))

        for i in range(SIZE):
            if not clean(self.row_values(i)):
                return False
            if not clean(self.col_values(i)):
                return False
        for r in range(0, SIZE, BOX):
            for c in range(0, SIZE, BOX):
                if not clean(self.box_values(r, c)):
                    return False
        return True

    def is_complete(self):
        return 0 not in self.cells

    def copy(self):
        return Board(self.cells)

    def __str__(self):
        """Render the board with box separators for humans."""
        lines = []
        for r in range(SIZE):
            if r % BOX == 0 and r != 0:
                lines.append("------+-------+------")
            row = []
            for c in range(SIZE):
                if c % BOX == 0 and c != 0:
                    row.append("|")
                v = self.get(r, c)
                row.append(str(v) if v else ".")
            lines.append(" ".join(row))
        return "\n".join(lines)
