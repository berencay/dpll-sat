"""Branching heuristics. Each one maps the remaining clauses to a variable.

Heuristics only pick the variable; the solver always tries True first, so the
value order is identical across heuristics. Ties go to the smallest variable.
"""

from __future__ import annotations

import random
from collections import defaultdict

from dpll.solver import ChooseVariable, Formula, variables


def _argmax(scores: dict[int, float]) -> int:
    """Variable with the highest score; smallest variable number on ties."""
    return max(sorted(scores), key=scores.__getitem__)


def make_random(seed: int) -> ChooseVariable:
    """Uniformly random variable among those still present, from a seeded generator."""
    rng = random.Random(seed)

    def choose(clauses: Formula) -> int:
        return rng.choice(sorted(variables(clauses)))

    return choose


def most_frequent(clauses: Formula) -> int:
    """Variable with the most literal occurrences in the remaining clauses, either polarity."""
    counts: dict[int, float] = defaultdict(float)
    for clause in clauses:
        for literal in clause:
            counts[abs(literal)] += 1.0
    return _argmax(counts)


def jeroslow_wang(clauses: Formula) -> int:
    """Two-sided Jeroslow-Wang: maximize J(x) + J(-x), J(l) = sum 2^-|C| over C containing l."""
    scores: dict[int, float] = defaultdict(float)
    for clause in clauses:
        weight = 2.0 ** -len(clause)
        for literal in clause:
            scores[abs(literal)] += weight
    return _argmax(scores)


HEURISTICS = ("jeroslow_wang", "most_frequent", "random")


def get_heuristic(name: str, seed: int = 0) -> ChooseVariable:
    """Look up a heuristic by name; `seed` is used only by "random"."""
    if name == "random":
        return make_random(seed)
    if name == "most_frequent":
        return most_frequent
    if name == "jeroslow_wang":
        return jeroslow_wang
    raise ValueError(f"unknown heuristic {name!r}; choose from {HEURISTICS}")
