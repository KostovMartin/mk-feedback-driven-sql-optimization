# SPDX-License-Identifier: GPL-3.0-or-later
"""A2 — Relation-count split of the explicit-join confirmations (review item R5).

Read the query snapshot or the archived normalized SQL for the same template fingerprint.

The explicit-join confirmations are the candidates with source_detail
`rule:implicit_to_explicit_join` that were promoted in both the search and held-out phases.
JOB queries are flat implicit joins (`FROM a AS x, b AS y, ... WHERE ...`), so the number of
base relations joined is the count of comma-separated table references in the FROM clause.
Classify each as > 8 (above join_collapse_limit = 8) vs <= 8.

Usage: python a2_relation_split.py [RUN_DIR]
"""

from __future__ import annotations

import re

from recorded_run import PROFILE, RunPath, open_run, read_rows

COLLAPSE_LIMIT = PROFILE["analysis"]["join_collapse_limit"]


def _confirmed_explicit_join_queries(run_dir: RunPath) -> dict[str, str]:
    phases: dict[tuple[str, str, str], set[str]] = {}
    for row in read_rows(run_dir, "controlled_template_summary.csv"):
        if row["candidate_source_detail"] != "rule:implicit_to_explicit_join":
            continue
        if row["promotion_status"] == "promoted" or row["decision_type"] == "promote":
            key = row["query_file"], row["template_fingerprint"], row["candidate_id"]
            phases.setdefault(key, set()).add(row["benchmark_phase"])
    return {
        name: fingerprint
        for (name, fingerprint, _), observed in phases.items()
        if {"search", "held_out"} <= observed
    }


def _count_base_relations(sql: str) -> int:
    # Isolate the top-level FROM ... WHERE span (JOB queries are single-block, no FROM-subqueries).
    m = re.search(r"\bfrom\b(.*?)\bwhere\b", sql, re.IGNORECASE | re.DOTALL)
    if not m:
        raise ValueError("no FROM..WHERE span")
    from_clause = m.group(1)
    parts = [p.strip() for p in from_clause.split(",") if p.strip()]
    return len(parts)


def main(run_dir: RunPath) -> None:
    qdir = run_dir / "workload-snapshot" / "queries"
    queries = _confirmed_explicit_join_queries(run_dir)
    templates = {}
    if not qdir.is_dir():
        templates = {
            r["template_fingerprint"]: r["normalized_sql"]
            for r in read_rows(run_dir, "query_templates.csv")
        }
    above = 0
    print(f"run: {run_dir.name.removesuffix('-raw-run-data.zip')}")
    print(
        f"explicit-join confirmations (promoted in search AND held-out): {len(queries)}"
    )
    print(f"{'query':10} base_relations  >{COLLAPSE_LIMIT}?")
    for q in sorted(queries, key=lambda x: (len(x), x)):
        sql = (
            templates[queries[q]]
            if templates
            else (qdir / q).read_text(encoding="utf-8")
        )
        n = _count_base_relations(sql)
        is_above = n > COLLAPSE_LIMIT
        above += is_above
        print(f"{q:10} {n:>13}  {'yes' if is_above else 'no'}")
    print(
        f"\n{above} of {len(queries)} explicit-join confirmations join more than "
        f"{COLLAPSE_LIMIT} base relations."
    )


if __name__ == "__main__":
    with open_run("job_imdb_mixed") as run:
        main(run)
