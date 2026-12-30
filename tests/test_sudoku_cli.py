"""Command line entry point of the Sudoku module."""

from dpll.sudoku import main
from tests.test_sudoku import CONTRADICTORY, EASY, EASY_SOLUTION


def test_sudoku_cli_solves_string(capsys):
    assert main([EASY]) == 10
    out = capsys.readouterr().out
    assert "s SATISFIABLE" in out
    assert out.strip().endswith(EASY_SOLUTION.strip())


def test_sudoku_cli_reads_file(tmp_path, capsys):
    path = tmp_path / "easy.txt"
    path.write_text(EASY)
    assert main([str(path)]) == 10
    assert "s SATISFIABLE" in capsys.readouterr().out


def test_sudoku_cli_unsat(capsys):
    assert main([CONTRADICTORY]) == 20
    assert "s UNSATISFIABLE" in capsys.readouterr().out


def test_sudoku_cli_usage(capsys):
    assert main([]) == 2
    assert "usage" in capsys.readouterr().err
