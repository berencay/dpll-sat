"""Analyze an experiment CSV written by experiments/run.py.

Writes <out-dir>/summary.md (tables), <out-dir>/summary.json (all numbers) and
<out-dir>/figure.png. The analysis follows PROTOCOL.md: per-formula decisions
(random = mean over its seeds), medians and quartiles overall and by SAT/UNSAT,
paired Wilcoxon signed-rank tests for the three heuristic pairs with Holm
correction at alpha = 0.05, and the median per-formula ratio of decisions with a
bootstrap 95% confidence interval. LIMIT runs keep their decision count, which
equals the cap, so they are censored at the cap; affected formulas are listed.
The same tests within the SAT and UNSAT subsets are exploratory.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import matplotlib
import numpy as np
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HEURISTICS = ["jeroslow_wang", "most_frequent", "random"]
LABELS = {"jeroslow_wang": "Jeroslow-Wang", "most_frequent": "most_frequent", "random": "random (mean of seeds)"}
UNKNOWN = "UNKNOWN"  # every run of the formula hit the decision cap
COLORS = {"jeroslow_wang": "#257de0", "most_frequent": "#f47230", "random": "#00b894"}
ALPHA = 0.05
BOOTSTRAP_SAMPLES = 10_000
BOOTSTRAP_SEED = 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args(argv)


def load_rows(path: Path) -> list[dict]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def per_formula(rows: list[dict]) -> tuple[dict[str, dict[int, float]], dict[str, dict[int, float]], dict[int, str], dict[str, list[int]]]:
    """Per-formula decisions and seconds for each heuristic, formula status and formula ids of LIMIT runs.

    The random heuristic's value is the mean over its seeds. A formula on which
    every run hit the cap keeps its place in the data with status UNKNOWN.
    """
    decisions: dict[str, dict[int, list[float]]] = {h: defaultdict(list) for h in HEURISTICS}
    seconds: dict[str, dict[int, list[float]]] = {h: defaultdict(list) for h in HEURISTICS}
    statuses: dict[int, set[str]] = defaultdict(set)
    limits: dict[str, list[int]] = {h: [] for h in HEURISTICS}  # one entry per LIMIT run
    for row in rows:
        fid, h = int(row["formula_id"]), row["heuristic"]
        decisions[h][fid].append(float(row["decisions"]))
        seconds[h][fid].append(float(row["seconds"]))
        found = statuses[fid]
        if row["status"] == "LIMIT":
            limits[h].append(fid)
        else:
            found.add(row["status"])
    status: dict[int, str] = {}
    for fid, found in statuses.items():
        if len(found) > 1:
            raise ValueError(f"formula {fid}: heuristics disagree on status {found}")
        status[fid] = found.pop() if found else UNKNOWN
    return _means(decisions), _means(seconds), status, limits


def _means(values: dict[str, dict[int, list[float]]]) -> dict[str, dict[int, float]]:
    """Average the runs of each heuristic on each formula."""
    return {h: {fid: float(np.mean(runs)) for fid, runs in by_formula.items()} for h, by_formula in values.items()}


def quartiles(values: list[float]) -> dict[str, float]:
    if not values:
        return {"n": 0, "median": float("nan"), "q1": float("nan"), "q3": float("nan")}
    q1, median, q3 = np.percentile(values, [25, 50, 75])
    return {"n": len(values), "median": float(median), "q1": float(q1), "q3": float(q3)}


def descriptives(metric: dict[str, dict[int, float]], status: dict[int, str]) -> dict:
    out: dict = {}
    for subset in ("all", "SAT", "UNSAT"):
        ids = [fid for fid in sorted(status) if subset == "all" or status[fid] == subset]
        out[subset] = {h: quartiles([metric[h][fid] for fid in ids]) for h in HEURISTICS}
    return out


def holm(pvalues: list[float]) -> list[float]:
    """Holm step-down adjusted p-values (monotone, capped at 1)."""
    order = np.argsort(pvalues)
    adjusted = np.empty(len(pvalues))
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, (len(pvalues) - rank) * pvalues[index])
        adjusted[index] = min(running, 1.0)
    return adjusted.tolist()


def median_ratio_ci(a: np.ndarray, b: np.ndarray) -> dict:
    """Median of per-formula (a+1)/(b+1) with a percentile bootstrap 95% CI."""
    ratios = (a + 1.0) / (b + 1.0)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    samples = rng.choice(ratios, size=(BOOTSTRAP_SAMPLES, len(ratios)), replace=True)
    medians = np.median(samples, axis=1)
    low, high = np.percentile(medians, [2.5, 97.5])
    return {"median_ratio": float(np.median(ratios)), "ci_low": float(low), "ci_high": float(high)}


def comparisons(decisions: dict[str, dict[int, float]], ids: list[int]) -> list[dict]:
    """Paired tests for the three heuristic pairs; empty if there are no formulas."""
    if not ids:
        return []
    results = []
    for a, b in combinations(HEURISTICS, 2):
        x = np.array([decisions[a][fid] for fid in ids])
        y = np.array([decisions[b][fid] for fid in ids])
        # Without any non-zero difference the test is undefined; there is no evidence, so p = 1.
        statistic, p_raw = (0.0, 1.0) if np.array_equal(x, y) else stats.wilcoxon(x, y, alternative="two-sided")
        results.append({
            "a": a, "b": b, "n": len(ids),
            "a_fewer": int(np.sum(x < y)), "b_fewer": int(np.sum(y < x)), "ties": int(np.sum(x == y)),
            "statistic": float(statistic), "p_raw": float(p_raw),
            **median_ratio_ci(x, y),
        })
    for row, p_adj in zip(results, holm([r["p_raw"] for r in results])):
        row["p_holm"] = p_adj
        row["significant"] = p_adj < ALPHA
    return results


def fmt(value: float) -> str:
    return f"{value:.1f}" if value >= 10 else f"{value:.2f}"


def descriptive_table(desc: dict, unit: str) -> str:
    lines = [f"| heuristic | subset | n | median {unit} | Q1 | Q3 |", "|---|---|---:|---:|---:|---:|"]
    for subset in ("all", "SAT", "UNSAT"):
        for h in HEURISTICS:
            q = desc[subset][h]
            lines.append(f"| {LABELS[h]} | {subset} | {q['n']} | {fmt(q['median'])} | {fmt(q['q1'])} | {fmt(q['q3'])} |")
    return "\n".join(lines)


def comparison_table(comps: list[dict]) -> str:
    lines = [
        "| A vs B | A fewer | B fewer | ties | W | p (raw) | p (Holm) | median (A+1)/(B+1) | 95% CI |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for c in comps:
        lines.append(
            f"| {LABELS[c['a']]} vs {LABELS[c['b']]} | {c['a_fewer']} | {c['b_fewer']} | {c['ties']} | {c['statistic']:.0f} "
            f"| {c['p_raw']:.2e} | {c['p_holm']:.2e}{' *' if c['significant'] else ''} "
            f"| {c['median_ratio']:.3f} | [{c['ci_low']:.3f}, {c['ci_high']:.3f}] |"
        )
    return "\n".join(lines)


def make_figure(decisions: dict[str, dict[int, float]], status: dict[int, str], path: Path, n: int, m: int) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
    rng = np.random.default_rng(1)
    for ax, subset in zip(axes, ("SAT", "UNSAT")):
        ids = [fid for fid in sorted(status) if status[fid] == subset]
        data = [[decisions[h][fid] + 1 for fid in ids] for h in HEURISTICS]
        ax.boxplot(
            data, widths=0.5, showfliers=False,
            medianprops={"color": "#191919", "linewidth": 1.5},
            boxprops={"color": "#666666"}, whiskerprops={"color": "#666666"}, capprops={"color": "#666666"},
        )
        for i, (h, values) in enumerate(zip(HEURISTICS, data), start=1):
            jitter = rng.uniform(-0.18, 0.18, size=len(values))
            ax.scatter(i + jitter, values, s=9, color=COLORS[h], alpha=0.55, linewidths=0, zorder=3)
        ax.set_yscale("log")
        ax.set_xticks([1, 2, 3], ["Jeroslow-Wang", "most_frequent", "random\n(mean of seeds)"])
        ax.set_title(f"{subset} formulas (n = {len(ids)})", fontsize=11)
        ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("decisions + 1 (log scale)")
    fig.suptitle(f"Decisions per formula, random 3-SAT, {n} variables, {m} clauses", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    rows = load_rows(args.csv)
    decisions, seconds, status, limits = per_formula(rows)
    ids = sorted(status)
    n, m = int(rows[0]["n"]), int(rows[0]["m"])
    counts = {"formulas": len(ids), "SAT": sum(s == "SAT" for s in status.values()),
              "UNSAT": sum(s == "UNSAT" for s in status.values()),
              UNKNOWN: sum(s == UNKNOWN for s in status.values())}
    summary = {
        "csv": str(args.csv), "n": n, "m": m, "counts": counts,
        "limit_runs": {h: len(limits[h]) for h in HEURISTICS},
        "limit_formulas": {h: sorted(set(limits[h])) for h in HEURISTICS},
        "runs": len(rows),
        "decisions": descriptives(decisions, status),
        "seconds": descriptives(seconds, status),
        "comparisons_all": comparisons(decisions, ids),
        "comparisons_SAT": comparisons(decisions, [f for f in ids if status[f] == "SAT"]),
        "comparisons_UNSAT": comparisons(decisions, [f for f in ids if status[f] == "UNSAT"]),
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    make_figure(decisions, status, args.out_dir / "figure.png", n, m)
    text = "\n\n".join([
        f"# Summary of `{args.csv.name}`",
        f"n = {n} variables, m = {m} clauses, {counts['formulas']} formulas "
        f"({counts['SAT']} SAT, {counts['UNSAT']} UNSAT, {counts[UNKNOWN]} unknown), {len(rows)} solver runs.",
        "LIMIT runs per heuristic: " + ", ".join(f"{LABELS[h]} = {len(limits[h])}" for h in HEURISTICS)
        + ". Affected formula ids: " + (", ".join(map(str, sorted({f for h in HEURISTICS for f in limits[h]}))) or "none") + ".",
        "## Decisions per formula\n\n" + descriptive_table(summary["decisions"], "decisions"),
        "## Seconds per formula (secondary)\n\n" + descriptive_table(summary["seconds"], "seconds"),
        "## Paired Wilcoxon signed-rank tests on decisions (all formulas), Holm-corrected, alpha = 0.05\n\n"
        + comparison_table(summary["comparisons_all"]),
        "## Exploratory: same tests, SAT formulas only\n\n" + comparison_table(summary["comparisons_SAT"]),
        "## Exploratory: same tests, UNSAT formulas only\n\n" + comparison_table(summary["comparisons_UNSAT"]),
        "`*` = significant after Holm correction. Ratio < 1 means A used fewer decisions than B.\n",
    ])
    (args.out_dir / "summary.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
