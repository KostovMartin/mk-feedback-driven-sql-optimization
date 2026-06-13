# SPDX-License-Identifier: GPL-3.0-or-later
"""Drift corpus for the controlled drift experiment (IJOCTA publication 02).

Family "c": >= 9 comma-joined relations; the family-C alternate-order rewrite is
plan-locked toward a probe into a purpose-built lineitem index. Family "e": derived-table
scenarios where the family-E column-prune rewrite enables an index-only scan on a
purpose-built covering index. Each family ships one drifted scenario (index dropped
mid-run by the drift script) and one negative control (index kept).
"""
from __future__ import annotations

import json
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

DRIFT_ROOT = "real-world-drift"
QUERY_DIR = f"{DRIFT_ROOT}/queries"
PARAMETER_DIR = f"{DRIFT_ROOT}/parameters"
MANIFEST_C = f"{DRIFT_ROOT}/real-world-drift-corpus-c.json"
MANIFEST_E = f"{DRIFT_ROOT}/real-world-drift-corpus-e.json"
MANIFEST_M = f"{DRIFT_ROOT}/real-world-drift-corpus-m.json"
SEED_FILE = f"{DRIFT_ROOT}/real-world-drift-seed.json"
METADATA_FILE = f"{DRIFT_ROOT}/DRIFT_METADATA.json"
SEARCH_PARAMETER_COUNT = 70
HELD_OUT_PARAMETER_COUNT = 30
REGIONS = ["AFRICA", "AMERICA", "ASIA", "EUROPE", "MIDDLE EAST"]
PART_TYPE_PATTERNS = ["%BRASS", "%STEEL", "%COPPER", "PROMO%", "STANDARD%"]
SHIP_MODES = ["REG AIR", "AIR", "RAIL", "SHIP", "TRUCK", "MAIL", "FOB"]
RETURN_FLAGS = ["A", "N", "R"]

ALTERNATE_ORDER_SELECTOR = "rule:implicit_to_explicit_join_alternate_order"
COLUMN_PRUNE_SELECTOR = "rule:subquery_column_prune"
# Family "m" candidates are seeded directly (not rule/LLM generated): the FILTER rewrite
# of a baseline with three independent scalar subqueries is a real structural win (1 scan
# vs 3) that PostgreSQL does not auto-apply, so it activates on real measured evidence.
# Adding a covering (l_shipmode, l_shipdate, l_extendedprice) index afterwards lets each
# baseline subquery probe selectively and overtake the single-scan rewrite -> a real,
# recorded post-activation regression for the CUSUM loop.
SEEDED_FILTER_SELECTOR = "seeded:rw-drift-filter"

INDEX_DDL = {
    "c": {
        "drift_index": "rw_drift_01_ix",
        "drift_ddl": "CREATE INDEX rw_drift_01_ix ON lineitem (l_partkey)",
        "nc_index": "rw_drift_nc_ix",
        "nc_ddl": "CREATE INDEX rw_drift_nc_ix ON lineitem (l_suppkey)",
    },
    "e": {
        "drift_index": "rw_drift_01_ix",
        "drift_ddl": "CREATE INDEX rw_drift_01_ix ON lineitem (l_shipdate, l_quantity)",
        "nc_index": "rw_drift_nc_ix",
        "nc_ddl": "CREATE INDEX rw_drift_nc_ix ON lineitem (l_shipdate, l_extendedprice)",
    },
    "m": {
        # Add-kind drift: no index at activation; this covering index is ADDED at the
        # induction point so the baseline subqueries become index-only scans and overtake
        # the single-scan FILTER rewrite. The negative control filters l_returnflag, which
        # this index does not cover, so it is left undisturbed.
        "drift_index": "rw_drift_shipmode_ix",
        "drift_ddl": "CREATE INDEX rw_drift_shipmode_ix ON lineitem (l_shipmode, l_shipdate, l_extendedprice)",
        "nc_index": None,
        "nc_ddl": None,
    },
}


@dataclass(frozen=True)
class DriftScenarioSpec:
    scenario_id: str
    title: str
    selector: str
    sql: str
    candidate_sql: str | None = None

    @property
    def file_name(self) -> str:
        return f"{self.scenario_id.lower().replace('-', '_')}.sql"

    @property
    def label(self) -> str:
        return f"real_world_{self.scenario_id.lower().replace('-', '_')}_parameterized"


