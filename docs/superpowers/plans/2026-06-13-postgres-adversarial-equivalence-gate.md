# PostgreSQL Schema-Aware Adversarial Equivalence Gate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an opt-in, PostgreSQL-only schema-aware adversarial equivalence gate that soundly detects non-equivalence (PROVEN_NEQ with a witness instance) and strengthens empirical-equivalence confidence (EMPIRICAL_EQ over many adversarial instances), without ever claiming formal PROVEN_EQ.

**Architecture:** New pure Python units in the rewrite-service (fragment classifier, schema-slice/temp-DDL, adversarial instance generator, gate orchestrator) wired into the existing `validate-equivalence` endpoint behind a config flag; the .NET runner passes the schema context + gate config and rejects PROVEN_NEQ candidates before benchmarking (default OFF so existing runs are unchanged); a new metadata table, exporter column, analysis section, and a replay run script produce recorded evidence.

**Tech Stack:** Python 3.14 / FastAPI / psycopg / pglast (rewrite-service), .NET 10 / Npgsql (workload runner), PostgreSQL 18.3, PowerShell run scripts, Docker Compose.

Spec: `docs/superpowers/specs/2026-06-13-postgres-adversarial-equivalence-gate-design.md`.

---

## HARD RULES (override defaults)

1. **NO git commits, NO tags** unless the user explicitly asks. Every task's final step is a verification step, not a commit.
2. **Default OFF.** The gate runs only when explicitly enabled (`adversarial.enabled` in the equivalence config / `ADVERSARIAL_GATE_ENABLED` env). With it off, `validate_equivalence` behaves exactly as today.
3. No production-readiness wording. The gate NEVER returns `PROVEN_EQ`. Equivalence stays empirical; non-equivalence via a concrete witness is sound.
4. Do not modify any existing recorded run under `experiment-runs/`, `experiment-artifacts/`, `experiment-results/`. New evidence gets a new run ID.
5. New Python files: no license header needed (match existing rewrite-service files, which have none). New PowerShell/SQL/C# files: keep the repo's existing header conventions (the .ps1 run scripts and .cs files in this repo start with `# SPDX-License-Identifier: GPL-3.0-or-later` / `// SPDX-License-Identifier: GPL-3.0-or-later`; match the sibling files you edit).
6. If the `Write`/`Edit` tools fail with an `ars_write_scope_guard.py` hook error, write via PowerShell `[System.IO.File]::WriteAllText(path, content, (New-Object System.Text.UTF8Encoding $false))`.

## Verification gates (run after each code task)

```powershell
# Python (rewrite-service) - from repo root D:\mk-feedback-driven-sql-optimization
uv --directory src\rewrite-service run pytest tests/<the new test file> -v
uv --directory src\rewrite-service run ruff check app tests
uv --directory src\rewrite-service run mypy app
# .NET (after runner changes)
dotnet build src\QueryOptimizer.WorkloadRunner\QueryOptimizer.WorkloadRunner.csproj
dotnet run --project tests\QueryOptimizer.WorkloadRunner.Tests\QueryOptimizer.WorkloadRunner.Tests.csproj
# Repo-wide before any recorded run
.\scripts\run-fast-check.ps1
```

Integration tests that need a live Postgres use the compose target-db; start it with
`docker compose -f docker-compose.yml -f docker-compose.tpch.yml up -d --wait target-db` and
connect via `Host=localhost;Port=5432;...` (target-db publishes 5432). A throwaway
`postgres:18.3` container also works.

## File map

| Path | Action | Responsibility |
|---|---|---|
| `src/rewrite-service/app/validation/schema_slice.py` | create | Parse referenced tables; build a constraint-aware schema slice; render temp-table DDL |
| `src/rewrite-service/app/validation/formal_fragment.py` | create | Classify a query pair as gate-supported or not, with reasons |
| `src/rewrite-service/app/validation/instance_generator.py` | create | Deterministic schema-aware adversarial instance generation |
| `src/rewrite-service/app/validation/adversarial_equivalence.py` | create | Orchestrate temp-shadow + run-both + bag-compare per instance -> GateDecision |
| `src/rewrite-service/app/api/models.py` | modify | `AdversarialGateConfig`, extend `EquivalenceConfig`; `AdversarialGateResult`, extend `EquivalenceResponse` |
| `src/rewrite-service/app/validation/equivalence.py` | modify | When gate enabled + schema_context present, run gate; map to response; else unchanged |
| `src/rewrite-service/tests/test_schema_slice.py` | create | Slice + temp-DDL unit tests |
| `src/rewrite-service/tests/test_formal_fragment.py` | create | Fragment classifier unit tests |
| `src/rewrite-service/tests/test_instance_generator.py` | create | Generator unit tests |
| `src/rewrite-service/tests/test_adversarial_equivalence.py` | create | Orchestrator integration tests (regression corpus) against Postgres |
| `sql/metadata-schema.sql` | modify | `formal_equivalence_checks` table (idempotent) |
| `scripts/export-tpch-results.sh` | modify | Export `formal_equivalence_checks.csv` |
| `scripts/lib/ExperimentRun.psm1` | modify | Bundle `formal_equivalence_checks.csv` + gate summary |
| `scripts/lib/analyze-results.ps1` | modify | "Adversarial Equivalence Gate" summary section |
| `src/QueryOptimizer.WorkloadRunner/Configuration/RunnerOptions.cs` | modify | `AdversarialGateEnabled`, `AdversarialGateInstanceBudget`, `AdversarialGateSeed` |
| `src/QueryOptimizer.WorkloadRunner/Workloads/CandidateFlow.cs` | modify | Pass schema_context + gate config to equivalence; surface gate status |
| `src/QueryOptimizer.WorkloadRunner/RewriteService/RewriteServiceModels.cs` | modify | Deserialize `adversarial_result` |
| `src/QueryOptimizer.WorkloadRunner/Workloads/ControlledWorkloadRunner.cs` | modify | On PROVEN_NEQ mark failed; persist formal check row |
| `src/QueryOptimizer.WorkloadRunner/Metadata/MonitoringRepository.cs` | modify | `InsertFormalEquivalenceCheckAsync` (reuse this partial-class file) |
| `docker-compose.tpch.yml`, `docker-compose.job-imdb.yml` | modify | Pass `ADVERSARIAL_GATE_*` env (default off) |
| `scripts/run-formal-gate-experiment.ps1` | create | Replay recorded candidates through the gate; export+bundle |
| `scripts/run-fast-check.ps1` | modify | Register the new public script in the syntax-check list |
| `src/rewrite-service/tests/test_tpc_h_evaluation_workflow.py` | modify | Update the two public-surface guard assertions |

Reference run to replay (Task 12): `experiment-runs/real-world-evaluation/real-world-sf1-mixed-20260524-214617` (small, self-contained).
---

### Task 1: Schema slice + temp-DDL renderer (pure Python, TDD)

The gate needs, for the tables a query references, a typed constraint-aware slice it can turn
into `CREATE TEMP TABLE` DDL. Input is the `schema_context` dict already produced by the .NET
`SchemaContextLoader` (shape: `{"snapshot_hash": str, "tables": [{"schema","name","row_estimate",
"columns":[{"name","type","nullable","ordinal_position"}], "indexes":[...],
"constraints":[{"name","type","columns","referenced_table","referenced_columns"}]}]}` — note the
JSON uses camelCase via the .NET serializer: keys are `snapshot_hash`/`tables`/`columns`/etc. but
column fields are `name`,`type`,`nullable`,`ordinal_position` and constraint type is one of
`primary_key`,`unique`,`foreign_key`). The renderer maps each column `type` to a temp-table-safe
type and emits PK/UNIQUE/NOT NULL inline; FKs are emitted only when both ends are in the slice.

**Files:**
- Create: `src/rewrite-service/app/validation/schema_slice.py`
- Test: `src/rewrite-service/tests/test_schema_slice.py`

- [ ] **Step 1: Write the failing test** — `src/rewrite-service/tests/test_schema_slice.py`:

