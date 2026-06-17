# SPDX-License-Identifier: GPL-3.0-or-later
"""A1 — Selection-quality / regret metric for the budget-of-two run (review item R2).

Post-hoc analysis only; consumes the recorded export of
`job-imdb-budget2-20260612-223257`. No database run, no randomness.

For each of the 54 budget-of-two cases (each with two measured candidates):
  feasible(c)  = improved_at_threshold AND statistically_significant AND paired_reward_cv <= 0.3
                 (the run's activation guards; reproduces the 7 recorded promotions exactly)
  budget1(c)   = measured median improvement of the earliest-created candidate, else 0 if it is
                 not feasible (budget-1 measures only the first-admitted candidate)
  oracle(c)    = max measured improvement among the case's feasible candidates, else 0
                 (the budget-2 argmax pick; budget-2 measures both)

Reports mean/median captured improvement, regret (oracle - budget1), the fraction of achievable
improvement budget-1 captures, and the count of cases where budget-1 is strictly suboptimal.

Usage: python a1_regret_metric.py [RUN_DIR]
"""
from __future__ import annotations

import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

DEFAULT_RUN = Path(__file__).resolve().parents[2] / (
    "experiment-runs/job-imdb-evaluation/job-imdb-budget2-20260612-223257"
)
CV_GUARD = 0.3


def _imp(row: dict[str, str]) -> float:
    return float(row["median_improvement_pct"])


def _cv(row: dict[str, str]) -> float:
    try:
        return float(row["paired_reward_cv"])
    except (ValueError, KeyError):
        return float("inf")


def _feasible(row: dict[str, str]) -> bool:
    return (
        row["improved_at_threshold"] == "True"
        and row["statistically_significant"] == "True"
        and _cv(row) <= CV_GUARD
    )


def main(run_dir: Path) -> None:
    created = {
        r["id"]: r["created_at"]
        for r in csv.DictReader(open(run_dir / "candidates.csv", encoding="utf-8-sig"))
    }
    rows = [
        r
        for r in csv.DictReader(
            open(run_dir / "controlled_template_summary.csv", encoding="utf-8-sig")
        )
        if r["benchmark_phase"] == "search"
    ]
    by_tmpl: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in rows:
        by_tmpl[r["template_fingerprint"]].append(r)

    b1_cap: list[float] = []
    oracle: list[float] = []
    regret: list[float] = []
    suboptimal = 0
    different_pick = 0
    for cands in by_tmpl.values():
        ordered = sorted(cands, key=lambda c: created.get(c["candidate_id"], ""))
        earliest = ordered[0]
        b1 = _imp(earliest) if _feasible(earliest) else 0.0
        feasible = [c for c in cands if _feasible(c)]
        orc = max((_imp(c) for c in feasible), default=0.0)
        b1_cap.append(b1)
        oracle.append(orc)
        regret.append(orc - b1)
        if b1 < orc - 1e-9:
            suboptimal += 1
        b2_pick = max(feasible, key=_imp)["candidate_id"] if feasible else None
        b1_pick = earliest["candidate_id"] if _feasible(earliest) else None
        if b2_pick != b1_pick:
            different_pick += 1

    n = len(b1_cap)
    differ = [r for r in regret if r > 1e-9]
    promoted = sum(1 for cs in by_tmpl.values() if any(_feasible(c) for c in cs))
    print(f"run: {run_dir.name}")
    print(f"cases: {n}; templates with >=1 feasible candidate (promotable): {promoted}")
    print(
        f"budget-1 captured improvement: mean {statistics.mean(b1_cap):.3f}% "
        f"median {statistics.median(b1_cap):.3f}%"
    )
    print(
        f"budget-2 captured (oracle):    mean {statistics.mean(oracle):.3f}% "
        f"median {statistics.median(oracle):.3f}%"
    )
    print(
        f"regret (oracle-budget1) over all {n}: mean {statistics.mean(regret):.3f} pp "
        f"median {statistics.median(regret):.3f} pp"
    )
    print(
        f"regret over the {len(differ)} differing cases: mean {statistics.mean(differ):.3f} pp "
        f"median {statistics.median(differ):.3f} pp"
    )
    print(
        f"fraction of achievable improvement captured by budget-1: "
        f"{sum(b1_cap) / sum(oracle) * 100:.1f}%"
    )
    print(f"budget-1 strictly suboptimal in {suboptimal} of {n} cases")
    print(f"budget-1 activates a different candidate than budget-2 in {different_pick} of {n}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_RUN)
