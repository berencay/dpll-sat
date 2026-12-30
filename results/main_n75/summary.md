# Summary of `main_n75.csv`

n = 75 variables, m = 320 clauses, 200 formulas (105 SAT, 95 UNSAT, 0 unknown), 1400 solver runs.

LIMIT runs per heuristic: Jeroslow-Wang = 0, most_frequent = 0, random (mean of seeds) = 0. Affected formula ids: none.

## Decisions per formula

| heuristic | subset | n | median decisions | Q1 | Q3 |
|---|---|---:|---:|---:|---:|
| Jeroslow-Wang | all | 200 | 84.5 | 42.2 | 121.0 |
| most_frequent | all | 200 | 164.0 | 74.8 | 230.8 |
| random (mean of seeds) | all | 200 | 3964.5 | 1590.6 | 5764.2 |
| Jeroslow-Wang | SAT | 105 | 46.0 | 26.0 | 72.0 |
| most_frequent | SAT | 105 | 77.0 | 38.0 | 142.0 |
| random (mean of seeds) | SAT | 105 | 1672.2 | 1161.2 | 2585.6 |
| Jeroslow-Wang | UNSAT | 95 | 117.0 | 93.0 | 141.5 |
| most_frequent | UNSAT | 95 | 230.0 | 184.5 | 283.0 |
| random (mean of seeds) | UNSAT | 95 | 5858.4 | 5306.9 | 6538.0 |

## Seconds per formula (secondary)

| heuristic | subset | n | median seconds | Q1 | Q3 |
|---|---|---:|---:|---:|---:|
| Jeroslow-Wang | all | 200 | 0.03 | 0.01 | 0.05 |
| most_frequent | all | 200 | 0.06 | 0.03 | 0.08 |
| random (mean of seeds) | all | 200 | 1.09 | 0.42 | 1.62 |
| Jeroslow-Wang | SAT | 105 | 0.02 | 0.01 | 0.03 |
| most_frequent | SAT | 105 | 0.03 | 0.01 | 0.05 |
| random (mean of seeds) | SAT | 105 | 0.44 | 0.31 | 0.69 |
| Jeroslow-Wang | UNSAT | 95 | 0.05 | 0.04 | 0.05 |
| most_frequent | UNSAT | 95 | 0.08 | 0.07 | 0.10 |
| random (mean of seeds) | UNSAT | 95 | 1.62 | 1.47 | 1.79 |

## Paired Wilcoxon signed-rank tests on decisions (all formulas), Holm-corrected, alpha = 0.05

| A vs B | A fewer | B fewer | ties | W | p (raw) | p (Holm) | median (A+1)/(B+1) | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Jeroslow-Wang vs most_frequent | 190 | 8 | 2 | 162 | 3.54e-33 | 3.54e-33 * | 0.540 | [0.527, 0.564] |
| Jeroslow-Wang vs random (mean of seeds) | 200 | 0 | 0 | 0 | 1.44e-34 | 4.31e-34 * | 0.023 | [0.020, 0.025] |
| most_frequent vs random (mean of seeds) | 200 | 0 | 0 | 0 | 1.44e-34 | 4.31e-34 * | 0.043 | [0.038, 0.048] |

## Exploratory: same tests, SAT formulas only

| A vs B | A fewer | B fewer | ties | W | p (raw) | p (Holm) | median (A+1)/(B+1) | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Jeroslow-Wang vs most_frequent | 95 | 8 | 2 | 158 | 1.14e-16 | 1.14e-16 * | 0.588 | [0.543, 0.667] |
| Jeroslow-Wang vs random (mean of seeds) | 105 | 0 | 0 | 0 | 5.84e-19 | 1.75e-18 * | 0.031 | [0.024, 0.034] |
| most_frequent vs random (mean of seeds) | 105 | 0 | 0 | 0 | 5.84e-19 | 1.75e-18 * | 0.053 | [0.044, 0.065] |

## Exploratory: same tests, UNSAT formulas only

| A vs B | A fewer | B fewer | ties | W | p (raw) | p (Holm) | median (A+1)/(B+1) | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Jeroslow-Wang vs most_frequent | 95 | 0 | 0 | 0 | 2.60e-17 | 7.80e-17 * | 0.524 | [0.496, 0.537] |
| Jeroslow-Wang vs random (mean of seeds) | 95 | 0 | 0 | 0 | 2.60e-17 | 7.80e-17 * | 0.021 | [0.019, 0.022] |
| most_frequent vs random (mean of seeds) | 95 | 0 | 0 | 0 | 2.60e-17 | 7.80e-17 * | 0.038 | [0.035, 0.042] |

`*` = significant after Holm correction. Ratio < 1 means A used fewer decisions than B.