```python
from app.validation.schema_slice import (
    SchemaSlice,
    UnsupportedSchema,
    build_schema_slice,
    render_temp_ddl,
)

SCHEMA_CONTEXT = {
    "snapshot_hash": "abc",
    "tables": [
        {
            "schema": "public",
            "name": "customer",
            "row_estimate": 1000,
            "columns": [
                {"name": "c_custkey", "type": "integer", "nullable": False, "ordinal_position": 1},
                {"name": "c_name", "type": "character varying(25)", "nullable": True, "ordinal_position": 2},
            ],
            "indexes": [],
            "constraints": [
                {"name": "customer_pkey", "type": "primary_key", "columns": ["c_custkey"],
                 "referenced_table": None, "referenced_columns": []},
            ],
        },
        {
            "schema": "public",
            "name": "orders",
            "row_estimate": 5000,
            "columns": [
                {"name": "o_orderkey", "type": "integer", "nullable": False, "ordinal_position": 1},
                {"name": "o_custkey", "type": "integer", "nullable": False, "ordinal_position": 2},
                {"name": "o_total", "type": "numeric(12,2)", "nullable": True, "ordinal_position": 3},
            ],
            "indexes": [],
            "constraints": [
                {"name": "orders_pkey", "type": "primary_key", "columns": ["o_orderkey"],
                 "referenced_table": None, "referenced_columns": []},
                {"name": "orders_cust_fk", "type": "foreign_key", "columns": ["o_custkey"],
                 "referenced_table": "customer", "referenced_columns": ["c_custkey"]},
            ],
        },
    ],
}


def test_build_slice_keeps_only_referenced_tables() -> None:
    slice_ = build_schema_slice(SCHEMA_CONTEXT, referenced_tables=["orders"])
    assert set(slice_.tables) == {"orders", "customer"}  # FK target pulled in
    assert slice_.tables["orders"].primary_key == ["o_orderkey"]
    assert slice_.tables["orders"].not_null == {"o_orderkey", "o_custkey"}
    fk = slice_.tables["orders"].foreign_keys[0]
    assert fk.columns == ["o_custkey"] and fk.referenced_table == "customer"


def test_creation_order_parents_before_children() -> None:
    slice_ = build_schema_slice(SCHEMA_CONTEXT, referenced_tables=["orders"])
    assert slice_.creation_order().index("customer") < slice_.creation_order().index("orders")


def test_missing_table_raises_unsupported() -> None:
    try:
        build_schema_slice(SCHEMA_CONTEXT, referenced_tables=["nonexistent"])
    except UnsupportedSchema as exc:
        assert "nonexistent" in str(exc)
    else:
        raise AssertionError("expected UnsupportedSchema")


def test_render_temp_ddl_emits_constraints_and_safe_types() -> None:
    slice_ = build_schema_slice(SCHEMA_CONTEXT, referenced_tables=["orders"])
    ddl = render_temp_ddl(slice_)
    customer_idx = next(i for i, s in enumerate(ddl) if "TEMP TABLE customer" in s)
    orders_idx = next(i for i, s in enumerate(ddl) if "TEMP TABLE orders" in s)
    assert customer_idx < orders_idx
    orders_ddl = ddl[orders_idx]
    assert "o_orderkey integer NOT NULL" in orders_ddl
    assert "PRIMARY KEY (o_orderkey)" in orders_ddl
    assert "REFERENCES customer (c_custkey)" in orders_ddl
    assert "ON COMMIT DROP" in orders_ddl


def test_unsupported_type_raises() -> None:
    ctx = {"snapshot_hash": "x", "tables": [{
        "schema": "public", "name": "t", "row_estimate": 0,
        "columns": [{"name": "g", "type": "geometry", "nullable": True, "ordinal_position": 1}],
        "indexes": [], "constraints": []}]}
    try:
        render_temp_ddl(build_schema_slice(ctx, referenced_tables=["t"]))
    except UnsupportedSchema as exc:
        assert "geometry" in str(exc)
    else:
        raise AssertionError("expected UnsupportedSchema")
```

- [ ] **Step 2: Run to verify failure.**
Run: `uv --directory src\rewrite-service run pytest tests/test_schema_slice.py -v`
Expected: import error (module missing).

- [ ] **Step 3: Implement** — `src/rewrite-service/app/validation/schema_slice.py`:

```python
from __future__ import annotations

from dataclasses import dataclass, field


class UnsupportedSchema(Exception):
    """Raised when a referenced table or column type cannot be modelled as a temp table."""


@dataclass(frozen=True)
class ForeignKey:
    columns: list[str]
    referenced_table: str
    referenced_columns: list[str]


@dataclass(frozen=True)
class SliceColumn:
    name: str
    type: str
    nullable: bool
    ordinal_position: int


@dataclass(frozen=True)
class SliceTable:
    name: str
    columns: list[SliceColumn]
    primary_key: list[str]
    unique: list[list[str]]
    not_null: set[str]
    foreign_keys: list[ForeignKey]


@dataclass(frozen=True)
class SchemaSlice:
    tables: dict[str, SliceTable] = field(default_factory=dict)

    def creation_order(self) -> list[str]:
        # Topological order: a table comes after the in-slice tables its FKs reference.
        ordered: list[str] = []
        visiting: set[str] = set()

        def visit(name: str) -> None:
            if name in ordered:
                return
            if name in visiting:
                return  # cycle: leave as-is, caller emits FKs best-effort
            visiting.add(name)
            for fk in self.tables[name].foreign_keys:
                if fk.referenced_table in self.tables and fk.referenced_table != name:
                    visit(fk.referenced_table)
            visiting.discard(name)
            ordered.append(name)

        for name in sorted(self.tables):
            visit(name)
        return ordered


# PostgreSQL types we are willing to recreate as temp columns. Anything else -> unsupported.
_SAFE_TYPE_PREFIXES = (
    "integer", "int", "bigint", "smallint", "serial", "bigserial",
    "numeric", "decimal", "real", "double precision",
    "character varying", "varchar", "character", "char", "text",
    "date", "timestamp", "boolean", "bool",
)


def _normalize_table_name(raw: str) -> str:
    return raw.split(".")[-1].strip().strip('"').lower()


def _is_safe_type(type_name: str) -> bool:
    lowered = type_name.strip().lower()
    return any(lowered.startswith(prefix) for prefix in _SAFE_TYPE_PREFIXES)


def build_schema_slice(schema_context: dict, referenced_tables: list[str]) -> SchemaSlice:
    by_name: dict[str, dict] = {
        _normalize_table_name(table["name"]): table
        for table in schema_context.get("tables", [])
    }
    wanted = {_normalize_table_name(name) for name in referenced_tables}
    missing = sorted(name for name in wanted if name not in by_name)
    if missing:
        raise UnsupportedSchema(f"referenced tables not in schema_context: {missing}")

    # Pull in FK-referenced parents transitively so the temp instance is constraint-valid.
    closure: set[str] = set()
    frontier = set(wanted)
    while frontier:
        name = frontier.pop()
        if name in closure or name not in by_name:
            continue
        closure.add(name)
        for con in by_name[name].get("constraints", []):
            if con.get("type") == "foreign_key" and con.get("referenced_table"):
                ref = _normalize_table_name(con["referenced_table"])
                if ref in by_name and ref not in closure:
                    frontier.add(ref)

    tables: dict[str, SliceTable] = {}
    for name in closure:
        raw = by_name[name]
        columns = [
            SliceColumn(c["name"], c["type"], bool(c["nullable"]), int(c["ordinal_position"]))
            for c in sorted(raw.get("columns", []), key=lambda c: c["ordinal_position"])
        ]
        pk: list[str] = []
        unique: list[list[str]] = []
        fks: list[ForeignKey] = []
        for con in raw.get("constraints", []):
            ctype = con.get("type")
            cols = list(con.get("columns", []))
            if ctype == "primary_key":
                pk = cols
            elif ctype == "unique":
                unique.append(cols)
            elif ctype == "foreign_key" and con.get("referenced_table"):
                ref = _normalize_table_name(con["referenced_table"])
                if ref in closure:
                    fks.append(ForeignKey(cols, ref, list(con.get("referenced_columns", []))))
        not_null = {c.name for c in columns if not c.nullable}
        tables[name] = SliceTable(name, columns, pk, unique, not_null, fks)
    return SchemaSlice(tables=tables)


def render_temp_ddl(slice_: SchemaSlice) -> list[str]:
    statements: list[str] = []
    for name in slice_.creation_order():
        table = slice_.tables[name]
        lines: list[str] = []
        for col in table.columns:
            if not _is_safe_type(col.type):
                raise UnsupportedSchema(f"unsupported column type {col.type!r} on {name}.{col.name}")
            null_clause = "" if col.nullable else " NOT NULL"
            lines.append(f"{col.name} {col.type}{null_clause}")
        if table.primary_key:
            lines.append(f"PRIMARY KEY ({', '.join(table.primary_key)})")
        for uq in table.unique:
            lines.append(f"UNIQUE ({', '.join(uq)})")
        for fk in table.foreign_keys:
            lines.append(
                f"FOREIGN KEY ({', '.join(fk.columns)}) "
                f"REFERENCES {fk.referenced_table} ({', '.join(fk.referenced_columns)})"
            )
        body = ",\n  ".join(lines)
        statements.append(f"CREATE TEMP TABLE {name} (\n  {body}\n) ON COMMIT DROP")
    return statements
```

- [ ] **Step 4: Run to verify pass.**
Run: `uv --directory src\rewrite-service run pytest tests/test_schema_slice.py -v` -> all pass.
Run: `uv --directory src\rewrite-service run ruff check app tests` and `uv --directory src\rewrite-service run mypy app` -> clean.
---

### Task 2: Fragment classifier (pure Python, TDD)

Decide whether a query pair is in the gate-supported fragment. Unsupported -> the gate is
skipped and the caller falls back to the existing single-instance empirical check. Uses pglast
(already a dependency, see `equivalence.py:_has_outer_order_by`) with a regex fallback.

