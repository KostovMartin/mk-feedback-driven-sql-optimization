# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a standalone DuckDB JOB/IMDB target by copying the already-loaded PostgreSQL target.

The JOB/IMDB CSV dump uses backslash-escaped quotes that DuckDB's CSV reader does not unescape
cleanly. Rather than re-parse the CSVs, this loader copies the tables straight out of the
PostgreSQL target database (which the data-loader has already populated from those CSVs) via
DuckDB's postgres extension. That guarantees the DuckDB target holds byte-identical data to the
PostgreSQL runs, which is what makes the cross-engine comparison valid.

Env:
  TARGET_DB_HOST/PORT/NAME/USER/PASSWORD   PostgreSQL source (defaults: target-db/5432/tpch/postgres)
  DUCKDB_TARGET_PATH                        output file (default "/data/imdb.duckdb")
  TPCH_FORCE_GENERATE                       rebuild even if the file exists (default "false")
"""
from __future__ import annotations

import os

import duckdb

# Standard JOB/IMDB schema; every table is keyed by a single integer `id`.
TABLES = (
    "aka_name", "aka_title", "cast_info", "char_name", "comp_cast_type",
    "company_name", "company_type", "complete_cast", "info_type", "keyword",
    "kind_type", "link_type", "movie_companies", "movie_info", "movie_info_idx",
    "movie_keyword", "movie_link", "name", "person_info", "role_type", "title",
)


def main() -> int:
    host = os.environ.get("TARGET_DB_HOST", "target-db")
    port = os.environ.get("TARGET_DB_PORT", "5432")
    name = os.environ.get("TARGET_DB_NAME", "tpch")
    user = os.environ.get("TARGET_DB_USER", "postgres")
    password = os.environ.get("TARGET_DB_PASSWORD", "postgres")
    target_path = os.environ.get("DUCKDB_TARGET_PATH", "/data/imdb.duckdb")
    force = os.environ.get("TPCH_FORCE_GENERATE", "false").lower() in {"1", "true", "yes", "on"}

    if os.path.exists(target_path) and not force:
        print(f"DuckDB JOB/IMDB target {target_path} already exists; skipping (set TPCH_FORCE_GENERATE=true to rebuild).")
        return 0

    os.makedirs(os.path.dirname(target_path) or ".", exist_ok=True)
    if os.path.exists(target_path):
        os.remove(target_path)

    dsn = f"host={host} port={port} dbname={name} user={user} password={password}"
    print(f"Building DuckDB JOB/IMDB target at {target_path} from PostgreSQL {host}:{port}/{name}.")
    con = duckdb.connect(target_path)
    try:
        con.execute("INSTALL postgres")
        con.execute("LOAD postgres")
        con.execute(f"ATTACH '{dsn}' AS pg (TYPE postgres, READ_ONLY)")
        for table in TABLES:
            con.execute(f"CREATE TABLE {table} AS SELECT * FROM pg.public.{table}")
            rows = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            print(f"  copied {table}: {rows} rows")
        con.execute("DETACH pg")
        # Primary keys so schema introspection reports them (best-effort; never fatal).
        for table in TABLES:
            try:
                con.execute(f"ALTER TABLE {table} ADD CONSTRAINT {table}_pkey PRIMARY KEY (id)")
            except Exception as exc:  # noqa: BLE001 - PKs are advisory metadata, not correctness
                print(f"  skip pk {table}: {str(exc)[:80]}")
        table_count = con.execute(
            "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'main'"
        ).fetchone()[0]
    finally:
        con.close()

    print(f"DuckDB JOB/IMDB target built: {table_count} tables at {target_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
