# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a standalone DuckDB TPC-H target database file for the DuckDB engine path.

The optimizer's DuckDB target is an embedded, read-only `.duckdb` file mounted into both the
rewrite-service and the workload-runner. This one-shot loader generates TPC-H at the requested
scale factor via DuckDB's tpch extension and adds primary keys (so schema introspection reports
constraints), then leaves the file for the services to open read-only.

Env:
  TPCH_SCALE_FACTOR     scale factor (default "1")
  DUCKDB_TARGET_PATH    output file (default "/data/tpch.duckdb")
  TPCH_FORCE_GENERATE   rebuild even if the file exists (default "false")
"""
from __future__ import annotations

import os

import duckdb

# Same primary keys the PostgreSQL post-load applies, expressed as direct DuckDB DDL.
PRIMARY_KEYS = (
    "ALTER TABLE region ADD CONSTRAINT region_pkey PRIMARY KEY (r_regionkey)",
    "ALTER TABLE nation ADD CONSTRAINT nation_pkey PRIMARY KEY (n_nationkey)",
    "ALTER TABLE part ADD CONSTRAINT part_pkey PRIMARY KEY (p_partkey)",
    "ALTER TABLE supplier ADD CONSTRAINT supplier_pkey PRIMARY KEY (s_suppkey)",
    "ALTER TABLE partsupp ADD CONSTRAINT partsupp_pkey PRIMARY KEY (ps_partkey, ps_suppkey)",
    "ALTER TABLE customer ADD CONSTRAINT customer_pkey PRIMARY KEY (c_custkey)",
    "ALTER TABLE orders ADD CONSTRAINT orders_pkey PRIMARY KEY (o_orderkey)",
    "ALTER TABLE lineitem ADD CONSTRAINT lineitem_pkey PRIMARY KEY (l_orderkey, l_linenumber)",
)


def main() -> int:
    scale_factor = os.environ.get("TPCH_SCALE_FACTOR", "1")
    target_path = os.environ.get("DUCKDB_TARGET_PATH", "/data/tpch.duckdb")
    force = os.environ.get("TPCH_FORCE_GENERATE", "false").lower() in {"1", "true", "yes", "on"}

    if os.path.exists(target_path) and not force:
        print(f"DuckDB target {target_path} already exists; skipping (set TPCH_FORCE_GENERATE=true to rebuild).")
        return 0

    os.makedirs(os.path.dirname(target_path) or ".", exist_ok=True)
    if os.path.exists(target_path):
        os.remove(target_path)

    print(f"Building DuckDB TPC-H SF{scale_factor} target at {target_path}.")
    con = duckdb.connect(target_path)
    try:
        con.execute(f"CALL dbgen(sf = {scale_factor})")
        for statement in PRIMARY_KEYS:
            con.execute(statement)
        table_count = con.execute(
            "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'main'"
        ).fetchone()[0]
    finally:
        con.close()

    print(f"DuckDB target built: {table_count} tables at {target_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
