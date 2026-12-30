"""Compare the solver with a brute-force oracle (small) and python-sat (larger)."""

import random

import pytest
from pysat.solvers import Solver

from dpll.generator import random_ksat
from dpll.heuristics import jeroslow_wang, make_random, most_frequent
from dpll.solver import Formula, Status, solve
from dpll.verify import verify
from tests.brute_force import brute_force_sat

HEURISTICS = {"random": make_random(0), "most_frequent": most_frequent, "jeroslow_wang": jeroslow_wang}


def messy_formula(rng: random.Random, max_vars: int = 12) -> Formula:
    """Random formula with repeated literals, tautologies and mixed clause lengths."""
    n = rng.randint(1, max_vars)
    m = rng.randint(0, 5 * n)
    clauses: Formula = []
    for _ in range(m):
        length = rng.choice([1, 2, 3, 3, 3, 4])
        clauses.append([rng.choice([-1, 1]) * rng.randint(1, n) for _ in range(length)])
    return clauses


def check_against_oracle(clauses: Formula, expected_sat: bool) -> None:
    """All heuristics must agree with the oracle and return verified models."""
    for name, heuristic in HEURISTICS.items():
        result = solve(clauses, heuristic, complete=True)
        assert result.status is (Status.SAT if expected_sat else Status.UNSAT), name
        if expected_sat:
            assert verify(clauses, result.assignment), name


@pytest.mark.parametrize("seed", range(300))
def test_random_3sat_matches_brute_force(seed):
    rng = random.Random(seed)
    n = rng.randint(3, 12)
    clauses = random_ksat(n, rng.randint(1, 6 * n), 3, seed)
    check_against_oracle(clauses, brute_force_sat(clauses))


@pytest.mark.parametrize("seed", range(300))
def test_messy_formulas_match_brute_force(seed):
    clauses = messy_formula(random.Random(seed))
    check_against_oracle(clauses, brute_force_sat(clauses))


def pysat_is_sat(clauses: Formula) -> bool:
    with Solver(name="m22", bootstrap_with=clauses) as oracle:
        return bool(oracle.solve())


@pytest.mark.parametrize("seed", range(40))
def test_larger_3sat_matches_pysat(seed):
    n = 30 + (seed % 4) * 10  # 30, 40, 50, 60
    clauses = random_ksat(n, round(4.26 * n), 3, 1000 + seed)
    check_against_oracle(clauses, pysat_is_sat(clauses))
