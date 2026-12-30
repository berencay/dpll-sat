"""Statistics helpers of the experiment analysis, on hand-checkable inputs."""

import pytest

from experiments.analyze import HEURISTICS, comparisons, holm, per_formula


def row(formula_id, heuristic, status, decisions):
    return {"formula_id": formula_id, "heuristic": heuristic, "status": status,
            "decisions": decisions, "seconds": 0.0}


def test_holm_matches_hand_calculation():
    # sorted: 0.01*3 = 0.03, 0.03*2 = 0.06, 0.04*1 = 0.04 -> raised to 0.06
    assert holm([0.04, 0.01, 0.03]) == pytest.approx([0.06, 0.03, 0.06])


def test_identical_decisions_are_not_significant():
    same = {h: {i: 5.0 for i in range(10)} for h in HEURISTICS}
    results = comparisons(same, list(range(10)))
    assert [r["p_holm"] for r in results] == [1.0, 1.0, 1.0]
    assert not any(r["significant"] for r in results)


def test_no_formulas_gives_no_comparisons():
    assert comparisons({h: {} for h in HEURISTICS}, []) == []


def test_random_runs_are_averaged_and_limits_listed():
    rows = [
        row(0, "jeroslow_wang", "SAT", 2), row(0, "most_frequent", "SAT", 4),
        row(0, "random", "SAT", 10), row(0, "random", "LIMIT", 20),
        row(1, "jeroslow_wang", "LIMIT", 20), row(1, "most_frequent", "LIMIT", 20),
        row(1, "random", "LIMIT", 20),
    ]
    decisions, _, status, limits = per_formula(rows)
    assert decisions["random"] == {0: 15.0, 1: 20.0}
    assert status == {0: "SAT", 1: "UNKNOWN"}
    assert limits == {"jeroslow_wang": [1], "most_frequent": [1], "random": [0, 1]}


def test_conflicting_answers_raise():
    with pytest.raises(ValueError, match="disagree"):
        per_formula([row(0, "jeroslow_wang", "SAT", 1), row(0, "random", "UNSAT", 1)])