def write_drift_workload(scale_root: Path, *, scale_factor: str, seed: int = 20260612) -> None:
    query_dir = scale_root / QUERY_DIR
    parameter_dir = scale_root / PARAMETER_DIR
    query_dir.mkdir(parents=True, exist_ok=True)
    parameter_dir.mkdir(parents=True, exist_ok=True)

    rng = random.Random(seed)
    manifests: dict[str, list[dict[str, Any]]] = {"c": [], "e": [], "m": []}
    seed_entries: list[dict[str, Any]] = []

    for family, spec in _drift_scenario_specs():
        (query_dir / spec.file_name).write_text(spec.sql.strip() + "\n", encoding="utf-8", newline="\n")
        stem = spec.scenario_id.lower().replace("-", "_")
        search_file = f"{stem}_search_params.json"
        held_out_file = f"{stem}_held_out_params.json"
        _write_json(parameter_dir / search_file, _parameter_sets(spec.scenario_id, "search", SEARCH_PARAMETER_COUNT, rng))
        _write_json(parameter_dir / held_out_file, _parameter_sets(spec.scenario_id, "held-out", HELD_OUT_PARAMETER_COUNT, rng))
        manifests[family].append(
            {
                "query_file": spec.file_name,
                "parameter_file": search_file,
                "held_out_parameter_file": held_out_file,
                "expected_candidate_source_detail": spec.selector,
                "workload_label": spec.label,
                "workload_description": (
                    f"{spec.scenario_id}: {spec.title}. Drift-experiment scenario over TPC-H data "
                    f"at scale factor {scale_factor}; candidate selected via source detail "
                    f"'{spec.selector}'."
                ),
            }
        )
        if spec.candidate_sql is not None:
            seed_entries.append(
                {
                    "query_file": spec.file_name,
                    "candidate_sql": spec.candidate_sql.strip() + "\n",
                    "source_type": "seeded",
                    "source_detail": spec.selector,
                }
            )

    _write_json(scale_root / MANIFEST_C, manifests["c"])
    _write_json(scale_root / MANIFEST_E, manifests["e"])
    _write_json(scale_root / MANIFEST_M, manifests["m"])
    _write_json(scale_root / SEED_FILE, seed_entries)
    _write_json(
        scale_root / METADATA_FILE,
        {
            "corpus": "custom-real-world-drift",
            "target_engine": "postgresql",
            "base_schema": "TPC-H",
            "scale_factor": scale_factor,
            "seed": seed,
            "search_parameter_sets_per_query": SEARCH_PARAMETER_COUNT,
            "held_out_parameter_sets_per_query": HELD_OUT_PARAMETER_COUNT,
            "index_ddl": INDEX_DDL,
            "note": (
                "Drift scenarios for the post-activation monitoring experiment. Families c/e "
                "pre-create indexes and drop one at the induction point; family m (seeded "
                "FILTER rewrite) starts with no shipmode index and ADDS one at the induction "
                "point so the baseline subqueries overtake the single-scan rewrite. Research "
                "prototype corpus."
            ),
        },
    )


def drift_artifact_paths(scale_root: Path) -> list[Path]:
    files: list[Path] = []
    for _, spec in _drift_scenario_specs():
        stem = spec.scenario_id.lower().replace("-", "_")
        files.append(scale_root / QUERY_DIR / spec.file_name)
        files.append(scale_root / PARAMETER_DIR / f"{stem}_search_params.json")
        files.append(scale_root / PARAMETER_DIR / f"{stem}_held_out_params.json")
    files.extend(
        [
            scale_root / MANIFEST_C,
            scale_root / MANIFEST_E,
            scale_root / MANIFEST_M,
            scale_root / SEED_FILE,
            scale_root / METADATA_FILE,
        ]
    )
    return files


def _write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")


def _parameter_sets(scenario_id: str, phase: str, count: int, rng: random.Random) -> list[dict[str, Any]]:
    sets: list[dict[str, Any]] = []
    for index in range(1, count + 1):
        sets.append(
            {
                "parameter_set_id": f"{scenario_id.lower()}-{phase}-{index:03}",
                "parameters": [
                    {"position": p.position, "type": p.type, "value": p.value}
                    for p in _vary_parameters(scenario_id, rng)
                ],
            }
        )
    return sets


@dataclass(frozen=True)
class _ParameterValue:
    position: str
    type: str
    value: Any


def _p(position: int, type_name: str, value: Any) -> _ParameterValue:
    if isinstance(value, date):
        value = value.isoformat()
    return _ParameterValue(position=f"${position}", type=type_name, value=value)


def _date_window(rng: random.Random, *, days: int) -> tuple[date, date]:
    start = date(rng.randint(1993, 1997), rng.randint(1, 12), rng.randint(1, 28))
    return start, start + timedelta(days=days)


