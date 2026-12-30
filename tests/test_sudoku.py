"""Sudoku encoding and end-to-end solving."""

import pytest

from dpll.heuristics import jeroslow_wang, make_random
from dpll.solver import Status, solve
from dpll.sudoku import (
    decode,
    encode,
    fewest_options,
    format_grid,
    is_valid_solution,
    parse_grid,
    rules,
    solve_sudoku,
    var,
)
from dpll.verify import verify

# Example puzzle from the Wikipedia "Sudoku" article (easy).
EASY = """
53..7....
6..195...
.98....6.
8...6...3
4..8.3..1
7...2...6
.6....28.
...419..5
....8..79
"""
EASY_SOLUTION = """
534678912
672195348
198342567
859761423
426853791
713924856
961537284
287419635
345286179
"""

# "AI Escargot" by Arto Inkala (2006), 23 clues. Solution computed with
# python-sat and checked unique by blocking it and re-solving.
HARD = "1....7.9..3..2...8..96..5....53..9...1..8...26....4...3......1..4......7..7...3.."
HARD_SOLUTION = """
162857493
534129678
789643521
475312986
913586742
628794135
356478219
241935867
897261354
"""

# Arto Inkala's 2012 puzzle, 21 clues, unique solution (same check as above).
# jeroslow_wang and most_frequent exceed 20000 decisions here (measured).
HARDEST = "8..........36......7..9.2...5...7.......457.....1...3...1....68..85...1..9....4.."
HARDEST_SOLUTION = """
812753649
943682175
675491283
154237896
369845721
287169534
521974368
438526917
796318452
"""

# Row 1 holds 1..8, so cell (1,9) must be 9, but column 9 already has a 9 in row 5.
NO_SOLUTION = (
    "12345678."
    "........."
    "........."
    "........."
    "........9"
    "........."
    "........."
    "........."
    "........."
)

# Two 5s in the first row: clues contradict each other directly.
CONTRADICTORY = "55" + "." * 79


def test_var_is_a_bijection_onto_1_to_729():
    numbers = {var(r, c, v) for r in range(1, 10) for c in range(1, 10) for v in range(1, 10)}
    assert numbers == set(range(1, 730))


def test_rules_clause_count():
    # 81 cell at-least-one + 81*36 cell at-most-one + 27 houses * 9 values * 36 pairs
    minimal = rules(redundant=False)
    assert len(minimal) == 81 + 81 * 36 + 27 * 9 * 36
    # plus 27 houses * 9 values "at least once" clauses
    assert len(rules()) == len(minimal) + 27 * 9
    assert all(len(c) in (2, 9) for c in rules())


def test_encode_adds_one_unit_per_clue():
    grid = parse_grid(EASY)
    clues = sum(1 for row in grid for v in row if v)
    assert clues == 30
    units = [c for c in encode(grid) if len(c) == 1]
    assert len(units) == clues
    assert [var(1, 1, 5)] in units


def test_parse_and_format_roundtrip():
    grid = parse_grid(EASY)
    assert format_grid(grid) == EASY.strip()
    with pytest.raises(ValueError):
        parse_grid("123")
    with pytest.raises(ValueError):
        parse_grid("x" * 81)


def test_is_valid_solution_detects_errors():
    solution = parse_grid(EASY_SOLUTION)
    assert is_valid_solution(solution, parse_grid(EASY))
    broken = [row[:] for row in solution]
    broken[0][0], broken[0][1] = broken[0][1], broken[0][0]
    assert not is_valid_solution(broken)  # columns now wrong
    assert not is_valid_solution(solution, parse_grid("1" + "." * 80))  # clue not kept


@pytest.mark.parametrize("puzzle, solution", [(EASY, EASY_SOLUTION), (HARD, HARD_SOLUTION), (HARDEST, HARDEST_SOLUTION)])
def test_solves_known_puzzles(puzzle, solution):
    grid = parse_grid(puzzle)
    result, solved = solve_sudoku(grid)
    assert result.status is Status.SAT
    assert verify(encode(grid), result.assignment)
    assert is_valid_solution(solved, grid)
    assert solved == parse_grid(solution)


def test_fewest_options_picks_from_shortest_positive_clause():
    assert fewest_options([[-1, -2], [1, 2, 3], [9, 5], [6, 7]]) == 5


def test_solves_hard_puzzle_with_jeroslow_wang():
    grid = parse_grid(HARD)
    result, solved = solve_sudoku(grid, jeroslow_wang)
    assert result.status is Status.SAT
    assert solved == parse_grid(HARD_SOLUTION)


def test_solves_hardest_puzzle_with_random_heuristic():
    grid = parse_grid(HARDEST)
    result, solved = solve_sudoku(grid, make_random(0))
    assert result.status is Status.SAT
    assert verify(encode(grid), result.assignment)
    assert is_valid_solution(solved, grid)
    assert solved == parse_grid(HARDEST_SOLUTION)


def test_minimal_encoding_gives_same_solution_on_easy_puzzle():
    grid = parse_grid(EASY)
    result = solve(encode(grid, redundant=False), jeroslow_wang)
    assert result.status is Status.SAT
    assert decode(result.assignment) == parse_grid(EASY_SOLUTION)


@pytest.mark.parametrize("puzzle", [NO_SOLUTION, CONTRADICTORY])
@pytest.mark.parametrize("redundant", [True, False])
def test_unsolvable_puzzle_is_unsat(puzzle, redundant):
    result = solve(encode(parse_grid(puzzle), redundant), jeroslow_wang)
    assert result.status is Status.UNSAT
    assert result.assignment == {}


def test_solve_sudoku_returns_none_grid_when_unsat():
    result, solved = solve_sudoku(parse_grid(CONTRADICTORY))
    assert result.status is Status.UNSAT
    assert solved is None


def test_decode_ignores_false_and_missing_variables():
    assert decode({var(2, 3, 7): True, var(2, 3, 8): False}) [1][2] == 7
    assert decode({})[0][0] == 0
