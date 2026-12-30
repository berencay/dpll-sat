"""Knights and knaves puzzles as SAT.

Person i is variable i: true = knight (always tells the truth), false = knave
(always lies). Hence a speaker is a knight if and only if the statement is true.
"""

from __future__ import annotations

from collections.abc import Callable
from itertools import product

from dpll.heuristics import jeroslow_wang
from dpll.solver import Assignment, ChooseVariable, Formula, Result, solve

Statement = Callable[[Assignment], bool]
Puzzle = tuple[int, list[tuple[int, Statement]]]  # number of people, (speaker, statement) pairs

A, B, C = 1, 2, 3

# A: "B is a knave."  B: "We are both knights."
TWO_PEOPLE: Puzzle = (2, [(A, lambda p: not p[B]), (B, lambda p: p[A] and p[B])])

# A: "All three of us are knaves."  B: "Exactly one of us is a knight."  C is silent.
THREE_PEOPLE: Puzzle = (3, [
    (A, lambda p: not (p[A] or p[B] or p[C])),
    (B, lambda p: [p[A], p[B], p[C]].count(True) == 1),
])

# A: "I am a knave."  Neither a knight nor a knave can say this.
PARADOX: Puzzle = (1, [(A, lambda p: not p[A])])


def says(speaker: int, statement: Statement, people: int) -> Formula:
    """Clauses for "speaker is a knight iff statement is true".

    Goes through all 2^people truth assignments and forbids each one that breaks
    the rule with one clause, so it is only meant for a few people.
    """
    clauses: Formula = []
    for values in product((True, False), repeat=people):
        world = dict(enumerate(values, start=1))
        if world[speaker] != statement(world):
            clauses.append([-person if is_knight else person for person, is_knight in world.items()])
    return clauses


def encode(puzzle: Puzzle) -> Formula:
    """Clauses of all statements in the puzzle."""
    people, statements = puzzle
    return [clause for speaker, statement in statements for clause in says(speaker, statement, people)]


def solve_puzzle(puzzle: Puzzle, choose_variable: ChooseVariable = jeroslow_wang) -> Result:
    """Solve a puzzle; a person missing from a SAT assignment can be either type."""
    return solve(encode(puzzle), choose_variable)
