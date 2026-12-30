# Summary of `pilot_n50.csv`

n = 50 variables, m = 213 clauses, 20 formulas (13 SAT, 7 UNSAT), 140 solver runs.

LIMIT runs per heuristic: Jeroslow-Wang = 0, most_frequent = 0, random (mean of seeds) = 0.

## Decisions per formula

| heuristic | subset | n | median decisions | Q1 | Q3 |
|---|---|---:|---:|---:|---:|
| Jeroslow-Wang | all | 20 | 23.0 | 17.0 | 38.8 |
| most_frequent | all | 20 | 32.5 | 28.0 | 57.8 |
| random (mean of seeds) | all | 20 | 240.3 | 145.4 | 458.3 |
| Jeroslow-Wang | SAT | 13 | 21.0 | 16.0 | 29.0 |
| most_frequent | SAT | 13 | 29.0 | 23.0 | 39.0 |
| random (mean of seeds) | SAT | 13 | 183.6 | 112.6 | 212.2 |
| Jeroslow-Wang | UNSAT | 7 | 38.0 | 24.0 | 41.5 |
| most_frequent | UNSAT | 7 | 67.0 | 43.5 | 69.0 |
| random (mean of seeds) | UNSAT | 7 | 561.0 | 466.6 | 636.3 |

## Seconds per formula (secondary)

| heuristic | subset | n | median seconds | Q1 | Q3 |
|---|---|---:|---:|---:|---:|
| Jeroslow-Wang | all | 20 | 0.00 | 0.00 | 0.01 |
| most_frequent | all | 20 | 0.01 | 0.00 | 0.01 |
| random (mean of seeds) | all | 20 | 0.04 | 0.02 | 0.08 |
| Jeroslow-Wang | SAT | 13 | 0.00 | 0.00 | 0.01 |
| most_frequent | SAT | 13 | 0.01 | 0.00 | 0.01 |
| random (mean of seeds) | SAT | 13 | 0.03 | 0.02 | 0.03 |
| Jeroslow-Wang | UNSAT | 7 | 0.01 | 0.01 | 0.01 |
| most_frequent | UNSAT | 7 | 0.01 | 0.01 | 0.01 |
| random (mean of seeds) | UNSAT | 7 | 0.09 | 0.08 | 0.10 |

## Paired Wilcoxon signed-rank tests on decisions (all formulas), Holm-corrected, alpha = 0.05

| A vs B | A fewer | B fewer | ties | W | p (raw) | p (Holm) | median (A+1)/(B+1) | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Jeroslow-Wang vs most_frequent | 19 | 0 | 1 | 0 | 1.30e-04 | 1.30e-04 * | 0.747 | [0.669, 0.833] |
| Jeroslow-Wang vs random (mean of seeds) | 20 | 0 | 0 | 0 | 1.91e-06 | 5.72e-06 * | 0.103 | [0.065, 0.145] |
| most_frequent vs random (mean of seeds) | 20 | 0 | 0 | 0 | 1.91e-06 | 5.72e-06 * | 0.143 | [0.100, 0.210] |

## Same tests, SAT formulas only

| A vs B | A fewer | B fewer | ties | W | p (raw) | p (Holm) | median (A+1)/(B+1) | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Jeroslow-Wang vs most_frequent | 12 | 0 | 1 | 0 | 4.88e-04 | 7.32e-04 * | 0.761 | [0.688, 0.833] |
| Jeroslow-Wang vs random (mean of seeds) | 13 | 0 | 0 | 0 | 2.44e-04 | 7.32e-04 * | 0.122 | [0.097, 0.194] |
| most_frequent vs random (mean of seeds) | 13 | 0 | 0 | 0 | 2.44e-04 | 7.32e-04 * | 0.199 | [0.141, 0.272] |

## Same tests, UNSAT formulas only

| A vs B | A fewer | B fewer | ties | W | p (raw) | p (Holm) | median (A+1)/(B+1) | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Jeroslow-Wang vs most_frequent | 7 | 0 | 0 | 0 | 1.56e-02 | 4.69e-02 * | 0.690 | [0.574, 0.843] |
| Jeroslow-Wang vs random (mean of seeds) | 7 | 0 | 0 | 0 | 1.56e-02 | 4.69e-02 * | 0.062 | [0.044, 0.077] |
| most_frequent vs random (mean of seeds) | 7 | 0 | 0 | 0 | 1.56e-02 | 4.69e-02 * | 0.096 | [0.070, 0.138] |

`*` = significant after Holm correction. Ratio < 1 means A used fewer decisions than B.