def _vary_parameters(scenario_id: str, rng: random.Random) -> list[_ParameterValue]:
    if scenario_id in ("RW-DRIFT-01C", "RW-DRIFT-NCC"):
        start, end = _date_window(rng, days=rng.choice([7, 14, 21]))
        return [
            _p(1, "text", rng.choice(REGIONS)),
            _p(2, "date", start),
            _p(3, "date", end),
            _p(4, "text", rng.choice(PART_TYPE_PATTERNS)),
        ]
    if scenario_id in ("RW-DRIFT-01E", "RW-DRIFT-NCE"):
        # A uniform ~30-day window is selective enough (~1% of lineitem at SF1) that the
        # planner uses index access, so the column-prune rewrite's index-only scan avoids
        # the baseline's heap fetches -- a genuine, repeatable improvement. The query is
        # only single-digit milliseconds, so the drift run averages several executions per
        # measurement (recorded -BenchmarkIterations) to keep the reward variance under the
        # stability guard. Wider windows flip the planner to a shared scan path (no win);
        # narrower ones add nothing. Fixed span keeps the selected row count uniform.
        start = date(1993, 1, 1) + timedelta(days=rng.randint(0, 1400))
        end = start + timedelta(days=30)
        return [_p(1, "date", start), _p(2, "date", end)]
    if scenario_id == "RW-DRIFT-01M":
        # Three distinct ship modes plus a ~90-day window. The window is wide enough that
        # the baseline's three full-range correlated scans are clearly more work than the
        # rewrite's single FILTER scan (a large, stable structural win that activates), and
        # the ship-mode dimension is the one the induction-point index covers, so once a
        # (l_shipmode, l_shipdate) index is added each baseline subquery probes only its
        # mode's rows and the single-scan rewrite is overtaken -> a real recorded regression.
        first, second, third = rng.sample(SHIP_MODES, 3)
        start, end = _date_window(rng, days=90)
        return [
            _p(1, "text", first),
            _p(2, "text", second),
            _p(3, "text", third),
            _p(4, "date", start),
            _p(5, "date", end),
        ]
    if scenario_id == "RW-DRIFT-NCM":
        # Negative control: identical 3-subquery -> FILTER construction, but it filters on
        # l_returnflag, NOT l_shipmode. The induction-point (l_shipmode, l_shipdate) index is
        # global to lineitem, so a shipmode-filtered control would also speed up and false
        # alarm; filtering a different dimension keeps the control genuinely undrifted, so its
        # structural improvement holds across the horizon and CUSUM must not signal.
        first, second, third = rng.sample(RETURN_FLAGS, 3)
        start, end = _date_window(rng, days=90)
        return [
            _p(1, "text", first),
            _p(2, "text", second),
            _p(3, "text", third),
            _p(4, "date", start),
            _p(5, "date", end),
        ]
    raise ValueError(f"Unsupported drift scenario: {scenario_id}")


