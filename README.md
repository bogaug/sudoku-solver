# Sudoku Solver

A clean and well tested Sudoku solver written in pure Python with zero external dependencies. It combines constraint propagation with a backtracking search guided by the minimum remaining values heuristic, which lets it solve even the hardest published puzzles in well under a second. The project ships with a friendly command line interface, example puzzles and a full unit test suite.

## Quick start

1. Make sure Python 3.9 or newer is installed. Nothing else is required.
2. Clone the repository and enter the folder.
3. Solve one of the bundled puzzles: `python main.py examples/easy.txt`
4. Or pass a puzzle inline, using dots or zeros for empty cells:

```
python main.py --puzzle "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
```

The output shows the original grid, the solved grid, the time taken and the number of guesses the search needed.

```
Solution:
5 3 4 | 6 7 8 | 9 1 2
6 7 2 | 1 9 5 | 3 4 8
1 9 8 | 3 4 2 | 5 6 7
------+-------+------
8 5 9 | 7 6 1 | 4 2 3
4 2 6 | 8 5 3 | 7 9 1
7 1 3 | 9 2 4 | 8 5 6
------+-------+------
9 6 1 | 5 3 7 | 2 8 4
2 8 7 | 4 1 9 | 6 3 5
3 4 5 | 2 8 6 | 1 7 9

Solved in 5.2 ms with 0 guesses
```

## Running the tests

From the project root run: `python -m unittest discover tests`

The suite covers the board model, the constraint logic, the solver on easy and hard puzzles, the immutability of the input board and the handling of unsolvable inputs.

## Project structure

```
sudoku-solver/
    main.py                 Command line interface
    sudoku/
        __init__.py         Public package interface
        board.py            Board model, parsing and validation
        solver.py           Propagation and backtracking engine
    tests/
        test_solver.py      Unit tests for board and solver
    examples/
        easy.txt            A classic easy puzzle
        hard.txt            The famous Inkala puzzle, extremely hard
```

## How it works

The solver never brute forces blindly. It works in two phases that alternate until the grid is complete.

Phase one is constraint propagation. For every empty cell the board computes the set of legal candidates, which are the digits not already present in the same row, column or three by three box. Any cell with exactly one candidate is filled immediately, and since each placement can shrink the candidates of its neighbors, the pass repeats until nothing changes. Easy puzzles are fully solved by this phase alone, with zero guesses.

Phase two is backtracking search. When propagation stalls, the solver picks the empty cell with the fewest remaining candidates, which is the minimum remaining values heuristic, and tries each candidate in turn on a copy of the board. Every attempt goes through propagation again. If a branch reaches a contradiction, meaning some cell ends up with no legal candidate, that branch is abandoned and the next candidate is tried.

### Architecture

```mermaid
flowchart LR
    subgraph CLI
        M[main.py]
    end
    subgraph Package sudoku
        B[board.py<br>Board model]
        S[solver.py<br>Solving engine]
    end
    subgraph Data
        E[examples folder]
        T[tests folder]
    end
    M -->|parses input with| B
    M -->|calls solve| S
    S -->|reads and writes cells via| B
    E --> M
    T -->|verifies| B
    T -->|verifies| S
```

### The solving algorithm

```mermaid
flowchart TD
    A[Start with the input board] --> B[Validate the board]
    B -->|invalid| X[Raise UnsolvableError]
    B -->|valid| C[Constraint propagation:<br>fill every single candidate cell]
    C --> D{Contradiction found?}
    D -->|yes| E[Backtrack to the previous guess]
    D -->|no| F{Board complete?}
    F -->|yes| G[Return the solution]
    F -->|no| H[Pick the empty cell with<br>the fewest candidates]
    H --> I[Try the next candidate<br>on a copy of the board]
    I --> C
    E -->|no guesses left| X
    E -->|another candidate exists| I
```

### A solve request step by step

```mermaid
sequenceDiagram
    participant U as User
    participant M as main.py
    participant B as Board
    participant S as Solver
    U->>M: python main.py examples/hard.txt
    M->>B: Board.from_string(text)
    B-->>M: parsed board
    M->>S: solve(board)
    S->>S: propagate, then search with MRV
    S-->>M: solution and statistics
    M-->>U: printed grids, time and guess count
```

## Design choices

The board is a flat list of eighty one integers, which keeps copying cheap, and copying is the operation the backtracking search performs most often. The solver works on copies and never mutates the caller board, so the library is safe to use from other code. The parser ignores every character that is not a digit or a dot, so it accepts compact single line puzzles, pretty printed grids and the example files interchangeably. The public interface of the package is intentionally tiny: one class, one function, one exception.

## Using it as a library

```python
from sudoku import Board, solve

board = Board.from_string("53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79")
solution, stats = solve(board)
print(solution)
print(stats["guesses"])
```

## License

This project is released under the MIT license. Use it, learn from it, fork it.