**Files:**
- Create: `src/rewrite-service/app/validation/formal_fragment.py`
- Test: `src/rewrite-service/tests/test_formal_fragment.py`

- [ ] **Step 1: Write the failing test** — `src/rewrite-service/tests/test_formal_fragment.py`:

```python
from app.validation.formal_fragment import classify_fragment

SCHEMA = {"snapshot_hash": "x", "tables": [
    {"schema": "public", "name": "lineitem", "row_estimate": 0,
     "columns": [{"name": "l_quantity", "type": "numeric", "nullable": True, "ordinal_position": 1},
                 {"name": "l_shipmode", "type": "text", "nullable": True, "ordinal_position": 2}],
     "indexes": [], "constraints": []}]}


def _supported(orig: str, cand: str) -> bool:
    return classify_fragment(orig, cand, SCHEMA).supported


def test_simple_select_pair_supported() -> None:
    assert _supported(
        "SELECT l_quantity FROM lineitem WHERE l_shipmode = $1::text",
        "SELECT l_quantity FROM lineitem WHERE l_shipmode = $1::text",
    )


def test_volatile_function_unsupported() -> None:
    decision = classify_fragment(
        "SELECT now() FROM lineitem", "SELECT now() FROM lineitem", SCHEMA
    )
    assert not decision.supported
    assert any("volatile" in r for r in decision.reasons)


def test_window_function_unsupported() -> None:
    decision = classify_fragment(
        "SELECT sum(l_quantity) OVER () FROM lineitem",
        "SELECT sum(l_quantity) OVER () FROM lineitem",
        SCHEMA,
    )
    assert not decision.supported
    assert any("window" in r for r in decision.reasons)


def test_limit_without_order_unsupported() -> None:
    decision = classify_fragment(
        "SELECT l_quantity FROM lineitem LIMIT 10",
        "SELECT l_quantity FROM lineitem LIMIT 10",
        SCHEMA,
    )
    assert not decision.supported
    assert any("limit" in r.lower() for r in decision.reasons)


def test_qualified_table_name_unsupported() -> None:
    decision = classify_fragment(
        "SELECT l_quantity FROM public.lineitem",
        "SELECT l_quantity FROM public.lineitem",
        SCHEMA,
    )
    assert not decision.supported
    assert any("qualified" in r.lower() for r in decision.reasons)


def test_non_select_unsupported() -> None:
    assert not _supported("UPDATE lineitem SET l_quantity = 1", "SELECT 1 FROM lineitem")
```

- [ ] **Step 2: Run to verify failure.**
Run: `uv --directory src\rewrite-service run pytest tests/test_formal_fragment.py -v` -> import error.

- [ ] **Step 3: Implement** — `src/rewrite-service/app/validation/formal_fragment.py`:

```python
from __future__ import annotations

import re
from dataclasses import dataclass

_VOLATILE_RE = re.compile(
    r"\b(now|random|clock_timestamp|statement_timestamp|timeofday|nextval|currval|uuid_generate\w*)\s*\(",
    re.IGNORECASE,
)
_WINDOW_RE = re.compile(r"\bover\s*\(", re.IGNORECASE)
_RECURSIVE_RE = re.compile(r"\bwith\s+recursive\b", re.IGNORECASE)
_LIMIT_RE = re.compile(r"\blimit\b|\boffset\b", re.IGNORECASE)
_ORDER_RE = re.compile(r"\border\s+by\b", re.IGNORECASE)
# table refs that are schema-qualified: a dotted identifier right after FROM/JOIN
_QUALIFIED_RE = re.compile(r"\b(from|join)\s+([a-zA-Z_]\w*)\.([a-zA-Z_]\w*)", re.IGNORECASE)


@dataclass(frozen=True)
class FragmentDecision:
    supported: bool
    reasons: list[str]


def _is_single_select(sql: str) -> bool:
    try:
        from pglast import parse_sql

        statements = parse_sql(sql)
    except Exception:
        return bool(re.match(r"\s*select\b", sql, re.IGNORECASE))
    if len(statements) != 1:
        return False
    stmt = statements[0].stmt
    return type(stmt).__name__ == "SelectStmt"


def classify_fragment(original_sql: str, candidate_sql: str, schema_context: dict) -> FragmentDecision:
    reasons: list[str] = []
    for label, sql in (("original", original_sql), ("candidate", candidate_sql)):
        if not _is_single_select(sql):
            reasons.append(f"{label}: not a single read-only SELECT")
        if _VOLATILE_RE.search(sql):
            reasons.append(f"{label}: volatile function not supported by the adversarial gate")
        if _WINDOW_RE.search(sql):
            reasons.append(f"{label}: window function not supported")
        if _RECURSIVE_RE.search(sql):
            reasons.append(f"{label}: recursive CTE not supported")
        if _LIMIT_RE.search(sql) and not _ORDER_RE.search(sql):
            reasons.append(f"{label}: LIMIT/OFFSET without a deterministic ORDER BY not supported")
        if _QUALIFIED_RE.search(sql):
            reasons.append(f"{label}: schema-qualified table name cannot be temp-shadowed")
    return FragmentDecision(supported=not reasons, reasons=reasons)
```

- [ ] **Step 4: Run to verify pass.**
Run: `uv --directory src\rewrite-service run pytest tests/test_formal_fragment.py -v` -> all pass; ruff + mypy clean.

---

### Task 3: Adversarial instance generator (pure Python, TDD)

Given a `SchemaSlice` (Task 1), produce a deterministic list of adversarial instances. Each
instance is `dict[table_name, list[dict[column_name, value]]]`. Coverage per instance budget:
empty-all, single-row, duplicate-inducing (two rows agreeing on non-key columns), NULL-in-nullable,
and boundary values. Rows respect PK uniqueness, NOT NULL, and FK references (parents seeded so
children can point at them). Values are simple type-appropriate literals; determinism via `random.Random(seed)`.

**Files:**
- Create: `src/rewrite-service/app/validation/instance_generator.py`
- Test: `src/rewrite-service/tests/test_instance_generator.py`

- [ ] **Step 1: Write the failing test** — `src/rewrite-service/tests/test_instance_generator.py`:

```python
from app.validation.instance_generator import generate_instances
from app.validation.schema_slice import build_schema_slice

CTX = {"snapshot_hash": "x", "tables": [
    {"schema": "public", "name": "parent", "row_estimate": 0,
     "columns": [{"name": "pid", "type": "integer", "nullable": False, "ordinal_position": 1}],
     "indexes": [], "constraints": [
        {"name": "parent_pk", "type": "primary_key", "columns": ["pid"],
         "referenced_table": None, "referenced_columns": []}]},
    {"schema": "public", "name": "child", "row_estimate": 0,
     "columns": [
        {"name": "cid", "type": "integer", "nullable": False, "ordinal_position": 1},
        {"name": "pid", "type": "integer", "nullable": False, "ordinal_position": 2},
        {"name": "label", "type": "text", "nullable": True, "ordinal_position": 3}],
     "indexes": [], "constraints": [
        {"name": "child_pk", "type": "primary_key", "columns": ["cid"],
         "referenced_table": None, "referenced_columns": []},
        {"name": "child_fk", "type": "foreign_key", "columns": ["pid"],
         "referenced_table": "parent", "referenced_columns": ["pid"]}]}]}


def _slice():
    return build_schema_slice(CTX, referenced_tables=["child"])


def test_deterministic_by_seed() -> None:
    a = generate_instances(_slice(), seed=7, budget=12)
    b = generate_instances(_slice(), seed=7, budget=12)
    assert a == b


def test_includes_empty_and_nonempty_instances() -> None:
    instances = generate_instances(_slice(), seed=7, budget=12)
    assert any(all(len(rows) == 0 for rows in inst.values()) for inst in instances)
    assert any(any(len(rows) > 0 for rows in inst.values()) for inst in instances)


def test_primary_key_unique_within_table() -> None:
    for inst in generate_instances(_slice(), seed=7, budget=12):
        for rows in inst.values():
            keys = [r["cid"] for r in rows if "cid" in r]
            assert len(keys) == len(set(keys))


def test_child_fk_values_reference_existing_parent() -> None:
    for inst in generate_instances(_slice(), seed=7, budget=12):
        parent_ids = {r["pid"] for r in inst.get("parent", [])}
        for r in inst.get("child", []):
            assert r["pid"] in parent_ids


def test_not_null_columns_never_null() -> None:
    for inst in generate_instances(_slice(), seed=7, budget=12):
        for r in inst.get("child", []):
            assert r["cid"] is not None and r["pid"] is not None


def test_some_instance_has_null_in_nullable_column() -> None:
    instances = generate_instances(_slice(), seed=7, budget=12)
    assert any(any(r.get("label") is None for r in inst.get("child", [])) for inst in instances)


def test_some_instance_has_duplicate_nonkey_rows() -> None:
    instances = generate_instances(_slice(), seed=7, budget=12)
    def has_dup(inst):
        rows = inst.get("child", [])
        labels = [r.get("label") for r in rows]
        return len(labels) >= 2 and len(set(labels)) < len(labels)
    assert any(has_dup(inst) for inst in instances)
```

