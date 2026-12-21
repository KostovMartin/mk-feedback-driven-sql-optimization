# DuckDB equivalence-validation fixtures

These files drive **Phase B** of `scripts/reproduction/duckdb/run-duckdb-smoke.ps1` — the part of the core loop the
stock rule corpus cannot reach. The canonical parameterized TPC-H queries trigger no rewrite
rules on *any* engine, so to exercise the equivalence path we inject hand-written, guaranteed
semantically-equivalent rewrites and let the runner validate + benchmark them on the DuckDB target.

- `duckdb-seeded-candidates.json` — equivalent rewrites for `q01.sql` and `q06.sql` (a single
  comparison flip each: `a <= b` ⇄ `b >= a`). Output columns/labels and parameter positions are
  preserved, so structural validation passes and empirical equivalence holds.
- `duckdb-seeded-manifest.json` — the 2-entry controlled manifest pairing those queries with their
  parameterized search parameter sets.

The DuckDB compose override (`docker-compose.duckdb.yml`) mounts this directory read-only at
`/app/duckdb-validation` in the workload-runner. Phase B sets `SEEDED_CANDIDATES_FILE` and the
manifest to these paths and points `QUERIES_PATH`/`PARAMETERS_PATH` at the generated parameterized
corpus (`/app/tpch/queries-parameterized`, `/app/tpch/parameters-parameterized`).

Expected outcome: each template reports `equivalence_passed = true`, benchmarks baseline vs.
candidate, and is **not** promoted (the rewrite is semantically identical, so there is no real
speedup) — which confirms the equivalence-on-DuckDB and benchmarking paths work end-to-end.
