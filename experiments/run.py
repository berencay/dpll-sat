"""Run the branching-heuristic experiment on random 3-SAT and write one CSV row per solver run.

Example (pilot):
    python experiments/run.py --n 50 --formulas 20 --formula-seed 100000 \
        --random-seeds 1 2 3 4 5 --max-decisions 100000 --out results/pilot_n50.csv

The deterministic heuristics (jeroslow_wang, most_frequent) run once per
formula; the random heuristic runs once per seed in --random-seeds. Every SAT
model is checked with the independent verify(). A JSON sidecar records the
arguments, git commit and platform so the run can be reproduced.
"""

from __future__ import annotations

import argparse
import csv
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dpll.generator import random_ksat  # noqa: E402
from dpll.heuristics import get_heuristic  # noqa: E402
from dpll.solver import Status, solve  # noqa: E402
from dpll.verify import verify  # noqa: E402

FIELDS = [
    "formula_id", "formula_seed", "n", "m", "heuristic", "run_seed",
    "status", "decisions", "propagations", "conflicts", "seconds", "verified",
]
DETERMINISTIC = ("jeroslow_wang", "most_frequent")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--n", type=int, required=True, help="number of variables")
    parser.add_argument("--ratio", type=float, default=4.26, help="clauses per variable (m = round(ratio * n))")
    parser.add_argument("--formulas", type=int, required=True, help="number of formulas")
    parser.add_argument("--formula-seed", type=int, required=True, help="seed of formula 0; formula i uses seed + i")
    parser.add_argument("--random-seeds", type=int, nargs="+", required=True, help="seeds for the random heuristic")
    parser.add_argument("--max-decisions", type=int, required=True, help="decision cap per run (status LIMIT)")
    parser.add_argument("--out", type=Path, required=True, help="CSV output path")
    return parser.parse_args(argv)


def git_commit() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def run_one(clauses, heuristic_name: str, run_seed: int | None, max_decisions: int) -> dict:
    heuristic = get_heuristic(heuristic_name, run_seed if run_seed is not None else 0)
    result = solve(clauses, heuristic, max_decisions=max_decisions)
    verified = verify(clauses, result.assignment) if result.status is Status.SAT else ""
    if result.status is Status.SAT and not verified:
        raise RuntimeError(f"model failed verification: {heuristic_name} seed={run_seed}")
    return {
        "heuristic": heuristic_name,
        "run_seed": "" if run_seed is None else run_seed,
        "status": result.status.value,
        "decisions": result.stats.decisions,
        "propagations": result.stats.propagations,
        "conflicts": result.stats.conflicts,
        "seconds": f"{result.stats.seconds:.6f}",
        "verified": verified,
    }


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    m = round(args.ratio * args.n)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    with args.out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for i in range(args.formulas):
            formula_seed = args.formula_seed + i
            clauses = random_ksat(args.n, m, 3, formula_seed)
            base = {"formula_id": i, "formula_seed": formula_seed, "n": args.n, "m": m}
            runs = [(name, None) for name in DETERMINISTIC]
            runs += [("random", seed) for seed in args.random_seeds]
            for name, seed in runs:
                writer.writerow({**base, **run_one(clauses, name, seed, args.max_decisions)})
            handle.flush()
            print(f"formula {i + 1}/{args.formulas} done ({time.time() - started:.0f}s)", file=sys.stderr, flush=True)
    meta = {
        "args": {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(args).items()},
        "m": m,
        "git_commit": git_commit(),
        "python": sys.version,
        "platform": platform.platform(),
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
        "wall_seconds": round(time.time() - started, 1),
    }
    args.out.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main()
