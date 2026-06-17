# SPDX-License-Identifier: GPL-3.0-or-later
"""A2 — Relation-count split of the explicit-join confirmations (review item R5).

Post-hoc analysis only; consumes the recorded export of `job-imdb-mixed-20260523-101959`
and its workload-snapshot query texts. No database run, no randomness.

The explicit-join confirmations are the candidates with source_detail
`rule:implicit_to_explicit_join` that were promoted in both the search and held-out phases.
JOB queries are flat implicit joins (`FROM a AS x, b AS y, ... WHERE ...`), so the number of
base relations joined is the count of comma-separated table references in the FROM clause.
Classify each as > 8 (above join_collapse_limit = 8) vs <= 8.

Usage: python a2_relation_split.py [RUN_DIR]
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

DEFAULT_RUN = Path(__file__).resolve().parents[2] / (
    "experiment-runs/job-imdb-evaluation/job-imdb-mixed-20260523-101959"
)
COLLAPSE_LIMIT = 8


def _confirmed_explicit_join_queries(run_dir: Path) -> list[str]:
    rows = list(
        csv.DictReader(
            open(run_dir / "controlled_template_summary.csv", encoding="utf-8-sig")
        )
    )
    ej = [r for r in rows if r["candidate_source_detail"] == "rule:implicit_to_explicit_join"]
    promoted = {
        r["query_file"]
        for r in ej
        if r["promotion_status"] == "promoted" or r["decision_type"] == "promote"
    }
    return sorted(promoted, key=lambda q: (len(q), q))


def _count_base_relations(sql: str) -> int:
    # Isolate the top-level FROM ... WHERE span (JOB queries are single-block, no FROM-subqueries).
    m = re.search(r"\bfrom\b(.*?)\bwhere\b", sql, re.IGNORECASE | re.DOTALL)
    if not m:
        raise ValueError("no FROM..WHERE span")
    from_clause = m.group(1)
    parts = [p.strip() for p in from_clause.split(",") if p.strip()]
    return len(parts)


def main(run_dir: Path) -> None:
    qdir = run_dir / "workload-snapshot" / "queries"
    queries = _confirmed_explicit_join_queries(run_dir)
    above = 0
    print(f"run: {run_dir.name}")
    print(f"explicit-join confirmations (promoted in search AND held-out): {len(queries)}")
    print(f"{'query':10} base_relations  >{COLLAPSE_LIMIT}?")
    for q in queries:
        sql = (qdir / q).read_text(encoding="utf-8")
        n = _count_base_relations(sql)
        is_above = n > COLLAPSE_LIMIT
        above += is_above
        print(f"{q:10} {n:>13}  {'yes' if is_above else 'no'}")
    print(
        f"\n{above} of {len(queries)} explicit-join confirmations join more than "
        f"{COLLAPSE_LIMIT} base relations."
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_RUN)