def _drift_scenario_specs() -> list[tuple[str, DriftScenarioSpec]]:
    return [
        (
            "c",
            DriftScenarioSpec(
                "RW-DRIFT-01C",
                "eight-relation comma join whose alternate-order rewrite probes lineitem by part key",
                ALTERNATE_ORDER_SELECTOR,
                # Note: the original plan used nation n1/n2 as dual aliases but the
                # _table_aliases helper maps both to 'nation', causing the greedy join
                # chain to consume n2's predicate when joining supplier and leaving n2
                # unresolvable (rule returns None). Adjusted to use a single nation alias
                # (8 TPC-H tables). The alternate-order rule still fires and produces a
                # different join order; the FROM list ends with partsupp ps so the
                # alt-order rewrite starts from ps and probes lineitem via l_partkey.
                """
SELECT
  n.n_name AS customer_nation,
  SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM region r, nation n, customer c, orders o, lineitem l, supplier s, part p, partsupp ps
WHERE c.c_nationkey = n.n_nationkey
  AND n.n_regionkey = r.r_regionkey
  AND o.o_custkey = c.c_custkey
  AND l.l_orderkey = o.o_orderkey
  AND s.s_suppkey = l.l_suppkey
  AND p.p_partkey = l.l_partkey
  AND ps.ps_partkey = p.p_partkey
  AND ps.ps_suppkey = s.s_suppkey
  AND r.r_name = $1::text
  AND o.o_orderdate >= $2::date
  AND o.o_orderdate < $3::date
  AND p.p_type LIKE $4::text
GROUP BY n.n_name;
""",
            ),
        ),
        (
            "c",
            DriftScenarioSpec(
                "RW-DRIFT-NCC",
                "eight-relation comma join whose alternate-order rewrite probes lineitem by supplier key",
                ALTERNATE_ORDER_SELECTOR,
                # Note: same dual-alias issue as RW-DRIFT-01C; adjusted to single nation
                # alias. The FROM list ends with supplier s so the alt-order rewrite
                # starts from s and probes lineitem via l_suppkey.
                """
SELECT
  n.n_name AS customer_nation,
  SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM region r, nation n, customer c, orders o, lineitem l, part p, partsupp ps, supplier s
WHERE ps.ps_suppkey = s.s_suppkey
  AND s.s_suppkey = l.l_suppkey
  AND l.l_orderkey = o.o_orderkey
  AND o.o_custkey = c.c_custkey
  AND c.c_nationkey = n.n_nationkey
  AND n.n_regionkey = r.r_regionkey
  AND p.p_partkey = l.l_partkey
  AND ps.ps_partkey = p.p_partkey
  AND r.r_name = $1::text
  AND o.o_orderdate >= $2::date
  AND o.o_orderdate < $3::date
  AND p.p_type LIKE $4::text
GROUP BY n.n_name;
""",
            ),
        ),
        (
            "e",
            DriftScenarioSpec(
                "RW-DRIFT-01E",
                "derived-table scan whose column-prune rewrite enables an index-only scan over quantity",
                COLUMN_PRUNE_SELECTOR,
                """
SELECT SUM(t.l_quantity) AS total_quantity
FROM (
  SELECT l_quantity, l_extendedprice, l_discount, l_tax, l_comment
  FROM lineitem
  WHERE l_shipdate >= $1::date
    AND l_shipdate < $2::date
) AS t;
""",
            ),
        ),
        (
            "e",
            DriftScenarioSpec(
                "RW-DRIFT-NCE",
                "derived-table scan whose column-prune rewrite enables an index-only scan over revenue",
                COLUMN_PRUNE_SELECTOR,
                """
SELECT SUM(t.l_extendedprice) AS total_revenue
FROM (
  SELECT l_extendedprice, l_quantity, l_discount, l_tax, l_comment
  FROM lineitem
  WHERE l_shipdate >= $1::date
    AND l_shipdate < $2::date
) AS t;
""",
            ),
        ),
        (
            "m",
            DriftScenarioSpec(
                "RW-DRIFT-01M",
                "three independent per-ship-mode revenue subqueries collapsed into one filtered scan",
                SEEDED_FILTER_SELECTOR,
                """
SELECT
  (SELECT SUM(l_extendedprice) FROM lineitem
   WHERE l_shipmode = $1::text AND l_shipdate >= $4::date AND l_shipdate < $5::date) AS mode1_revenue,
  (SELECT SUM(l_extendedprice) FROM lineitem
   WHERE l_shipmode = $2::text AND l_shipdate >= $4::date AND l_shipdate < $5::date) AS mode2_revenue,
  (SELECT SUM(l_extendedprice) FROM lineitem
   WHERE l_shipmode = $3::text AND l_shipdate >= $4::date AND l_shipdate < $5::date) AS mode3_revenue;
""",
                candidate_sql="""
SELECT
  SUM(l_extendedprice) FILTER (WHERE l_shipmode = $1::text) AS mode1_revenue,
  SUM(l_extendedprice) FILTER (WHERE l_shipmode = $2::text) AS mode2_revenue,
  SUM(l_extendedprice) FILTER (WHERE l_shipmode = $3::text) AS mode3_revenue
FROM lineitem
WHERE l_shipdate >= $4::date AND l_shipdate < $5::date;
""",
            ),
        ),
        (
            "m",
            DriftScenarioSpec(
                "RW-DRIFT-NCM",
                "negative control: same filtered-scan rewrite over return flags, untouched by the drift index",
                SEEDED_FILTER_SELECTOR,
                """
SELECT
  (SELECT SUM(l_extendedprice) FROM lineitem
   WHERE l_returnflag = $1::text AND l_shipdate >= $4::date AND l_shipdate < $5::date) AS flag1_revenue,
  (SELECT SUM(l_extendedprice) FROM lineitem
   WHERE l_returnflag = $2::text AND l_shipdate >= $4::date AND l_shipdate < $5::date) AS flag2_revenue,
  (SELECT SUM(l_extendedprice) FROM lineitem
   WHERE l_returnflag = $3::text AND l_shipdate >= $4::date AND l_shipdate < $5::date) AS flag3_revenue;
""",
                candidate_sql="""
SELECT
  SUM(l_extendedprice) FILTER (WHERE l_returnflag = $1::text) AS flag1_revenue,
  SUM(l_extendedprice) FILTER (WHERE l_returnflag = $2::text) AS flag2_revenue,
  SUM(l_extendedprice) FILTER (WHERE l_returnflag = $3::text) AS flag3_revenue
FROM lineitem
WHERE l_shipdate >= $4::date AND l_shipdate < $5::date;
""",
            ),
        ),
    ]
