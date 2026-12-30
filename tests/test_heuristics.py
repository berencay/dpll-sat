"""Hand-checkable tests for the branching heuristics."""

import pytest

from dpll.heuristics import get_heuristic, jeroslow_wang, make_random, most_frequent


def test_most_frequent_counts_both_polarities():
    # x2 appears 3 times (2 positive, 1 negative), x1 twice, x3 once
    assert most_frequent([[1, 2], [-2, 3], [-1, 2]]) == 2


def test_most_frequent_tie_goes_to_smallest_variable():
    assert most_frequent([[5, 7], [-7, 5]]) == 5
    assert most_frequent([[9, 4]]) == 4


def test_jeroslow_wang_prefers_short_clauses():
    # x1: two clauses of length 3 -> 2 * 1/8 = 0.25
    # x2: one clause of length 2 -> 1/4 = 0.25, plus one of length 3 -> 0.375
    assert jeroslow_wang([[1, 3, 4], [1, -3, 5], [2, 6], [-2, 7, 8]]) == 2


def test_jeroslow_wang_sums_both_polarities():
    # x1: 1/4 + 1/4 = 0.5 ; x2: 1/4 ; x3: 1/4
    assert jeroslow_wang([[1, 2], [-1, 3]]) == 1


def test_jeroslow_wang_tie_goes_to_smallest_variable():
    assert jeroslow_wang([[3, 2]]) == 2
    assert jeroslow_wang([[7], [4]]) == 4


def test_random_is_reproducible_and_uses_remaining_variables():
    clauses = [[1, 5], [-5, 9]]
    choose_a, choose_b = make_random(42), make_random(42)
    first = [choose_a(clauses) for _ in range(20)]
    second = [choose_b(clauses) for _ in range(20)]
    assert first == second
    assert set(first) <= {1, 5, 9}
    assert len(set(first)) > 1  # really random, not constant


def test_random_differs_across_seeds():
    clauses = [[v, v + 1] for v in range(1, 40)]
    assert [make_random(1)(clauses) for _ in range(10)] != [make_random(2)(clauses) for _ in range(10)]


def test_get_heuristic():
    assert get_heuristic("jeroslow_wang") is jeroslow_wang
    assert get_heuristic("most_frequent") is most_frequent
    assert get_heuristic("random", 3)([[1, 2]]) in {1, 2}
    with pytest.raises(ValueError):
        get_heuristic("unknown")
