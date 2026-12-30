"""Uniform random k-SAT generator (fixed clause length, distinct variables per clause)."""

from __future__ import annotations

import random

from dpll.solver import Formula


def random_ksat(num_vars: int, num_clauses: int, k: int, seed: int) -> Formula:
    """`num_clauses` clauses over x1..x`num_vars`, each with `k` distinct variables.

    Each variable in a clause is negated with probability 1/2. Clauses may repeat.
    """
    if k > num_vars:
        raise ValueError("clause length cannot exceed the number of variables")
    if num_vars < 1 or num_clauses < 0 or k < 1:
        raise ValueError("num_vars and k must be positive, num_clauses non-negative")
    rng = random.Random(seed)
    formula: Formula = []
    for _ in range(num_clauses):
        chosen = rng.sample(range(1, num_vars + 1), k)
        formula.append([v if rng.random() < 0.5 else -v for v in chosen])
    return formula
