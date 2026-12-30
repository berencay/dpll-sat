# dpll-sat

A DPLL SAT solver written from scratch in Python, with three branching
heuristics, Sudoku and knights-and-knaves encoders and a pre-registered experiment comparing the
heuristics on random 3-SAT. No external dependencies in the solver itself.

## What DPLL does

A CNF formula is a conjunction of clauses, each a disjunction of literals
(`3` means x3, `-3` means not x3). DPLL decides whether some assignment makes
every clause true. It first applies **unit propagation**: a clause with a single
remaining literal forces that literal, and the formula is simplified
accordingly until nothing is forced. If no clause remains the formula is
satisfiable; if an empty clause appears the current branch is contradictory.
Otherwise it **branches**: a heuristic picks a variable, the solver tries True,
and on contradiction **backtracks** to try False. Every branching node counts as
one decision. The procedure is from Davis and Putnam (1960) and Davis, Logemann
and Loveland (1962); see Sources.

## Install

Python 3.11 or newer. The solver needs nothing beyond the standard library; the
pinned `requirements.txt` is for tests and the experiment (pytest, python-sat as
a test oracle, numpy, scipy, matplotlib).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest
```

## Commands

```bash
# Solve a DIMACS CNF file (exit code 10 = SAT, 20 = UNSAT, 0 = decision limit hit)
python -m dpll examples/simple.cnf
python -m dpll examples/pigeonhole_4.cnf --heuristic most_frequent
python -m dpll examples/pigeonhole_4.cnf --heuristic random --seed 3 --max-decisions 10

# Solve a Sudoku given as 81 characters ('.' or '0' = empty) or a file
python -m dpll.sudoku "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
```

From Python:

```python
from dpll import solve, jeroslow_wang, verify

clauses = [[1, 2], [-1, 3], [-3, -2]]
result = solve(clauses, jeroslow_wang, complete=True)
result.status.value        # 'SAT'
result.assignment          # {1: True, 3: True, 2: False}
result.stats.decisions     # 1
verify(clauses, result.assignment)  # True, checked independently of the solver
```

`solve` returns `Status.SAT`, `Status.UNSAT` or `Status.LIMIT` (decision cap
reached; never reported as UNSAT), the assignment (free variables omitted
unless `complete=True`) and statistics: decisions, propagations, conflicts,
seconds.

Heuristics (`dpll.heuristics`) choose only the variable; the solver always tries
True first. Ties go to the smallest variable number.

| name | rule |
|---|---|
| `random` | uniform over the variables still present, seeded |
| `most_frequent` | most occurrences in the remaining clauses, both polarities |
| `jeroslow_wang` | two-sided Jeroslow-Wang: maximise J(x) + J(-x), J(l) = sum over clauses C containing l of 2^-\|C\| |

## Sudoku example

729 variables x(r, c, v) = "cell (r, c) holds v". Clauses: each cell has at
least one and at most one value; each row, column and box has each value at
most once; one unit clause per clue. The redundant "each row, column and box
has each value at least once" clauses are added as well (the *extended
encoding* of Lynce and Ouaknine, 2006): they change no solution but let unit
propagation find hidden singles. Measured on the "AI Escargot" puzzle with the
Jeroslow-Wang heuristic: 7064 decisions with the redundant clauses, not solved
within 10 000 decisions without them.

```
$ python -m dpll.sudoku "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
c decisions=0 propagations=729 seconds=0.284
s SATISFIABLE
534678912
672195348
198342567
859761423
426853791
713924856
961537284
287419635
345286179
```

By default `solve_sudoku` branches with `fewest_options`, which picks a variable
from the shortest all-positive clause, i.e. where the fewest candidates remain.
This Sudoku-specific rule is not part of the experiment below: it was added after
the experiment, once `jeroslow_wang` had done poorly on the two hard puzzles in
this table. It has been compared only on these two, so the numbers are examples,
not evidence about Sudoku in general. Decisions with the redundant clauses:

| puzzle | `fewest_options` | `jeroslow_wang` |
|---|---:|---:|
| AI Escargot | 68 | 7064 |
| Inkala 2012 | 190 | not solved within 20 000 |

The tests solve an easy puzzle, AI Escargot and Arto Inkala's 2012 puzzle, check
every solution against the Sudoku rules directly (not only against the CNF), and
show that two unsolvable puzzles return UNSAT.

## Knights and knaves example

Knights always tell the truth, knaves always lie. With one variable per person,
each statement means "the speaker is a knight iff the statement is true".
A says "B is a knave", B says "we are both knights":

```python
from dpll.knights_knaves import TWO_PEOPLE, encode, solve_puzzle

