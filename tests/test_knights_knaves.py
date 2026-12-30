"""Knights and knaves puzzles with answers derived by hand."""

import pytest

from dpll.heuristics import HEURISTICS, get_heuristic
from dpll.knights_knaves import PARADOX, THREE_PEOPLE, TWO_PEOPLE, A, B, C, encode, solve_puzzle
from dpll.solver import Status, solve
from dpll.verify import verify

SOLVABLE = [
    (TWO_PEOPLE, {A: True, B: False}),
    (THREE_PEOPLE, {A: False, B: True, C: False}),
]


def test_two_people_clauses_match_hand_derivation():
    # A <-> not B gives [-1, -2] and [1, 2]; B <-> (A and B) gives [1, -2]
    assert {frozenset(clause) for clause in encode(TWO_PEOPLE)} == {
        frozenset({-1, -2}), frozenset({1, 2}), frozenset({1, -2}),
    }


@pytest.mark.parametrize("name", HEURISTICS)
@pytest.mark.parametrize("puzzle, answer", SOLVABLE)
def test_finds_the_known_answer(puzzle, answer, name):
    result = solve_puzzle(puzzle, get_heuristic(name))
    assert result.status is Status.SAT
    assert result.assignment == answer
    assert verify(encode(puzzle), result.assignment)
    # Independent of the clauses: knights tell the truth, knaves lie.
    assert all(result.assignment[speaker] == claim(result.assignment) for speaker, claim in puzzle[1])


@pytest.mark.parametrize("puzzle, answer", SOLVABLE)
def test_answer_is_unique(puzzle, answer):
    forbid_answer = [-person if is_knight else person for person, is_knight in answer.items()]
    assert solve(encode(puzzle) + [forbid_answer], get_heuristic("jeroslow_wang")).status is Status.UNSAT


@pytest.mark.parametrize("name", HEURISTICS)
def test_paradox_is_unsat(name):
    assert solve_puzzle(PARADOX, get_heuristic(name)).status is Status.UNSAT
