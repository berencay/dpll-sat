"""Reader for the DIMACS CNF format."""

from __future__ import annotations

from pathlib import Path

from dpll.solver import Formula


def parse_dimacs(text: str) -> tuple[int, Formula]:
    """Parse DIMACS CNF text into (num_vars, clauses).

    Comment lines start with 'c'. The header 'p cnf <vars> <clauses>' must come
    before the clauses; each clause is a list of literals ended by 0 and may span
    lines. A line starting with '%' (SATLIB convention) ends the input. Raises
    ValueError on a missing header, out-of-range literals, an unterminated
    clause or a clause count that disagrees with the header.
    """
    num_vars = num_clauses = None
    clauses: Formula = []
    current: list[int] = []
    for line_no, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if line.startswith("%"):
            break
        if not line or line.startswith("c"):
            continue
        if line.startswith("p"):
            if num_vars is not None:
                raise ValueError(f"line {line_no}: duplicate header")
            num_vars, num_clauses = _parse_header(line, line_no)
            continue
        if num_vars is None:
            raise ValueError(f"line {line_no}: clause before 'p cnf' header")
        for token in line.split():
            literal = _parse_literal(token, num_vars, line_no)
            if literal == 0:
                clauses.append(current)
                current = []
            else:
                current.append(literal)
    if current:
        raise ValueError("last clause is not terminated by 0")
    if num_vars is None or num_clauses is None:
        raise ValueError("missing 'p cnf' header")
    if len(clauses) != num_clauses:
        raise ValueError(f"header announces {num_clauses} clauses, found {len(clauses)}")
    return num_vars, clauses


def _parse_header(line: str, line_no: int) -> tuple[int, int]:
    parts = line.split()
    if len(parts) != 4 or parts[0] != "p" or parts[1] != "cnf":
        raise ValueError(f"line {line_no}: malformed header {line!r}")
    try:
        num_vars, num_clauses = int(parts[2]), int(parts[3])
    except ValueError as error:
        raise ValueError(f"line {line_no}: malformed header {line!r}") from error
    if num_vars < 0 or num_clauses < 0:
        raise ValueError(f"line {line_no}: negative counts in header")
    return num_vars, num_clauses


def _parse_literal(token: str, num_vars: int, line_no: int) -> int:
    try:
        literal = int(token)
    except ValueError as error:
        raise ValueError(f"line {line_no}: {token!r} is not an integer") from error
    if abs(literal) > num_vars:
        raise ValueError(f"line {line_no}: variable {abs(literal)} exceeds {num_vars}")
    return literal


def read_dimacs(path: str | Path) -> tuple[int, Formula]:
    """Read a DIMACS CNF file; see `parse_dimacs`."""
    return parse_dimacs(Path(path).read_text(encoding="utf-8"))


def to_dimacs(num_vars: int, clauses: Formula) -> str:
    """Serialize a formula as DIMACS CNF text."""
    lines = [f"p cnf {num_vars} {len(clauses)}"]
    lines.extend(" ".join(str(literal) for literal in clause) + " 0" for clause in clauses)
    return "\n".join(lines) + "\n"