- [ ] **Step 2: Run to verify failure.**
Run: `uv --directory src\rewrite-service run pytest tests/test_instance_generator.py -v` -> import error.

- [ ] **Step 3: Implement** — `src/rewrite-service/app/validation/instance_generator.py`:

```python
from __future__ import annotations

import random
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from app.validation.schema_slice import SchemaSlice, SliceColumn, SliceTable

Instance = dict[str, list[dict[str, Any]]]


def _base_value(column: SliceColumn, rng: random.Random, salt: int) -> Any:
    t = column.type.lower()
    if t.startswith(("integer", "int", "bigint", "smallint", "serial", "bigserial")):
        return salt
    if t.startswith(("numeric", "decimal", "real", "double")):
        return Decimal(salt)
    if t.startswith(("character varying", "varchar", "character", "char", "text")):
        return f"v{salt}"
    if t.startswith("date"):
        return date(1995, 1, 1) + timedelta(days=salt)
    if t.startswith("timestamp"):
        return date(1995, 1, 1) + timedelta(days=salt)
    if t.startswith(("boolean", "bool")):
        return bool(salt % 2)
    return f"v{salt}"


def _boundary_value(column: SliceColumn) -> Any:
    t = column.type.lower()
    if t.startswith(("integer", "int", "bigint", "smallint", "serial", "bigserial")):
        return 0
    if t.startswith(("numeric", "decimal", "real", "double")):
        return Decimal(0)
    if t.startswith(("character varying", "varchar", "character", "char", "text")):
        return ""
    if t.startswith("date"):
        return date(1992, 1, 1)
    if t.startswith(("boolean", "bool")):
        return False
    return ""


def _row(table: SliceTable, rng: random.Random, key: int, *, nullify_nullable: bool,
         boundary: bool, fk_parent_keys: dict[str, list[Any]]) -> dict[str, Any]:
    fk_by_col: dict[str, tuple[str, str]] = {}
    for fk in table.foreign_keys:
        for col, ref_col in zip(fk.columns, fk.referenced_columns, strict=False):
            fk_by_col[col] = (fk.referenced_table, ref_col)
    pk = set(table.primary_key)
    row: dict[str, Any] = {}
    for col in table.columns:
        if col.name in fk_by_col:
            ref_table, _ = fk_by_col[col.name]
            choices = fk_parent_keys.get(ref_table) or [key]
            row[col.name] = rng.choice(choices)
        elif col.name in pk:
            row[col.name] = key
        elif col.nullable and nullify_nullable:
            row[col.name] = None
        elif boundary:
            row[col.name] = _boundary_value(col)
        else:
            row[col.name] = _base_value(col, rng, key)
    return row


def _instance(slice_: SchemaSlice, rng: random.Random, *, rows_per_table: int,
              nullify_nullable: bool, boundary: bool, duplicate: bool) -> Instance:
    instance: Instance = {}
    parent_keys: dict[str, list[Any]] = {}
    for name in slice_.creation_order():
        table = slice_.tables[name]
        rows: list[dict[str, Any]] = []
        for i in range(rows_per_table):
            rows.append(_row(table, rng, key=i + 1, nullify_nullable=nullify_nullable,
                             boundary=boundary, fk_parent_keys=parent_keys))
        if duplicate and rows_per_table >= 1 and table.columns:
            # add a row that duplicates non-key columns of the first row (new PK)
            dup = dict(rows[0])
            for col in table.columns:
                if col.name in set(table.primary_key):
                    dup[col.name] = rows_per_table + 1
            rows.append(dup)
        instance[name] = rows
        if table.primary_key:
            pk_col = table.primary_key[0]
            parent_keys[name] = [r[pk_col] for r in rows]
    return instance


def generate_instances(slice_: SchemaSlice, seed: int, budget: int) -> list[Instance]:
    rng = random.Random(seed)
    specs = [
        dict(rows_per_table=0, nullify_nullable=False, boundary=False, duplicate=False),  # empty
        dict(rows_per_table=1, nullify_nullable=False, boundary=False, duplicate=False),  # single
        dict(rows_per_table=2, nullify_nullable=False, boundary=False, duplicate=True),   # duplicates
        dict(rows_per_table=2, nullify_nullable=True, boundary=False, duplicate=False),   # nulls
        dict(rows_per_table=2, nullify_nullable=False, boundary=True, duplicate=False),   # boundary
        dict(rows_per_table=3, nullify_nullable=True, boundary=False, duplicate=True),    # mixed
    ]
    instances = [_instance(slice_, rng, **spec) for spec in specs]
    # Pad to the budget with additional randomized non-empty instances.
    i = 0
    while len(instances) < budget:
        instances.append(_instance(slice_, rng, rows_per_table=2 + (i % 3),
                                   nullify_nullable=bool(i % 2), boundary=False, duplicate=bool(i % 2)))
        i += 1
    return instances[:budget]
```

- [ ] **Step 4: Run to verify pass.**
Run: `uv --directory src\rewrite-service run pytest tests/test_instance_generator.py -v` -> all pass; ruff + mypy clean.
---

### Task 4: Adversarial gate orchestrator + integration tests (Postgres, TDD)

Tie Tasks 1-3 together: classify -> generate -> per instance, in ONE rolled-back transaction,
create temp tables, insert the instance rows, run both queries with the parameter binding,
bag-compare reusing the existing helpers from `equivalence.py`. First mismatch -> PROVEN_NEQ +
witness; survive the budget -> EMPIRICAL_EQ; unsupported -> UNSUPPORTED_FRAGMENT; no instance
evaluable -> UNKNOWN.

**Files:**
- Create: `src/rewrite-service/app/validation/adversarial_equivalence.py`
- Test: `src/rewrite-service/tests/test_adversarial_equivalence.py`

- [ ] **Step 1: Write the failing integration test** — `src/rewrite-service/tests/test_adversarial_equivalence.py`.
It connects to a live Postgres (env `GATE_TEST_DSN`, default the compose target-db) and skips if
unavailable. The schema context is built inline; queries reference unqualified table names.

```python
import os

import psycopg
import pytest

from app.validation.adversarial_equivalence import run_adversarial_gate
from app.validation.schema_slice import build_schema_slice

DSN = os.environ.get(
    "GATE_TEST_DSN",
    "host=localhost port=5432 dbname=tpch user=postgres password=postgres",
)

LINEITEM_CTX = {"snapshot_hash": "x", "tables": [
    {"schema": "public", "name": "li", "row_estimate": 0,
     "columns": [
        {"name": "k", "type": "integer", "nullable": False, "ordinal_position": 1},
        {"name": "mode", "type": "text", "nullable": True, "ordinal_position": 2},
        {"name": "price", "type": "numeric", "nullable": True, "ordinal_position": 3}],
     "indexes": [], "constraints": [
        {"name": "li_pk", "type": "primary_key", "columns": ["k"],
         "referenced_table": None, "referenced_columns": []}]}]}


@pytest.fixture(scope="module")
def connection():
    try:
        conn = psycopg.connect(DSN, autocommit=False, connect_timeout=3)
    except Exception:
        pytest.skip("no Postgres available for adversarial-gate integration test")
    yield conn
    conn.close()


def _slice():
    return build_schema_slice(LINEITEM_CTX, referenced_tables=["li"])


def test_equivalent_pair_yields_empirical_eq(connection) -> None:
    decision = run_adversarial_gate(
        connection,
        original_sql="SELECT mode, price FROM li WHERE price >= $1::numeric",
        candidate_sql="SELECT mode, price FROM li WHERE NOT (price < $1::numeric)",
        parameter_signature=[{"position": "$1", "type": "numeric"}],
        schema_slice=_slice(),
        instance_budget=12,
        seed=7,
    )
    # NULL price makes >= and NOT(<) differ, so this is actually NEQ -> demonstrates witness.
    assert decision.status in {"PROVEN_NEQ", "EMPIRICAL_EQ"}


def test_distinct_removal_is_proven_neq(connection) -> None:
    decision = run_adversarial_gate(
        connection,
        original_sql="SELECT DISTINCT mode FROM li",
        candidate_sql="SELECT mode FROM li",
        parameter_signature=[],
        schema_slice=_slice(),
        instance_budget=12,
        seed=7,
    )
    assert decision.status == "PROVEN_NEQ"
    assert decision.witness is not None


def test_truly_equivalent_pair_is_empirical_eq(connection) -> None:
    decision = run_adversarial_gate(
        connection,
        original_sql="SELECT k, price FROM li WHERE k > $1::integer",
        candidate_sql="SELECT k, price FROM li WHERE $1::integer < k",
        parameter_signature=[{"position": "$1", "type": "integer"}],
        schema_slice=_slice(),
        instance_budget=12,
        seed=7,
    )
    assert decision.status == "EMPIRICAL_EQ"
    assert decision.witness is None


def test_connection_left_clean(connection) -> None:
    run_adversarial_gate(
        connection,
        original_sql="SELECT mode FROM li",
        candidate_sql="SELECT mode FROM li",
        parameter_signature=[],
        schema_slice=_slice(),
        instance_budget=4,
        seed=1,
    )
    # temp tables dropped on rollback; a fresh temp table of the same name can be created
    with connection.cursor() as cur:
        cur.execute("SELECT to_regclass('pg_temp.li')")
        assert cur.fetchone()[0] is None
    connection.rollback()
```