encode(TWO_PEOPLE)                   # [[-1, -2], [1, 2], [1, -2]]
solve_puzzle(TWO_PEOPLE).assignment  # {1: True, 2: False}: A knight, B knave
```

`dpll.knights_knaves` also has a three-person puzzle and a paradox (A says "I am
a knave"), which is UNSAT. The encoding enumerates all truth assignments, so it
is only meant for a few people.

## Experiment: which heuristic needs fewer decisions on random 3-SAT?

Pre-registered in [PROTOCOL.md](PROTOCOL.md) (git tag `protocol-v1`) before any
main-run formula was generated. Design: 200 uniform random 3-SAT formulas,
n = 75 variables, m = 320 clauses (ratio 4.27, near the satisfiability
threshold), formula seeds 200000-200199. `jeroslow_wang` and `most_frequent`
run once per formula; `random` runs with 5 seeds and its per-formula value is
the mean. Decision cap 100 000. Primary metric: decisions per formula.

Hypothesis H1: Jeroslow-Wang < most_frequent < random.

Result (one run, 1400 solver runs, 105 SAT / 95 UNSAT formulas, no run hit
the decision cap; every SAT model passed independent verification):

| heuristic | median decisions (Q1-Q3), all | SAT | UNSAT | median seconds |
|---|---:|---:|---:|---:|
| Jeroslow-Wang | 84.5 (42.2-121.0) | 46.0 | 117.0 | 0.03 |
| most_frequent | 164.0 (74.8-230.8) | 77.0 | 230.0 | 0.06 |
| random (mean of 5 seeds) | 3964.5 (1590.6-5764.2) | 1672.2 | 5858.4 | 1.09 |

Paired Wilcoxon signed-rank tests on per-formula decisions, Holm-corrected
(alpha = 0.05), with the median per-formula ratio (A+1)/(B+1) and its bootstrap
95% CI:

| A vs B | A fewer / B fewer / ties | p (Holm) | median ratio [95% CI] |
|---|---:|---:|---|
| Jeroslow-Wang vs most_frequent | 190 / 8 / 2 | 3.5e-33 | 0.540 [0.527, 0.564] |
| Jeroslow-Wang vs random | 200 / 0 / 0 | 4.3e-34 | 0.023 [0.020, 0.025] |
| most_frequent vs random | 200 / 0 / 0 | 4.3e-34 | 0.043 [0.038, 0.048] |

All three comparisons are significant in the direction of H1, so H1 is
supported at this size: Jeroslow-Wang used about half the decisions of
most_frequent and about 2% of those of a random choice. The p-values use the
normal approximation, so only their order of magnitude is meaningful.

Exploratory (not in the registered plan): the same tests within the SAT and the
UNSAT formulas give the same ordering; see `results/main_n75/summary.md`.

![Decisions per formula by heuristic, SAT and UNSAT panels, log scale](results/main_n75/figure.png)

Raw data: `results/main_n75.csv` (one row per solver run), `results/main_n75.json`
(arguments, git commit, platform), `results/main_n75/summary.md` and
`summary.json` (every number in the tables above, regenerated by
`python experiments/analyze.py --csv results/main_n75.csv --out-dir results/main_n75`).

## Limitations

- Plain DPLL: no clause learning (CDCL), no watched literals, no restarts.
  Clauses are copied on every assignment, so it is far slower than a real
  solver and only meant for small inputs.
- The experiment covers one size (n = 75) and one distribution (uniform random
  3-SAT at ratio 4.27). The ranking need not hold for other sizes, for
  structured problems or for other solvers. On Inkala's 2012 Sudoku, for
  instance, `jeroslow_wang` and `most_frequent` exceeded 20 000 decisions while
  the random heuristic with seed 0 solved it in 381.
- Timing is a secondary measure: pure Python on a laptop that was also running
  tests and other programs during the experiment. Decision counts are unaffected.
- Sudoku puzzles are read from strings; there is no puzzle generator.

## Sources

Entries marked † were checked only through their abstract or bibliographic record
and later papers that cite them, not the full text.

- † M. Davis, H. Putnam. A Computing Procedure for Quantification Theory.
  *Journal of the ACM* 7(3):201-215, 1960. doi:10.1145/321033.321034
- † M. Davis, G. Logemann, D. Loveland. A Machine Program for Theorem-Proving.
  *Communications of the ACM* 5(7):394-397, 1962. doi:10.1145/368273.368557
- † R. G. Jeroslow, J. Wang. Solving Propositional Satisfiability Problems.
  *Annals of Mathematics and Artificial Intelligence* 1:167-187, 1990.
  doi:10.1007/BF01531077. The rule named after the authors.
- † J. N. Hooker, V. Vinay. Branching Rules for Satisfiability. *Journal of
  Automated Reasoning* 15(3):359-383, 1995. doi:10.1007/BF00881805. Studies
  the Jeroslow-Wang rule and proposes the "simplification hypothesis" used to
  motivate H1.
- M. G. Lagoudakis, M. L. Littman. Learning to Select Branching Rules in the
  DPLL Procedure for Satisfiability. *Electronic Notes in Discrete Mathematics*
  9:344-359, 2001. doi:10.1016/S1571-0653(04)00332-4. Defines JW(l) and the
  variable score Score(x) = score(x) + score(-x) used here.
- † D. Mitchell, B. Selman, H. Levesque. Hard and Easy Distributions of SAT
  Problems. *AAAI-92*, 459-465, 1992. Shows that random formulas are hard for
  the right distribution and parameters.
- † J. M. Crawford, L. D. Auton. Experimental Results on the Crossover Point in
  Random 3-SAT. *Artificial Intelligence* 81:31-57, 1996. Finite-size estimate
  of the threshold, 4.258 n + 58.26 n^(-2/3).
- † S. Mertens, M. Mézard, R. Zecchina. Threshold Values of Random K-SAT from
  the Cavity Method. *Random Structures & Algorithms* 28:340-373, 2006.
  Threshold estimate 4.2667 for 3-SAT.
- I. Lynce, J. Ouaknine. Sudoku as a SAT Problem. *9th International Symposium
  on Artificial Intelligence and Mathematics (AIMATH)*, 2006. Minimal vs
  extended encoding.
- The test oracle for larger formulas is MiniSat 2.2 through
  [python-sat](https://github.com/pysathq/pysat).
