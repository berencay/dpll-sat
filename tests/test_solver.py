"""Hand-checkable unit tests for the solver core and its edge cases."""

import pytest

from dpll.heuristics import jeroslow_wang
from dpll.solver import Status, normalize, simplify, solve, unit_propagate, validate, variables
from dpll.verify import verify


def smallest(clauses):
    """Deterministic heuristic for tests: smallest remaining variable."""
    return min(variables(clauses))


# --- validate -----------------------------------------------------------------

def test_validate_copies_input():
    clauses = [[1, -2], (3,)]
    assert validate(clauses) == [[1, -2], [3]]
    assert validate(clauses)[0] is not clauses[0]


@pytest.mark.parametrize("bad", [[[0]], [[1, 0, 2]]])
def test_validate_rejects_literal_zero(bad):
    with pytest.raises(ValueError, match="literal 0"):
        validate(bad)


@pytest.mark.parametrize("bad", [[[1.5]], [["1"]], [[True]], [1, 2], ["ab"], "ab", [None]])
def test_validate_rejects_non_int_literals(bad):
    with pytest.raises(TypeError):
        validate(bad)


def test_solve_rejects_invalid_input():
    with pytest.raises(ValueError):
        solve([[1, 0]], smallest)
    with pytest.raises(TypeError):
        solve([[1, "2"]], smallest)


# --- normalize ------------------------------------------------------------------

def test_normalize_removes_duplicate_literals():
    assert normalize([[1, 1, -2, 1]]) == [[1, -2]]


def test_normalize_drops_tautologies():
    assert normalize([[1, -1], [2, 3, -2], [4]]) == [[4]]


def test_normalize_keeps_empty_clause():
    assert normalize([[]]) == [[]]


# --- simplify -------------------------------------------------------------------

def test_simplify_drops_satisfied_and_shortens_others():
    clauses = [[1, 2], [-1, 3], [2, 3], [-1]]
    assert simplify(clauses, 1) == [[3], [2, 3], []]


def test_simplify_with_negative_literal():
    assert simplify([[1, 2], [-1, 3]], -1) == [[2]]


def test_simplify_does_not_modify_input():
    clauses = [[1, 2], [-1, 3]]
    snapshot = [list(c) for c in clauses]
    simplify(clauses, 1)
    assert clauses == snapshot


def test_simplify_removes_all_copies_of_negation():
    assert simplify([[-1, -1, 2]], 1) == [[2]]


# --- unit_propagate -------------------------------------------------------------

def test_unit_propagate_chain():
    clauses = [[1], [-1, 2], [-2, 3], [3, 4]]
    remaining, assignment, conflict = unit_propagate(clauses, {})
    assert not conflict
    assert assignment == {1: True, 2: True, 3: True}
    assert remaining == []


def test_unit_propagate_detects_conflict():
    clauses = [[1], [-1, 2], [-2], [5, 6]]
    _, assignment, conflict = unit_propagate(clauses, {})
    assert conflict
    assert assignment[1] is True


def test_unit_propagate_empty_clause_is_conflict():
    _, _, conflict = unit_propagate([[1, 2], []], {})
    assert conflict


def test_unit_propagate_stops_without_units():
    clauses = [[1, 2], [-1, 3]]
    remaining, assignment, conflict = unit_propagate(clauses, {4: True})
    assert (remaining, assignment, conflict) == (clauses, {4: True}, False)


def test_unit_propagate_respects_existing_assignment():
    _, _, conflict = unit_propagate([[1]], {1: False})
    assert conflict
    _, assignment, conflict = unit_propagate([[1]], {1: True})
    assert not conflict and assignment == {1: True}


def test_unit_propagate_does_not_modify_inputs():
    clauses, assignment = [[1], [-1, 2]], {}
    unit_propagate(clauses, assignment)
    assert clauses == [[1], [-1, 2]] and assignment == {}


# --- solve: edge cases ----------------------------------------------------------