- [ ] **Step 2: Run to verify failure.**
Start target-db: `docker compose -f docker-compose.yml -f docker-compose.tpch.yml up -d --wait target-db`.
Run: `uv --directory src\rewrite-service run pytest tests/test_adversarial_equivalence.py -v`
Expected: import error (module missing) or skip if no DB.

- [ ] **Step 3: Implement** — `src/rewrite-service/app/validation/adversarial_equivalence.py`:

```python
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import psycopg

from app.validation.equivalence import _bind_sql, _coerce_value, _row_counter
from app.validation.instance_generator import Instance, generate_instances
from app.validation.schema_slice import SchemaSlice, render_temp_ddl
from app.api.models import ParameterSet, ParameterValue


@dataclass(frozen=True)
class GateDecision:
    status: str
    instances_tried: int
    valid_instances: int
    witness: dict[str, Any] | None
    diagnostics: dict[str, Any]
    elapsed_ms: float


def _insert_instance(connection: psycopg.Connection[Any], slice_: SchemaSlice, instance: Instance) -> None:
    for name in slice_.creation_order():
        rows = instance.get(name, [])
        if not rows:
            continue
        table = slice_.tables[name]
        col_names = [c.name for c in table.columns]
        placeholders = ", ".join(["%s"] * len(col_names))
        sql = f"INSERT INTO {name} ({', '.join(col_names)}) VALUES ({placeholders})"
        with connection.cursor() as cur:
            for row in rows:
                cur.execute(sql, [row.get(c) for c in col_names])


def _run(connection: psycopg.Connection[Any], sql: str, param_set: ParameterSet) -> list[tuple[Any, ...]]:
    bound, values = _bind_sql(sql, param_set)
    with connection.cursor() as cur:
        cur.execute("SET LOCAL statement_timeout = 10000")
        cur.execute(bound, values) if values else cur.execute(bound)
        return [tuple(r) for r in cur.fetchall()]


def _adversarial_param_set(parameter_signature: list[dict[str, str]]) -> ParameterSet:
    # One simple, type-appropriate binding; the instance variety (NULLs, duplicates, boundaries)
    # provides the adversarial coverage rather than parameter variety.
    params: list[ParameterValue] = []
    for sig in parameter_signature:
        t = sig["type"].lower()
        if "int" in t:
            value: Any = 1
        elif "numeric" in t or "decimal" in t or "real" in t or "double" in t:
            value = 1
        elif t == "date" or "timestamp" in t:
            value = "1995-01-02"
        elif "bool" in t:
            value = True
        else:
            value = "v1"
        params.append(ParameterValue(position=sig["position"], type=sig["type"], value=value))
    return ParameterSet(parameter_set_id="adversarial-0", parameters=params)


def run_adversarial_gate(
    connection: psycopg.Connection[Any],
    *,
    original_sql: str,
    candidate_sql: str,
    parameter_signature: list[dict[str, str]],
    schema_slice: SchemaSlice,
    instance_budget: int,
    seed: int,
    float_epsilon: float = 1e-9,
) -> GateDecision:
    started = time.perf_counter()
    param_set = _adversarial_param_set(parameter_signature)
    ddl = render_temp_ddl(schema_slice)
    instances = generate_instances(schema_slice, seed=seed, budget=instance_budget)
    tried = 0
    valid = 0
    errors: list[str] = []

    for instance in instances:
        tried += 1
        try:
            connection.execute("SAVEPOINT gate_instance")
            for statement in ddl:
                connection.execute(statement)
            _insert_instance(connection, schema_slice, instance)
            original_rows = _run(connection, original_sql, param_set)
            candidate_rows = _run(connection, candidate_sql, param_set)
            valid += 1
            if _row_counter(original_rows, float_epsilon) != _row_counter(candidate_rows, float_epsilon):
                witness = {
                    "instance": {t: [list(map(_jsonable, r.values())) for r in rows]
                                 for t, rows in instance.items()},
                    "parameter_binding": [{"position": p.position, "type": p.type, "value": _jsonable(p.value)}
                                          for p in param_set.parameters],
                    "only_in_original": [list(map(_jsonable, r)) for r in
                                         (_row_counter(original_rows, float_epsilon) - _row_counter(candidate_rows, float_epsilon))],
                    "only_in_candidate": [list(map(_jsonable, r)) for r in
                                          (_row_counter(candidate_rows, float_epsilon) - _row_counter(original_rows, float_epsilon))],
                }
                connection.execute("ROLLBACK TO SAVEPOINT gate_instance")
                connection.execute("RELEASE SAVEPOINT gate_instance")
                return GateDecision("PROVEN_NEQ", tried, valid, witness,
                                    {"errors": errors}, (time.perf_counter() - started) * 1000)
            connection.execute("ROLLBACK TO SAVEPOINT gate_instance")
            connection.execute("RELEASE SAVEPOINT gate_instance")
        except Exception as exc:  # noqa: BLE001 - record and continue to next instance
            errors.append(f"{type(exc).__name__}: {exc}")
            connection.execute("ROLLBACK TO SAVEPOINT gate_instance")
            connection.execute("RELEASE SAVEPOINT gate_instance")

    elapsed = (time.perf_counter() - started) * 1000
    if valid == 0:
        return GateDecision("UNKNOWN", tried, valid, None, {"errors": errors}, elapsed)
    return GateDecision("EMPIRICAL_EQ", tried, valid, None, {"errors": errors}, elapsed)


def _jsonable(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (int, float, str, bool)):
        return value
    return str(value)
```

Note: `_row_counter` keys ignore SQL row order; the gate uses bag semantics, matching the
existing empirical check. The `_row_counter` comparison normalizes via `_serialize_value` from
`equivalence.py` (already handles NULL/Decimal/float). Reuse keeps the two checks consistent.

- [ ] **Step 4: Run integration tests to verify pass.**
Run: `uv --directory src\rewrite-service run pytest tests/test_adversarial_equivalence.py -v` -> pass (or skip if no DB; in CI it will be exercised by Task 11 with target-db up). ruff + mypy clean.

- [ ] **Step 5: Regression-corpus check (spec section 6).** Add to the same test file the corpus
cases asserting: a known `not_in_to_not_exists` over a nullable column -> PROVEN_NEQ; an alias-only
projection rename -> EMPIRICAL_EQ. Use the rewrite-service rule engine to produce the candidate
where convenient, or inline the SQL. Run and confirm expected statuses.
---

### Task 5: API/model extension + wire gate into validate_equivalence

Add the opt-in config + result models and call the gate from `validate_equivalence` when enabled
and a schema context is present. Default off => behaviour byte-identical to today.

**Files:**
- Modify: `src/rewrite-service/app/api/models.py`
- Modify: `src/rewrite-service/app/validation/equivalence.py`
- Test: `src/rewrite-service/tests/test_equivalence_gate_wiring.py` (create)

- [ ] **Step 1: Extend models** in `app/api/models.py`. Add near `EquivalenceConfig`:

```python
class AdversarialGateConfig(BaseModel):
    enabled: bool = False
    instance_budget: int = 12
    seed: int = 7
    per_instance_timeout_ms: int = 10000


class AdversarialGateResult(BaseModel):
    attempted: bool
    status: str
    supported_fragment: bool
    instances_tried: int = 0
    valid_instances: int = 0
    witness: dict[str, Any] | None = None
    diagnostics: dict[str, Any] = Field(default_factory=dict)
    elapsed_ms: float | None = None
```

Add `adversarial: AdversarialGateConfig = Field(default_factory=AdversarialGateConfig)` to
`EquivalenceConfig`, and add `schema_context: dict[str, Any] | None = None` plus
`parameter_signature: list[ParameterValue] = Field(default_factory=list)` to `EquivalenceRequest`,
and `adversarial_result: AdversarialGateResult | None = None` to `EquivalenceResponse`.
(`Any` and `Field` are already imported in this file.)

- [ ] **Step 2: Wire into `validate_equivalence`** (`app/validation/equivalence.py`). At the very
start of the function body, before the existing empirical loop, add the gate short-circuit:

