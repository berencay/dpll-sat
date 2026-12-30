"""DIMACS CNF reader and writer."""

import pytest

from dpll.dimacs import parse_dimacs, read_dimacs, to_dimacs

SAMPLE = """c a comment
p cnf 3 2
1 -3 0
2 3
-1 0
"""


def test_parse_basic():
    assert parse_dimacs(SAMPLE) == (3, [[1, -3], [2, 3, -1]])


def test_parse_handles_empty_lines_and_percent_terminator():
    assert parse_dimacs("p cnf 2 1\n\n1 2 0\n%\n0\n") == (2, [[1, 2]])


def test_parse_errors():
    with pytest.raises(ValueError, match="header"):
        parse_dimacs("1 2 0\n")
    with pytest.raises(ValueError, match="exceeds"):
        parse_dimacs("p cnf 2 1\n1 3 0\n")
    with pytest.raises(ValueError, match="not terminated"):
        parse_dimacs("p cnf 2 1\n1 2\n")
    with pytest.raises(ValueError, match="announces 2"):
        parse_dimacs("p cnf 2 2\n1 2 0\n")
    with pytest.raises(ValueError, match="not an integer"):
        parse_dimacs("p cnf 2 1\n1 x 0\n")
    with pytest.raises(ValueError, match="malformed header"):
        parse_dimacs("p cnf 2\n")


def test_roundtrip(tmp_path):
    clauses = [[1, -2], [3], [-1, -3, 2]]
    path = tmp_path / "f.cnf"
    path.write_text(to_dimacs(3, clauses))
    assert read_dimacs(path) == (3, clauses)


def test_duplicate_header_is_rejected():
    with pytest.raises(ValueError, match="duplicate header"):
        parse_dimacs("p cnf 2 1\np cnf 3 1\n1 2 0\n")
