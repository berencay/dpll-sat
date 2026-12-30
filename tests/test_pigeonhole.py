"""Pigeonhole principle: a classic family of unsatisfiable formulas."""

import pytest

from dpll.heuristics import jeroslow_wang, make_random, most_frequent
from dpll.solver import Status, solve
from tests.brute_force import brute_force_sat
from tests.pigeonhole import pigeonhole


def test_pigeonhole_formula_shape():
    clauses = pigeonhole(2)  # 3 pigeons, 2 holes
    assert len(clauses) == 3 + 2 * 3  # one "some hole" clause per pigeon, 3 pairs per hole
    assert [1, 2] in clauses and [-1, -3] in clauses


def test_pigeonhole_2_is_unsat_by_brute_force():
    assert not brute_force_sat(pigeonhole(2))


@pytest.mark.parametrize("holes", [1, 2, 3, 4, 5])
@pytest.mark.parametrize("heuristic", [jeroslow_wang, most_frequent, make_random(7)])
def test_pigeonhole_is_unsat(holes, heuristic):
    result = solve(pigeonhole(holes), heuristic)
    assert result.status is Status.UNSAT
    assert result.assignment == {}