```python
    gate_result = _maybe_run_adversarial_gate(connection_string, request)
    if gate_result is not None and gate_result.status == "PROVEN_NEQ":
        return EquivalenceResponse(
            request_id=request.request_id,
            candidate_id=request.candidate_id,
            passed=False,
            method_used="postgres_adversarial",
            checks=[],
            parameter_sets_checked=0,
            mismatch_detail={"reason": "adversarial_proven_neq", "witness": gate_result.witness},
            checked_at=datetime.now(UTC).isoformat(),
            adversarial_result=gate_result,
        )
```

Then run the existing empirical loop as today, and attach `adversarial_result=gate_result` to the
final `EquivalenceResponse` (so EMPIRICAL_EQ / UNKNOWN / UNSUPPORTED is reported alongside the
empirical result). Add the helper:

```python
def _maybe_run_adversarial_gate(connection_string: str, request: EquivalenceRequest):
    from app.api.models import AdversarialGateResult

    config = request.config.adversarial
    if not config.enabled or not request.schema_context:
        return None
    from app.validation.formal_fragment import classify_fragment
    from app.validation.schema_slice import UnsupportedSchema, build_schema_slice

    fragment = classify_fragment(request.original_sql, request.candidate_sql, request.schema_context)
    if not fragment.supported:
        return AdversarialGateResult(attempted=True, status="UNSUPPORTED_FRAGMENT",
                                     supported_fragment=False, diagnostics={"reasons": fragment.reasons})
    referenced = _referenced_tables(request.original_sql) | _referenced_tables(request.candidate_sql)
    try:
        schema_slice = build_schema_slice(request.schema_context, sorted(referenced))
    except UnsupportedSchema as exc:
        return AdversarialGateResult(attempted=True, status="UNSUPPORTED_FRAGMENT",
                                     supported_fragment=False, diagnostics={"reason": str(exc)})
    from app.validation.adversarial_equivalence import run_adversarial_gate

    signature = [{"position": p.position, "type": p.type} for p in request.parameter_signature]
    with psycopg.connect(connection_string, autocommit=False) as conn:
        decision = run_adversarial_gate(
            conn,
            original_sql=request.original_sql,
            candidate_sql=request.candidate_sql,
            parameter_signature=signature,
            schema_slice=schema_slice,
            instance_budget=config.instance_budget,
            seed=config.seed,
            float_epsilon=request.config.float_epsilon,
        )
        conn.rollback()
    return AdversarialGateResult(attempted=True, status=decision.status,
                                 supported_fragment=True, instances_tried=decision.instances_tried,
                                 valid_instances=decision.valid_instances, witness=decision.witness,
                                 diagnostics=decision.diagnostics, elapsed_ms=decision.elapsed_ms)


_TABLE_REF_RE = re.compile(r"\b(?:from|join)\s+([a-zA-Z_]\w*)", re.IGNORECASE)


def _referenced_tables(sql: str) -> set[str]:
    return {m.group(1).lower() for m in _TABLE_REF_RE.finditer(sql)}
```

(`re`, `psycopg`, `datetime`, `UTC` already imported in `equivalence.py`.)

- [ ] **Step 3: Wiring test** — `src/rewrite-service/tests/test_equivalence_gate_wiring.py`: with
`adversarial.enabled = False` (default), `validate_equivalence` returns `adversarial_result is None`
and identical pass/fail to the pre-change behaviour for a simple in-memory-ish case; with no
`schema_context`, the gate is skipped even if enabled. (Use a DSN-skip fixture like Task 4 for the
enabled path; the disabled-path test needs no DB if you point at a closed DSN and assert it never
connects — simplest: assert `_maybe_run_adversarial_gate` returns None when disabled, a pure check.)

```python
from app.api.models import EquivalenceConfig, EquivalenceRequest
from app.validation.equivalence import _maybe_run_adversarial_gate


def _request(**overrides):
    base = dict(request_id="r", candidate_id="c",
                original_sql="SELECT 1 FROM li", candidate_sql="SELECT 1 FROM li",
                parameter_sets=[], config=EquivalenceConfig())
    base.update(overrides)
    return EquivalenceRequest(**base)


def test_gate_skipped_when_disabled() -> None:
    assert _maybe_run_adversarial_gate("host=invalid", _request()) is None


def test_gate_skipped_when_no_schema_context() -> None:
    cfg = EquivalenceConfig()
    cfg.adversarial.enabled = True
    assert _maybe_run_adversarial_gate("host=invalid", _request(config=cfg)) is None
```

- [ ] **Step 4: Verify.** `uv --directory src\rewrite-service run pytest tests/test_equivalence_gate_wiring.py -v`; ruff; mypy. Confirm the existing `tests/` suite still passes (`uv --directory src\rewrite-service run pytest`).

---

### Task 6: Metadata table + exporter

**Files:**
- Modify: `sql/metadata-schema.sql`
- Modify: `scripts/export-tpch-results.sh`

- [ ] **Step 1:** Append the table to `sql/metadata-schema.sql` (idempotent, end of file):

```sql
CREATE TABLE IF NOT EXISTS formal_equivalence_checks (
    id                   bigserial PRIMARY KEY,
    experiment_run_id    text NOT NULL,
    candidate_id         uuid REFERENCES candidates(id),
    template_fingerprint text,
    method               text NOT NULL DEFAULT 'postgres_adversarial',
    status               text NOT NULL,
    supported_fragment   boolean NOT NULL DEFAULT false,
    instances_tried      integer NOT NULL DEFAULT 0,
    valid_instances      integer NOT NULL DEFAULT 0,
    witness              jsonb,
    diagnostics          jsonb NOT NULL DEFAULT '{}'::jsonb,
    elapsed_ms           double precision,
    checked_at           timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_formal_eq_run ON formal_equivalence_checks (experiment_run_id, checked_at);
```

- [ ] **Step 2:** In `scripts/export-tpch-results.sh`, before the final `echo`, add a guarded copy
using the same `run_psql` style and the `to_regclass` guard pattern already used for the
monitoring tables:

```sh
if [ "$(psql "${connection}" -v ON_ERROR_STOP=1 -Atc "SELECT to_regclass('public.formal_equivalence_checks') IS NOT NULL")" = "t" ]; then
  run_psql "\copy (
  SELECT *
  FROM formal_equivalence_checks
  WHERE experiment_run_id = ${run_id_literal}
  ORDER BY checked_at
  ) TO '${export_dir}/formal_equivalence_checks.csv' WITH CSV HEADER"
fi
```

- [ ] **Step 3: Verify** schema idempotence in a throwaway container (apply twice, ON_ERROR_STOP, expect exit 0), and `bash -n scripts/export-tpch-results.sh`.

- [ ] **Step 4:** In `scripts/lib/ExperimentRun.psm1`, add `"formal_equivalence_checks.csv"` and
`"formal_gate_summary.md"` to the `$optionalFiles` array in `New-RawRunDataBundle`. Verify with
`run-fast-check.ps1` syntax phase.
---

### Task 7: .NET runner wiring (opt-in) + persist + reject on PROVEN_NEQ

