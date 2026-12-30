"""Command line interface: solve a DIMACS CNF file.

Output follows the SAT competition convention: an 's' status line, a 'v' line
with the model for SAT, and 'c' comment lines with statistics.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from dpll.dimacs import read_dimacs
from dpll.heuristics import HEURISTICS, get_heuristic
from dpll.solver import Status, solve
from dpll.verify import verify

EXIT_CODES = {Status.SAT: 10, Status.UNSAT: 20, Status.LIMIT: 0}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dpll", description="DPLL SAT solver for DIMACS CNF files.")
    parser.add_argument("file", help="path to a DIMACS CNF file")
    parser.add_argument(
        "--heuristic", "-H", choices=sorted(HEURISTICS), default="jeroslow_wang",
        help="branching heuristic (default: jeroslow_wang)",
    )
    parser.add_argument("--seed", type=int, default=0, help="seed for the random heuristic")
    parser.add_argument("--max-decisions", type=int, default=None, help="stop with LIMIT after this many decisions")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    num_vars, clauses = read_dimacs(args.file)
    result = solve(clauses, get_heuristic(args.heuristic, args.seed), args.max_decisions, complete=True)
    stats = result.stats
    print(f"c heuristic={args.heuristic} decisions={stats.decisions} propagations={stats.propagations} "
          f"conflicts={stats.conflicts} seconds={stats.seconds:.4f}")
    if result.status is Status.SAT:
        if not verify(clauses, result.assignment):
            print("c ERROR: model failed independent verification", file=sys.stderr)
            return 1
        print("s SATISFIABLE")
        model = [v if result.assignment.get(v, False) else -v for v in range(1, num_vars + 1)]
        print("v " + " ".join(map(str, model)) + " 0")
    elif result.status is Status.UNSAT:
        print("s UNSATISFIABLE")
    else:
        print("s UNKNOWN")
    return EXIT_CODES[result.status]