def test_empty_formula_is_sat():
    result = solve([], smallest)
    assert result.status is Status.SAT
    assert result.assignment == {}
    assert result.stats.decisions == 0


def test_empty_clause_is_unsat():
    assert solve([[]], smallest).status is Status.UNSAT
    assert solve([[1, 2], []], smallest).status is Status.UNSAT


def test_single_unit_clause():
    result = solve([[-3]], smallest)
    assert result.status is Status.SAT
    assert result.assignment == {3: False}
    assert (result.stats.decisions, result.stats.propagations, result.stats.conflicts) == (0, 1, 0)


def test_duplicate_literals_in_clause():
    result = solve([[1, 1], [-1, -1, 2]], smallest)
    assert result.status is Status.SAT
    assert result.assignment == {1: True, 2: True}
    assert result.stats.decisions == 0


def test_tautological_clause_is_ignored():
    result = solve([[1, -1], [2]], smallest)
    assert result.status is Status.SAT
    assert result.assignment == {2: True}


def test_tautology_only_formula_is_sat_with_free_variables():
    result = solve([[1, -1]], smallest, complete=True)
    assert result.status is Status.SAT
    assert result.assignment == {1: False}


def test_small_unsat_formula():
    # x1 or x2; not x1 or x2; x1 or not x2; not x1 or not x2
    clauses = [[1, 2], [-1, 2], [1, -2], [-1, -2]]
    result = solve(clauses, smallest)
    assert result.status is Status.UNSAT
    assert result.assignment == {}
    # branch on x1 (1 decision), both values fail by propagation
    assert result.stats.decisions == 1
    assert result.stats.conflicts == 2


def test_true_is_tried_first():
    result = solve([[1, 2]], smallest)
    assert result.assignment == {1: True}


def test_backtracking_finds_model_in_false_branch():
    # x1=True forces x2 and -x2; only x1=False works.
    clauses = [[-1, 2], [-1, -2], [1, 3]]
    result = solve(clauses, smallest)
    assert result.status is Status.SAT
    assert result.assignment == {1: False, 3: True}
    assert result.stats.decisions == 1
    assert result.stats.conflicts == 1
    assert verify(clauses, result.assignment)


def test_propagations_count_implied_literals():
    # decision x1=True implies x2, then x3: 2 propagations
    result = solve([[1, 4], [-1, 2], [-2, 3]], smallest)
    assert result.assignment == {1: True, 2: True, 3: True}
    assert result.stats.decisions == 1
    assert result.stats.propagations == 2


def test_complete_fills_free_variables_with_false():
    result = solve([[1, 2], [3, -3]], smallest, complete=True)
    assert result.assignment == {1: True, 2: False, 3: False}


def test_partial_assignment_leaves_free_variables_out():
    result = solve([[1, 2]], smallest)
    assert 2 not in result.assignment


def test_decision_limit_returns_limit_not_unsat():
    # Pigeonhole 4 pigeons / 3 holes needs many decisions; cap at 1.
    from tests.pigeonhole import pigeonhole

    result = solve(pigeonhole(3), jeroslow_wang, max_decisions=1)
    assert result.status is Status.LIMIT
    assert result.assignment == {}
    assert result.stats.decisions == 1


def test_limit_zero_still_solves_by_propagation_alone():
    result = solve([[1], [-1, 2]], smallest, max_decisions=0)
    assert result.status is Status.SAT


def test_stats_time_is_recorded():
    assert solve([[1]], smallest).stats.seconds >= 0.0


@pytest.mark.parametrize("bad_choice", [-1, 0])
def test_invalid_heuristic_choice_raises(bad_choice):
    with pytest.raises(ValueError, match="heuristic returned"):
        solve([[1, 2]], lambda clauses: bad_choice)


def test_heuristic_repeating_a_variable_raises_instead_of_looping():
    with pytest.raises(ValueError, match="heuristic returned"):
        solve([[1, 2]], lambda clauses: 7)
