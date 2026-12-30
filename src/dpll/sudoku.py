"""Sudoku as SAT: 729 variables x(r, c, v), one per (row, column, value)."""

from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

from dpll.solver import Assignment, ChooseVariable, Formula, Result, Status, solve

Grid = list[list[int]]  # 9x9, 0 means empty
DIGITS = range(1, 10)


def var(row: int, col: int, value: int) -> int:
    """Variable for "cell (row, col) holds value"; all arguments are 1-based."""
    return 81 * (row - 1) + 9 * (col - 1) + value


def _at_most_one(literals: list[int]) -> Formula:
    """Pairwise encoding: no two of the literals are true."""
    return [[-a, -b] for a, b in combinations(literals, 2)]


def _groups() -> list[list[tuple[int, int]]]:
    """The 27 houses (rows, columns, boxes) as lists of (row, col) cells."""
    rows = [[(r, c) for c in DIGITS] for r in DIGITS]
    cols = [[(r, c) for r in DIGITS] for c in DIGITS]
    boxes = [
        [(br + dr, bc + dc) for dr in range(3) for dc in range(3)]
        for br in (1, 4, 7)
        for bc in (1, 4, 7)
    ]
    return rows + cols + boxes


def rules(redundant: bool = True) -> Formula:
    """Clauses every Sudoku must satisfy.

    Each cell has at least one and at most one value; each row, column and box
    has each value at most once. With `redundant=True` (default) the implied
    "each house has each value at least once" clauses are added as well: they
    change no solution but let unit propagation find hidden singles, which cuts
    the search on hard puzzles by orders of magnitude.
    """
    clauses: Formula = []
    for r in DIGITS:
        for c in DIGITS:
            cell = [var(r, c, v) for v in DIGITS]
            clauses.append(cell)
            clauses.extend(_at_most_one(cell))
    for house in _groups():
        for v in DIGITS:
            literals = [var(r, c, v) for r, c in house]
            clauses.extend(_at_most_one(literals))
            if redundant:
                clauses.append(literals)
    return clauses


def encode(grid: Grid, redundant: bool = True) -> Formula:
    """Rules plus one unit clause per clue."""
    clauses = rules(redundant)
    for r in DIGITS:
        for c in DIGITS:
            value = grid[r - 1][c - 1]
            if value:
                clauses.append([var(r, c, value)])
    return clauses


def decode(assignment: Assignment) -> Grid:
    """Grid from a satisfying assignment; cells with no true value stay 0."""
    grid: Grid = [[0] * 9 for _ in DIGITS]
    for r in DIGITS:
        for c in DIGITS:
            for v in DIGITS:
                if assignment.get(var(r, c, v), False):
                    grid[r - 1][c - 1] = v
    return grid


def parse_grid(text: str) -> Grid:
    """Parse 81 characters (digits, '.' or '0' for empty); whitespace is ignored."""
    cells = [ch for ch in text if not ch.isspace()]
    if len(cells) != 81:
        raise ValueError(f"expected 81 cells, got {len(cells)}")
    grid: Grid = []
    for r in range(9):
        row = []
        for ch in cells[9 * r : 9 * r + 9]:
            if ch == ".":
                ch = "0"
            if ch not in "0123456789":
                raise ValueError(f"invalid cell character {ch!r}")
            row.append(int(ch))
        grid.append(row)
    return grid


def format_grid(grid: Grid) -> str:
    """Nine lines of nine digits, '.' for empty cells."""
    return "\n".join("".join(str(v) if v else "." for v in row) for row in grid)


def is_valid_solution(grid: Grid, puzzle: Grid | None = None) -> bool:
    """Check the Sudoku rules directly (independent of the SAT encoding).

    Every row, column and 3x3 box must be a permutation of 1..9, and if `puzzle`
    is given every clue must be preserved.
    """
    full = set(DIGITS)
    rows = [set(row) for row in grid]
    cols = [{grid[r][c] for r in range(9)} for c in range(9)]
    boxes = [
        {grid[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)}
        for br in (0, 3, 6)
        for bc in (0, 3, 6)
    ]
    if any(group != full for group in rows + cols + boxes):
        return False
    if puzzle is not None:
        return all(
            puzzle[r][c] in (0, grid[r][c]) for r in range(9) for c in range(9)
        )
    return True


def fewest_options(clauses: Formula) -> int:
    """Smallest variable in the shortest all-positive clauses of an `encode` formula.

    Such a clause lists the values left for a cell, or the cells left for a value
    in a house, so this branches where the fewest options remain.
    """
    options = [clause for clause in clauses if all(literal > 0 for literal in clause)]
    return min((len(clause), min(clause)) for clause in options)[1]


def solve_sudoku(grid: Grid, choose_variable: ChooseVariable = fewest_options) -> tuple[Result, Grid | None]:
    """Solve a puzzle; returns the solver result and the decoded grid (None unless SAT)."""
    result = solve(encode(grid), choose_variable)
    if result.status is not Status.SAT:
        return result, None
    return result, decode(result.assignment)


def main(argv: list[str] | None = None) -> int:
    """`python -m dpll.sudoku PUZZLE`: PUZZLE is 81 characters ('.' or '0' = empty) or a file path."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: python -m dpll.sudoku PUZZLE_OR_FILE", file=sys.stderr)
        return 2
    text = Path(args[0]).read_text() if Path(args[0]).is_file() else args[0]
    grid = parse_grid(text)
    result, solved = solve_sudoku(grid)
    stats = result.stats
    print(f"c decisions={stats.decisions} propagations={stats.propagations} seconds={stats.seconds:.3f}")
    if solved is None:
        print("s UNSATISFIABLE")
        return 20
    if not is_valid_solution(solved, grid):
        raise RuntimeError("decoded grid violates the Sudoku rules")
    print("s SATISFIABLE")
    print(format_grid(solved))
    return 10


if __name__ == "__main__":
    raise SystemExit(main())
