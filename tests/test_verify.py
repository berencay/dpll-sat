"""Tests for the independent model checker."""

from dpll.verify import verify


def test_verify_accepts_model():
    assert verify([[1, -2], [2, 3]], {1: True, 2: False, 3: True})


def test_verify_rejects_falsified_clause():
    assert not verify([[1, -2], [2, 3]], {1: False, 2: True, 3: False})


def test_verify_empty_formula():
    assert verify([], {})


def test_verify_empty_clause_never_satisfied():
    assert not verify([[]], {1: True})


def test_verify_unassigned_variable_does_not_satisfy():
    assert not verify([[1, 2]], {2: False})
    assert verify([[1, 2]], {1: True})


def test_verify_negative_literal():
    assert verify([[-4]], {4: False})
    assert not verify([[-4]], {4: True})
