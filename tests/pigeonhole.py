"""Pigeonhole formulas PHP(n): n + 1 pigeons, n holes. Unsatisfiable for every n >= 1."""

from dpll.solver import Formula


def pigeonhole(holes: int) -> Formula:
    """Variable p(i, j) means pigeon i sits in hole j."""
    pigeons = holes + 1

    def p(i: int, j: int) -> int:
        return (i - 1) * holes + j

    clauses: Formula = [[p(i, j) for j in range(1, holes + 1)] for i in range(1, pigeons + 1)]
    for j in range(1, holes + 1):
        for a in range(1, pigeons + 1):
            for b in range(a + 1, pigeons + 1):
                clauses.append([-p(a, j), -p(b, j)])
    return clauses
