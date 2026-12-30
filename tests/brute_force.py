"""Exhaustive satisfiability check for tiny formulas (test oracle)."""

from itertools import product

from dpll.solver import Formula, variables
from dpll.verify import verify


def brute_force_sat(clauses: Formula) -> bool:
    """True iff some total assignment satisfies every clause."""
    names = sorted(variables(clauses))
    for values in product((False, True), repeat=len(names)):
        if verify(clauses, dict(zip(names, values))):
            return True
    return False