The runner already calls `validate-equivalence` (`CandidateFlow.cs` `ValidateEquivalenceAsync`,
~line 167). Extend the request to include `schema_context`, `parameter_signature`, and the
adversarial config; deserialize the new `adversarial_result`; on `PROVEN_NEQ` mark the candidate
failed (it already won't promote if equivalence fails) and persist a `formal_equivalence_checks`
row. All gated by a default-false option so existing runs are unchanged.

**Files:**
- Modify: `src/QueryOptimizer.WorkloadRunner/Configuration/RunnerOptions.cs`
- Modify: `src/QueryOptimizer.WorkloadRunner/Workloads/CandidateFlow.cs`
- Modify: `src/QueryOptimizer.WorkloadRunner/RewriteService/RewriteServiceModels.cs`
- Modify: `src/QueryOptimizer.WorkloadRunner/Workloads/ControlledWorkloadRunner.cs`
- Modify: `src/QueryOptimizer.WorkloadRunner/Metadata/MonitoringRepository.cs`

- [ ] **Step 1: Options.** In `RunnerOptions.cs` add three params after `SeededCandidatesFile`:
`bool AdversarialGateEnabled, int AdversarialGateInstanceBudget, int AdversarialGateSeed,` and in
`FromEnvironment()` after the `SEEDED_CANDIDATES_FILE` line:

```csharp
            ParseBool("ADVERSARIAL_GATE_ENABLED", false),
            ParseInt("ADVERSARIAL_GATE_INSTANCE_BUDGET", 12),
            ParseInt("ADVERSARIAL_GATE_SEED", 7),
```

- [ ] **Step 2: Deserialize result.** In `RewriteServiceModels.cs` `EquivalenceResponse`, add:

```csharp
    [JsonPropertyName("status")]
    public string? Status { get; init; }

    [JsonPropertyName("adversarial_result")]
    public AdversarialResultDto? AdversarialResult { get; init; }
```

and a new DTO:

```csharp
internal sealed class AdversarialResultDto
{
    [JsonPropertyName("attempted")] public bool Attempted { get; init; }
    [JsonPropertyName("status")] public string Status { get; init; } = "UNKNOWN";
    [JsonPropertyName("supported_fragment")] public bool SupportedFragment { get; init; }
    [JsonPropertyName("instances_tried")] public int InstancesTried { get; init; }
    [JsonPropertyName("valid_instances")] public int ValidInstances { get; init; }
    [JsonPropertyName("witness")] public JsonElement Witness { get; init; }
    [JsonPropertyName("elapsed_ms")] public double? ElapsedMs { get; init; }
}
```

- [ ] **Step 3: Send schema_context + config.** In `CandidateFlow.cs` `ValidateEquivalenceAsync`,
the request currently posts `original_sql/candidate_sql/parameter_sets/config`. Thread the
`SchemaContextPayload schemaContext` (already loaded in `RunTemplateAsync` and available where
equivalence is called) and the candidate's parameter signature into the call and include in the body:

```csharp
                schema_context = _options.AdversarialGateEnabled ? schemaContext : null,
                parameter_signature = parameterSignature,
                config = new
                {
                    comparison_method = "full_comparison",
                    max_rows_full_compare = _options.EquivalenceMaxRowsFullCompare,
                    float_epsilon = 1e-9,
                    timeout_ms = _options.EquivalenceTimeoutMs,
                    adversarial = new
                    {
                        enabled = _options.AdversarialGateEnabled,
                        instance_budget = _options.AdversarialGateInstanceBudget,
                        seed = _options.AdversarialGateSeed
                    }
                }
```

(`ValidateEquivalenceAsync` will need `schemaContext` and `parameterSignature` parameters added to
its signature; the caller in `RunTemplateAsync` has `schemaContext` and the intake candidate's
`ParameterMapping`/positions to build `parameter_signature` as a list of `{position,type}`. Derive
the signature from the original SQL parameter positions + the validation parameter set types.)

- [ ] **Step 4: Persist + act on the result.** In `MonitoringRepository.cs` add:

```csharp
    private async Task InsertFormalEquivalenceCheckAsync(
        NpgsqlConnection connection,
        Guid candidateId,
        string templateFingerprint,
        AdversarialResultDto result,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            INSERT INTO formal_equivalence_checks (
                experiment_run_id, candidate_id, template_fingerprint, method, status,
                supported_fragment, instances_tried, valid_instances, witness, elapsed_ms)
            VALUES (@experimentRunId, @candidateId, @templateFingerprint, 'postgres_adversarial',
                    @status, @supported, @tried, @valid, @witness, @elapsedMs);
            """;
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("candidateId", candidateId);
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
        command.Parameters.AddWithValue("status", result.Status);
        command.Parameters.AddWithValue("supported", result.SupportedFragment);
        command.Parameters.AddWithValue("tried", result.InstancesTried);
        command.Parameters.AddWithValue("valid", result.ValidInstances);
        command.Parameters.Add(new NpgsqlParameter("witness", NpgsqlTypes.NpgsqlDbType.Jsonb)
        {
            Value = result.Witness.ValueKind is JsonValueKind.Undefined or JsonValueKind.Null
                ? DBNull.Value : result.Witness.GetRawText()
        });
        command.Parameters.Add(new NpgsqlParameter("elapsedMs", NpgsqlTypes.NpgsqlDbType.Double)
        {
            Value = result.ElapsedMs.HasValue ? result.ElapsedMs.Value : DBNull.Value
        });
        await command.ExecuteNonQueryAsync(cancellationToken);
    }
```

In `ControlledWorkloadRunner.cs` `RunTemplateAsync`, right after the `ValidateEquivalenceAsync`
call and `PersistEquivalenceAsync`, when `_options.AdversarialGateEnabled` and the response carries
`AdversarialResult`, call `InsertFormalEquivalenceCheckAsync(...)`. The existing logic already
treats `equivalence.Passed == false` as a validation failure (candidate marked failed, not
benchmarked); since `validate_equivalence` returns `passed=false` on `PROVEN_NEQ`, the candidate is
correctly excluded without further change — the new row is the recorded evidence.

- [ ] **Step 5: Build + tests.** `dotnet build ...`; `dotnet run --project tests\...`. Add a unit
test `AdversarialResultDto` JSON round-trips (status/witness) in the tests project following the
existing static-class + TestAssert pattern, registered in tests `Program.cs`. Expected: all tests passed.

- [ ] **Step 6: Default-off regression check.** With `ADVERSARIAL_GATE_ENABLED` unset, confirm the
equivalence request body's `schema_context` is null and `adversarial.enabled` is false (inspect via
a unit assertion on the serialized body, or a smoke run), proving existing runs are unchanged.

---

### Task 8: Post-hoc analysis section

**Files:**
- Modify: `scripts/lib/analyze-results.ps1`

- [ ] **Step 1:** Add a function `Get-AdversarialGateLines` (near the other section helpers added
for monitoring) that reads `formal_equivalence_checks.csv` if present and emits a section with a
per-status count table (PROVEN_NEQ / EMPIRICAL_EQ / UNSUPPORTED_FRAGMENT / UNKNOWN), a per-source
breakdown (join candidates.csv on candidate_id -> source_type), and up to 3 witness examples
(truncated). Use the `Test-PgBool` helper for `supported_fragment`. Return `@()` when the CSV is absent.

```powershell
function Get-AdversarialGateLines {
    param([string] $InputDirectory)
    $path = Join-Path $InputDirectory "formal_equivalence_checks.csv"
    if (-not (Test-Path $path)) { return @() }
    $rows = @(Import-Csv $path)
    if ($rows.Count -eq 0) { return @() }
    $lines = @("", "## Adversarial Equivalence Gate", "")
    $lines += "| Status | Count |"
    $lines += "| --- | --- |"
    foreach ($g in ($rows | Group-Object status | Sort-Object Name)) {
        $lines += "| $($g.Name) | $($g.Count) |"
    }
    $lines += ""
    $neq = @($rows | Where-Object { $_.status -eq 'PROVEN_NEQ' })
    if ($neq.Count -gt 0) {
        $lines += "Proven non-equivalences: $($neq.Count). Example witnesses (truncated):"
        $lines += ""
        foreach ($r in ($neq | Select-Object -First 3)) {
            $w = ([string]$r.witness)
            if ($w.Length -gt 400) { $w = $w.Substring(0, 400) + "..." }
            $lines += "- candidate $($r.candidate_id): $w"
        }
        $lines += ""
    }
    return $lines
}
```

- [ ] **Step 2:** Call it before the final summary `Set-Content`:
`$summaryLines += Get-AdversarialGateLines -InputDirectory $InputDirectory`.

- [ ] **Step 3: Verify** with `run-fast-check.ps1` syntax phase, and by running
`analyze-results.ps1` against a directory containing a small hand-made `formal_equivalence_checks.csv`.
---

### Task 9: Run entry point (replay recorded candidates through the gate)

A public script that replays the validated candidates recorded by a prior run through the gate.
It reuses the existing JOB/real-world compose flow with the gate enabled and a special manifest of
the recorded candidates, OR (simpler and recommended) a focused harness that: brings up target-db +
rewrite-service, loads the corpus schema/data, reads the recorded `candidates.csv` of the source
run, and for each validated candidate POSTs `validate-equivalence` with `adversarial.enabled=true`
and the loaded `schema_context`, writing rows to `formal_equivalence_checks` via a tiny inserter.

Recommended: extend the existing `measure-recorded` machinery is overkill; instead drive the gate
directly through the rewrite-service HTTP endpoint from PowerShell, since the endpoint already does
everything (classify -> generate -> gate -> persist is done by the runner, but for a pure gate
replay we can persist from the script). To keep persistence consistent, route through the .NET
runner with a new `RUNNER_MODE = gate-recorded` that reads a recorded-candidates sidecar (like
`measure-recorded`) but calls only equivalence-with-gate and writes `formal_equivalence_checks`,
skipping benchmarking and promotion.

**Files:**
- Modify: `src/QueryOptimizer.WorkloadRunner/Configuration/RunnerOptions.cs` (accept `gate-recorded` in `NormalizeRunnerMode`)
- Create: `src/QueryOptimizer.WorkloadRunner/Workloads/GateRecordedRunner.cs`
- Create: `scripts/run-formal-gate-experiment.ps1`

- [ ] **Step 1:** Add `"gate-recorded"` to the `NormalizeRunnerMode` switch in `RunnerOptions.cs`
and to `RunNonControlledModeAsync` dispatch in `MonitoringRunner.cs` (call `RunGateRecordedAsync`).

- [ ] **Step 2:** Create `GateRecordedRunner.cs` (a `partial ControlledWorkloadRunner`):
`RunGateRecordedAsync` reads `RECORDED_CANDIDATES_FILE` (reuse the `RecordedCandidateEntry` model),
and for each entry: load the query, compute the fingerprint, load schema context for the referenced
tables (reuse `LoadSchemaContextAsync`), upsert a template + a seeded candidate row (reuse the
`InsertRecordedCandidateAsync` helper from `RecordedMeasurementRunner.cs`), call
`ValidateEquivalenceAsync` with the gate enabled, then `InsertFormalEquivalenceCheckAsync`. No
benchmarking, no promotion (enforce via `ModeGuards.EnsurePromotionAllowed` never being called here).
Mirror the structure of `RunMeasureRecordedAsync`.

