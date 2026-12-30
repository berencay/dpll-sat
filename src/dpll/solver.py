"""DPLL satisfiability solver for propositional formulas in CNF.

Representation: a literal is a non-zero int (3 means x3 is true, -3 means
x3 is false), a clause is a list of literals, a formula is a list of clauses.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from enum import Enum
from time import perf_counter

Literal = int
Clause = list[Literal]
Formula = list[Clause]
Assignment = dict[int, bool]
ChooseVariable = Callable[[Formula], int]


class Status(Enum):
    """Outcome of a solver run."""

    SAT = "SAT"
    UNSAT = "UNSAT"
    LIMIT = "LIMIT"


@dataclass
class Stats:
    """Search statistics. A decision is one branching node (both values share it)."""

    decisions: int = 0
    propagations: int = 0
    conflicts: int = 0
    seconds: float = 0.0


@dataclass
class Result:
    """Status, (partial) assignment and statistics of a solver run."""

    status: Status
    assignment: Assignment = field(default_factory=dict)
    stats: Stats = field(default_factory=Stats)


def validate(clauses: Iterable[Iterable[object]]) -> Formula:
    """Return a copy of `clauses` as lists of ints; reject anything else."""
    if isinstance(clauses, (str, bytes)):
        raise TypeError("formula must be an iterable of clauses, not a string")
    formula: Formula = []
    for index, clause in enumerate(clauses):
        if isinstance(clause, (str, bytes)) or not isinstance(clause, Iterable):
            raise TypeError(f"clause {index} must be an iterable of literals")
        literals: Clause = []
        for literal in clause:
            if isinstance(literal, bool) or not isinstance(literal, int):
                raise TypeError(f"clause {index}: literal {literal!r} is not an int")
            if literal == 0:
                raise ValueError(f"clause {index}: literal 0 is not allowed")
            literals.append(literal)
        formula.append(literals)
    return formula


def normalize(clauses: Formula) -> Formula:
    """Drop duplicate literals and tautological clauses (containing x and -x)."""
    result: Formula = []
    for clause in clauses:
        seen: set[int] = set()
        unique: Clause = []
        for literal in clause:
            if literal not in seen:
                seen.add(literal)
                unique.append(literal)
        if not any(-literal in seen for literal in unique):
            result.append(unique)
    return result


def variables(clauses: Formula) -> set[int]:
    """All variable numbers appearing in the formula."""
    return {abs(literal) for clause in clauses for literal in clause}


def simplify(clauses: Formula, literal: Literal) -> Formula:
    """Assume `literal` is true: drop satisfied clauses, remove its negation elsewhere.

    The input is not modified; a new list is returned.
    """
    negation = -literal
    result: Formula = []
    for clause in clauses:
        if literal in clause:
            continue
        if negation in clause:
            result.append([other for other in clause if other != negation])
        else:
            result.append(clause)
    return result


def _find_unit(clauses: Formula) -> Literal | None:
    """Return the literal of the first unit clause, or None."""
    for clause in clauses:
        if len(clause) == 1:
            return clause[0]
    return None


def unit_propagate(clauses: Formula, assignment: Assignment) -> tuple[Formula, Assignment, bool]:
    """Propagate unit clauses until none remain or a conflict appears.

    Returns (clauses, assignment, conflict). Inputs are not modified. A conflict
    is an empty clause or a unit clause contradicting the assignment.
    """
    assignment = dict(assignment)
    while True:
        if any(len(clause) == 0 for clause in clauses):
            return clauses, assignment, True
        literal = _find_unit(clauses)
        if literal is None:
            return clauses, assignment, False
        variable, value = abs(literal), literal > 0
        if assignment.get(variable, value) != value:
            return clauses, assignment, True
        assignment[variable] = value
        clauses = simplify(clauses, literal)


def _search(
    formula: Formula, choose_variable: ChooseVariable, max_decisions: int | None, stats: Stats
) -> tuple[Status, Assignment]:
    """Iterative DPLL: propagate, branch on a variable (True first), backtrack."""
    pending: list[tuple[Formula, Assignment, int]] = []  # untried False branches
    clauses, assignment, conflict = unit_propagate(formula, {})
    stats.propagations += len(assignment)
    while True:
        if conflict:
            stats.conflicts += 1
            if not pending:
                return Status.UNSAT, {}
            clauses, assignment, variable = pending.pop()
            clauses, assignment, conflict = _branch(clauses, assignment, variable, False, stats)
        elif not clauses:
            return Status.SAT, assignment
        elif max_decisions is not None and stats.decisions >= max_decisions:
            return Status.LIMIT, {}
        else:
            variable = choose_variable(clauses)
            if variable < 1 or variable in assignment:
                raise ValueError(f"heuristic returned {variable}, not an unassigned variable")
            stats.decisions += 1
            pending.append((clauses, assignment, variable))
            clauses, assignment, conflict = _branch(clauses, assignment, variable, True, stats)


def _branch(
    clauses: Formula, assignment: Assignment, variable: int, value: bool, stats: Stats
) -> tuple[Formula, Assignment, bool]:
    """Set `variable` to `value`, then propagate; count propagated literals."""
    literal = variable if value else -variable
    before = len(assignment) + 1
    assignment = {**assignment, variable: value}
    clauses, assignment, conflict = unit_propagate(simplify(clauses, literal), assignment)
    stats.propagations += len(assignment) - before
    return clauses, assignment, conflict


def solve(
    clauses: Iterable[Iterable[object]],
    choose_variable: ChooseVariable,
    max_decisions: int | None = None,
    complete: bool = False,
) -> Result:
    """Decide satisfiability with DPLL.

    `choose_variable` receives the remaining clauses and returns the variable to
    branch on; True is tried before False. The search stops with LIMIT when it
    needs another decision after `max_decisions` have been used. Variables missing from the
    returned assignment are free; with `complete=True` they are set to False.
    """
    start = perf_counter()
    validated = validate(clauses)
    stats = Stats()
    status, assignment = _search(normalize(validated), choose_variable, max_decisions, stats)
    if status is Status.SAT and complete:
        for variable in variables(validated):
            assignment.setdefault(variable, False)
    stats.seconds = perf_counter() - start
    return Result(status, assignment, stats)
