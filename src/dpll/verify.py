"""Independent model checker; shares no code with the solver."""

from __future__ import annotations

from collections.abc import Iterable, Mapping


def verify(clauses: Iterable[Iterable[int]], assignment: Mapping[int, bool]) -> bool:
    """True iff every clause has a literal made true by `assignment`.

    Unassigned variables satisfy nothing, so a partial assignment only verifies
    if the free variables are irrelevant. The empty formula is satisfied.
    """
    for clause in clauses:
        if not any(_is_true(literal, assignment) for literal in clause):
            return False
    return True


def _is_true(literal: int, assignment: Mapping[int, bool]) -> bool:
    value = assignment.get(abs(literal))
    if value is None:
        return False
    return value if literal > 0 else not value
