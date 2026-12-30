"""Command line interface."""

import subprocess
import sys

import pytest

from dpll.cli import main
from dpll.dimacs import to_dimacs
from tests.pigeonhole import pigeonhole


@pytest.fixture
def sat_file(tmp_path):
    path = tmp_path / "sat.cnf"
    path.write_text(to_dimacs(3, [[1, 2], [-1, 3], [-3, -2]]))
    return path


@pytest.fixture
def unsat_file(tmp_path):
    path = tmp_path / "unsat.cnf"
    path.write_text(to_dimacs(1, [[1], [-1]]))
    return path


def test_cli_sat(sat_file, capsys):
    assert main([str(sat_file)]) == 10
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("c heuristic=jeroslow_wang decisions=")
    assert lines[1] == "s SATISFIABLE"
    assert lines[2].startswith("v ") and lines[2].endswith(" 0")
    assert len(lines[2].split()) == 5  # "v", three literals, "0"


def test_cli_unsat(unsat_file, capsys):
    assert main([str(unsat_file)]) == 20
    assert "s UNSATISFIABLE" in capsys.readouterr().out


def test_cli_heuristic_and_limit(tmp_path, capsys):
    path = tmp_path / "php.cnf"
    path.write_text(to_dimacs(12, pigeonhole(3)))
    assert main([str(path), "--heuristic", "random", "--seed", "5", "--max-decisions", "1"]) == 0
    out = capsys.readouterr().out
    assert "heuristic=random" in out and "s UNKNOWN" in out


def test_module_entry_point(sat_file):
    completed = subprocess.run(
        [sys.executable, "-m", "dpll", str(sat_file)], capture_output=True, text=True, check=False
    )
    assert completed.returncode == 10
    assert "s SATISFIABLE" in completed.stdout
