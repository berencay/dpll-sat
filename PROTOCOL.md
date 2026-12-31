# Experiment protocol (v1)

Pre-registered before any main-experiment formula was generated or solved.
Pilot data used to fix the parameters below are in `results/pilot_*.csv`.

## Question

On uniform random 3-SAT near the satisfiability threshold, which branching
heuristic lets this DPLL solver reach an answer with fewer decisions:
two-sided Jeroslow-Wang, most-frequent variable, or a random variable?

## Hypothesis (directional)

H1: decisions(Jeroslow-Wang) < decisions(most_frequent) < decisions(random),
per formula, in the median.

Rationale from the literature. The Jeroslow-Wang rule weights a clause of
length k by 2^-k, so it prefers variables in short clauses, which are the
clauses that turn into unit clauses soonest; Hooker and Vinay (1995) explain its
success by a "simplification hypothesis": good branching rules are the ones
that simplify the remaining formula the most. Counting occurrences ignores
clause length, so most_frequent should propagate less per decision than
Jeroslow-Wang but still far more than a structure-blind random choice.

## Design

- Generator: `dpll.generator.random_ksat(n, m, k=3, seed)`; each clause has 3
  distinct variables, each negated with probability 1/2 (seeded `random.Random`).
- n = 75 variables, m = round(4.26 * 75) = 320 clauses (ratio 4.267).
- 200 formulas, formula seeds 200000, 200001, ..., 200199.
- Heuristics: `jeroslow_wang` and `most_frequent` run once per formula (they are
  deterministic). `random` runs with seeds 11, 12, 13, 14, 15 and the per-formula
  value is the mean over the five runs. All heuristics pick only the variable;
  the solver always tries True first, so value order is identical.
- Decision cap: 100 000 per run. A run that reaches it returns LIMIT with
  decisions = 100 000.
- Command (one run, no reruns):

      python experiments/run.py --n 75 --formulas 200 --formula-seed 200000 \
          --random-seeds 11 12 13 14 15 --max-decisions 100000 \
          --out results/main_n75.csv
      python experiments/analyze.py --csv results/main_n75.csv --out-dir results/main_n75

## Why these parameters (pilot, separate seeds)

| pilot | formulas | JW median decisions | most_frequent | random | random s/run (median) |
|---|---:|---:|---:|---:|---:|
| n = 50, seeds 100000-100019 | 20 | 23 | 32.5 | 240 | 0.04 |
| n = 75, seeds 110075-110084 | 10 | 81 | 154 | 3160 (max 8114) | 0.87 |
| n = 100, seeds 110100-110102 (aborted) | 3 | 185 | 639 | 34927 (max 88642) | 16.2 |

n = 50 separates the heuristics but decision counts are small and runs take
milliseconds. n = 100 would need several hours for the 1000 random runs. n = 75
gives decision counts in the tens to thousands and a total run time of roughly
20 minutes. The decision cap of 100 000 is more than 12 times the largest pilot
count at n = 75. Pilot SAT fractions were 13/20 and 7/10, consistent with
sampling near the threshold.

## Measures

- Primary: number of decisions (branching nodes) per formula.
- Secondary: wall-clock seconds per formula (same machine, single process).
- Also recorded per run: propagations, conflicts, status, independent
  verification of every SAT model.

## Analysis plan

1. Per heuristic: median, first and third quartile of per-formula decisions,
   for all formulas and separately for SAT and UNSAT formulas (status taken
   from the non-LIMIT runs, which must agree).
2. Paired Wilcoxon signed-rank tests on per-formula decisions for the three
   pairs (JW vs most_frequent, JW vs random, most_frequent vs random),
   two-sided, Holm correction over the three tests, alpha = 0.05. H1 is
   supported for a pair only if the test is significant **and** the direction
   matches H1.
3. Effect size per pair: median over formulas of (decisions_A + 1) /
   (decisions_B + 1) with a percentile bootstrap 95% CI (10 000 resamples,
   `numpy.random.default_rng(0)`). The +1 avoids division by zero when
   propagation alone solves a formula.
4. LIMIT runs: the number per heuristic is reported. Their decision count stays
   at the cap, which under-states the true count and therefore favors the
   capped heuristic; if any LIMIT occurs, the affected formulas are listed.
5. Seconds are summarized like decisions (medians and quartiles) but no test
   is run on them.

Anything not listed here and done after seeing the data is labelled
"exploratory" in the README.

## Deviations

None at the time of registration. Any deviation during or after the run is
recorded here with the reason.

Post-run note (2026-12-30): the main run was executed once, at commit
`3fc6789`, two commits after `protocol-v1`. Those commits added
`requirements.txt`, two example CNF files and a Sudoku command line entry
point; `git diff protocol-v1 3fc6789 -- src/dpll/solver.py
src/dpll/generator.py src/dpll/heuristics.py experiments/run.py` is empty, so
the solver, generator, heuristics and runner were exactly as registered. No
run hit the decision cap.

Correction after code review (same day): the registered plan lists the Wilcoxon
tests only for all formulas. `analyze.py` already contained the same tests
within the SAT and UNSAT subsets at registration, but the plan did not mention
them, so they are labelled exploratory. The review also fixed two cases in
`analyze.py` that did not occur in the main run (undefined p-values, listing of
LIMIT formulas) and added a check of the heuristic's return value to the solver.
No reported result changed. The edited solver reproduced status, decisions,
propagations and conflicts of 450 stored runs exactly: both deterministic
heuristics on all 200 formulas, and all five random seeds on the first 10.

Hash note (2026-12-31): the author email in the git history was corrected after
the experiment, which changed every commit hash but no file and no date. The
recorded commits `3fc6789` (main run) and `4901d7a` (n=75 pilot) are now
`b1229fb` and `45579c0`.