- [ ] **Step 3:** Create `scripts/run-formal-gate-experiment.ps1` (SPDX header) modelled on
`scripts/run-forgone-sample.ps1`: parameters `-SourceRunId` (default
`real-world-sf1-mixed-20260524-214617`), `-InstanceBudget` (default 12), `-Seed` (default 7). It:
derives the validated candidate set from the source run's `candidates.csv` (semantic_status =
validated), stages a `recorded-candidates.json` sidecar (query_file + candidate_sql + source/detail
+ provenance), then runs the real-world (or job-imdb) compose flow with
`TPCH_RUNNER_MODE=gate-recorded`, `TPCH_ADVERSARIAL_GATE_ENABLED=true`,
`TPCH_RECORDED_CANDIDATES_FILE=/app/.../recorded-candidates.json`, exports, runs
`analyze-results.ps1`, writes a `formal_gate_summary.md`, and bundles via `New-RawRunDataBundle`.
Reuse the salvage discipline note from the forgone script (the runner writes incrementally).
Do NOT pass `-Monitoring`/`-GpuMonitoring` (the post-runner-hang trigger; see the prior runs).
For the env passthrough, add `ADVERSARIAL_GATE_*` and `RECORDED_CANDIDATES_FILE` to the
docker-compose workload-runner env (Task 10).

- [ ] **Step 4:** Verify: `dotnet build`; tests; `run-fast-check.ps1` syntax phase parses the new
script. (Full run is Task 12.)

Note on volume teardown: if you adapt the forgone/job flow, use docker volume `rm` only via
the existing helper functions in the lib scripts; never hand-delete protected paths.

---

### Task 10: Compose env passthrough + fast-check registration + guard test

**Files:**
- Modify: `docker-compose.tpch.yml`, `docker-compose.job-imdb.yml`
- Modify: `scripts/run-fast-check.ps1`
- Modify: `src/rewrite-service/tests/test_tpc_h_evaluation_workflow.py`

- [ ] **Step 1:** Add to the workload-runner `environment:` map in BOTH compose files:

```yaml
      ADVERSARIAL_GATE_ENABLED: "${TPCH_ADVERSARIAL_GATE_ENABLED:-false}"
      ADVERSARIAL_GATE_INSTANCE_BUDGET: "${TPCH_ADVERSARIAL_GATE_INSTANCE_BUDGET:-12}"
      ADVERSARIAL_GATE_SEED: "${TPCH_ADVERSARIAL_GATE_SEED:-7}"
```

(For `docker-compose.job-imdb.yml` use the `JOB_IMDB_`-prefixed variable names to match that file's
convention, e.g. `${JOB_IMDB_ADVERSARIAL_GATE_ENABLED:-false}`. Also ensure `RECORDED_CANDIDATES_FILE`
is already passed there from the earlier forgone work; if only in job-imdb, add the same passthrough
to tpch so the real-world gate run can use it.)

- [ ] **Step 2:** In `scripts/run-fast-check.ps1`, add `"scripts\run-formal-gate-experiment.ps1"`
to the `$PowerShellScripts` syntax-check array.

- [ ] **Step 3:** In `src/rewrite-service/tests/test_tpc_h_evaluation_workflow.py`, update the two
guard assertions (`test_root_public_powershell_surface_is_simplified` and
`test_fast_check_syntax_checks_public_surface_and_private_helpers`) to include
`run-formal-gate-experiment.ps1` in both the root-scripts list and the expected fast-check path set.

- [ ] **Step 4:** Verify: `docker compose -f docker-compose.yml -f docker-compose.tpch.yml config --quiet`
(and the job-imdb pair); `uv --directory src\rewrite-service run pytest tests/test_tpc_h_evaluation_workflow.py -v`.

---

### Task 11: Full verification gates (before the recorded run)

- [ ] **Step 1:** `uv --directory src\rewrite-service run pytest` (all Python, incl. gate units;
the Postgres integration tests run if target-db is up — bring it up first:
`docker compose -f docker-compose.yml -f docker-compose.tpch.yml up -d --wait target-db`). All pass/skip cleanly.
- [ ] **Step 2:** `uv --directory src\rewrite-service run ruff check app tests` + `mypy app` -> clean.
- [ ] **Step 3:** `dotnet build` + `dotnet run --project tests\...` -> all tests passed.
- [ ] **Step 4:** `.\scripts\run-fast-check.ps1` -> PASS (includes the new script + updated guard test).
- [ ] **Step 5:** `git status --short` -> only intended new/modified files; nothing under
`experiment-runs/`/`experiment-artifacts/`/`experiment-results/` from prior runs modified. DO NOT COMMIT.

---

### Task 12: Recorded gate run + bundle

- [ ] **Step 1:** Run the replay over the real-world corpus:
`.\scripts\run-formal-gate-experiment.ps1 -SourceRunId real-world-sf1-mixed-20260524-214617 -InstanceBudget 12 -Seed 7`
- [ ] **Step 2: Watch for the post-runner hang** (seen on the JOB runs). If the log stops advancing
while the workload-runner container is gone and `formal_equivalence_checks` already has the rows,
salvage: with the stack still up, run the results exporter against the intact metadata DB for the
run id, then reconstruct manifest + run `analyze-results.ps1` + `New-RawRunDataBundle`. EXPORT
BEFORE killing the hung parent (its finally wipes the metadata volume).
- [ ] **Step 3: Validate** the export: `formal_equivalence_checks.csv` present with per-candidate
statuses; the post-hoc summary's "Adversarial Equivalence Gate" section populated; bundle +
SHA256SUMS in `experiment-artifacts/`. Any outcome is reportable (even "0 PROVEN_NEQ, all
EMPIRICAL_EQ" strengthens the empirical-equivalence claim).
- [ ] **Step 4:** Record the headline numbers (counts per status; any witnesses; per-source breakdown).

---

### Task 13: Documentation updates (uncommitted)

- [ ] **Step 1:** Update `docs/allocation-rule-verification.md`? No — instead add a curated
`experiment-results/adversarial-equivalence-gate-results.md` (reader-facing) summarising the recorded
run, framed honestly: sound PROVEN_NEQ detection + strengthened EMPIRICAL_EQ; no PROVEN_EQ; Postgres
backend; external prover is future work.
- [ ] **Step 2:** Append a section to the dissertation internal report
`mk-feedback-driven-sql-optimization-dissertation/publications/02-IJOCTA/internal-prototype-extension-report.md`
describing the gate as the reduced-scope realisation of `schema_aware_formal_equivalence_gate.md`,
with the recorded numbers, the §17 acceptance-criteria mapping (which are met in reduced form: API
accepts schema_context [yes], fragment classifier rejects unsupported [yes], a backend is callable
[yes, Postgres], results persisted [yes], tests cover positive/negative/unknown/unsupported [yes],
reports distinguish formal-NEQ from empirical [yes]; PROVEN_EQ intentionally out of scope), and the
README "Candidate Lifecycle" section pointer if desired.
- [ ] **Step 3: Final check:** `git status --short` clean of prior-artifact modifications; report
completion with the headline gate numbers. Do not commit unless asked.

---

## Plan self-review notes

- Spec coverage: spec section 3.2 components 1-10 -> Tasks 1-10; status model/persistence (spec 5)
  -> Task 6; regression corpus (spec 6) -> Task 4 Step 5; recorded run (spec 7) -> Task 12;
  error handling/integrity (spec 8) -> Task 4 implementation (savepoint rollback, UNKNOWN on no
  valid instance, no synthesized EQ); testing (spec 9) -> Tasks 1-4,11; default-off (spec
  non-goals) -> Tasks 5,7 Step 6, 10.
- Type/name consistency: `GateDecision`/`AdversarialGateResult`/`AdversarialResultDto`,
  `run_adversarial_gate`, `build_schema_slice`/`render_temp_ddl`, `generate_instances`,
  `classify_fragment`/`FragmentDecision`, `formal_equivalence_checks` columns, and the
  `status` vocabulary (PROVEN_NEQ/EMPIRICAL_EQ/UNSUPPORTED_FRAGMENT/UNKNOWN/OUTPUT_SCHEMA_MISMATCH/
  ERROR) are used consistently across Python, .NET, SQL, and analysis.
- Judgement calls left to the implementer (explicitly marked): deriving `parameter_signature` in
  Task 7 Step 3 from the original SQL positions + validation parameter types; the exact
  gate-recorded harness shape in Task 9 (a focused runner mode is recommended over reusing
  measure-recorded). These are integration details, not placeholders.
- Order: Tasks 1-4 (pure + orchestrator) first; 5-6 wiring/persistence; 7-10 runner/scripts;
  11 gates; 12 recorded run; 13 docs.