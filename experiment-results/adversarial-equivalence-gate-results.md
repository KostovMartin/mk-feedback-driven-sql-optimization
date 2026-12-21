# Schema-Aware Adversarial Equivalence Gate — Summary Across Three Recorded Runs

> **Status: future work / exploratory.** This gate does not change the paper's lifecycle claims and
> is not a delivered contribution. The activation lifecycle stands on the empirical result-set check
> alone; formal equivalence verification is a separate, forward direction. These runs are reported
> as evidence that the direction is feasible — the gate is sound for *non-equivalence* (`PROVEN_NEQ`)
> only and never asserts `PROVEN_EQ`. In the manuscript the formal-gate material is compressed and
> marked design-only.

Curated, reader-facing summary of **three** recorded runs of a second-line equivalence check for
rewrite candidates: a PostgreSQL-backed adversarial gate that searches for a synthetic database
instance on which an original query and a candidate rewrite disagree. The gate complements the
existing empirical check (full result-set comparison on the configured data and parameters); it
does not replace it. The three runs use seeds 7, 13, and 23 at a fixed instance budget of 12 over
the same candidate set, so the comparison isolates the effect of the adversarial random seed. All
values are from recorded runs; nothing is synthesized. Raw evidence is in the run-data bundles
under `experiment-artifacts/` (with SHA256SUMS, all verified); machine-readable per-run exports are
produced locally under `experiment-runs/` (gitignored). This is a research-prototype evaluation,
not a production claim; the language model is a candidate proposer only.

Per-run records:
[seed 7](adversarial-gate-run-20260614-150030-seed7.md) ·
[seed 13](adversarial-gate-run-20260614-153025-seed13.md) ·
[seed 23](adversarial-gate-run-20260614-153138-seed23.md).

## What the gate does

For an `(original, candidate)` pair the gate:

1. Checks both queries lie in a supported fragment (single read-only `SELECT`; no window
   functions, recursive CTEs, volatile functions, `LIMIT`/`OFFSET` without a deterministic
   `ORDER BY`, or schema-qualified names that cannot be temp-shadowed). Out-of-fragment pairs are
   reported `UNSUPPORTED_FRAGMENT` and not judged.
2. Builds a schema slice (referenced tables plus their foreign-key closure) and, inside a
   rolled-back transaction, creates `TEMP` tables that shadow the real tables via `pg_temp`
   search-path precedence. The real data is never read and never mutated.
3. Generates a budget of constraint-respecting synthetic instances (empty, single-row, duplicate,
   all-nullable-null, boundary, and one selective-NULL instance per nullable column) and runs both
   queries on each, binding parameter values synthesized from the parameter types.
4. Bag-compares the two result sets per instance. The first disagreement yields `PROVEN_NEQ` with
   a concrete witness; if every instance agrees, the verdict is `EMPIRICAL_EQ`.

### What the verdicts mean (soundness)

- `PROVEN_NEQ` is **sound**: a witnessing instance is an executable counterexample, so the rewrite
  is genuinely non-equivalent.
- `EMPIRICAL_EQ` means the candidate survived every adversarial instance in the budget. It
  strengthens confidence but is **not** a proof of equivalence; the gate never emits `PROVEN_EQ`.
- The gate is **default-off** and supplementary: when disabled (the default) the validation path
  is byte-identical to before, and any in-gate failure degrades to a recorded verdict
  (`UNSUPPORTED_FRAGMENT` or `ERROR`) rather than disturbing the empirical check.

## The three runs at a glance

All three replay the 11 candidates marked `validated` (already passed full result-set comparison on
real data) in the provenance run `real-world-sf1-mixed-20260524-214617`, at instance budget 12,
PostgreSQL 18.3. No benchmarking, no activation — formal-equivalence evidence only.

| Run ID | Seed | `EMPIRICAL_EQ` | `PROVEN_NEQ` | `UNSUPPORTED_FRAGMENT` | Gate time (8 gated) |
|---|---|---|---|---|---|
| `real-world-formal-gate-20260614-150030` | 7 | 7 | 1 | 3 | 519 ms |
| `real-world-formal-gate-20260614-153025` | 13 | 7 | 1 | 3 | 577 ms |
| `real-world-formal-gate-20260614-153138` | 23 | 7 | 1 | 3 | 551 ms |

### Cross-run stability

The verdicts are **identical across all three seeds**, candidate by candidate:

| Candidate | seed 7 | seed 13 | seed 23 |
|---|---|---|---|
| rw_01 | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` |
| rw_02 (×2) | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` |
| rw_03 (×2) | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` |
| rw_04 | **`PROVEN_NEQ`** | **`PROVEN_NEQ`** | **`PROVEN_NEQ`** |
| rw_05 | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` |
| rw_07 | `UNSUPPORTED_FRAGMENT` | `UNSUPPORTED_FRAGMENT` | `UNSUPPORTED_FRAGMENT` |
| rw_08 | `UNSUPPORTED_FRAGMENT` | `UNSUPPORTED_FRAGMENT` | `UNSUPPORTED_FRAGMENT` |
| rw_09 | `UNSUPPORTED_FRAGMENT` | `UNSUPPORTED_FRAGMENT` | `UNSUPPORTED_FRAGMENT` |
| rw_10 | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` | `EMPIRICAL_EQ` |

The rw_04 refutation reproduces under every seed with the same witness shape. This is expected and
reassuring: the refuting instance is *structural* (a duplicate row), and the duplicate, empty,
boundary, and per-column-NULL instances are generated deterministically regardless of seed, so the
seed perturbs only secondary value/foreign-key choices. Fragment classification is seed-independent
by construction, so the three `UNSUPPORTED_FRAGMENT` verdicts are likewise constant. Only the gate
wall-clock varies run to run (519–577 ms), as expected.

## The refutation (rw_04): a non-equivalence the empirical check missed

The headline result, identical in all three runs. The baseline query is

```sql
SELECT DISTINCT s.s_name, s.s_address, s.s_phone
FROM supplier s
JOIN partsupp ps ON s.s_suppkey = ps.ps_suppkey
JOIN part p ON ps.ps_partkey = p.p_partkey
WHERE p.p_type LIKE $1::text;
```

The LLM candidate (`qwen3.6:35b-a3b-q4_K_M`) rewrites the join-and-`DISTINCT` into an existence
test:

```sql
SELECT s.s_name, s.s_address, s.s_phone
FROM supplier s
WHERE EXISTS (
  SELECT 1 FROM partsupp ps JOIN part p ON ps.ps_partkey = p.p_partkey
  WHERE ps.ps_suppkey = s.s_suppkey AND p.p_type LIKE $1::text);
```

`EXISTS` removes the join-fan-out, so it deduplicates **by supplier row**. The original `DISTINCT`
deduplicates **by the projected columns** `(s_name, s_address, s_phone)`. These differ whenever two
distinct suppliers share the same name, address, and phone: the original emits one row, the
candidate emits two. The gate's witness is exactly that instance — two suppliers (keys 1 and 3)
with identical `(s_name, s_address, s_phone)`, both matching the predicate — and the candidate
returns the shared row once more than the original (`only_in_candidate = [["v1","v1","v1"]]`,
`only_in_original = []`).

This candidate had been marked `validated` in the provenance run because real TPC-H supplier rows
have unique names, so the empirical full-row comparison never exercised the distinguishing case.
The adversarial gate constructs that case directly and refutes the rewrite — across all three
seeds. It is a true positive, verified by hand; it is the gate's reason to exist.

### Out-of-fragment cases (rw_07, rw_08, rw_09)

Reported `UNSUPPORTED_FRAGMENT` in every run — the gate declines pairs it cannot model soundly
rather than guessing. These remain covered by the empirical check.

## Reproduce

```
.\scripts\reproduction\formal-gate\run-formal-gate-experiment.ps1 -SourceRunId real-world-sf1-mixed-20260524-214617 -InstanceBudget 12 -Seed 7
.\scripts\reproduction\formal-gate\run-formal-gate-experiment.ps1 -SourceRunId real-world-sf1-mixed-20260524-214617 -InstanceBudget 12 -Seed 13
.\scripts\reproduction\formal-gate\run-formal-gate-experiment.ps1 -SourceRunId real-world-sf1-mixed-20260524-214617 -InstanceBudget 12 -Seed 23
```

Each run writes per-candidate verdicts to the `formal_equivalence_checks` table, exported as
`formal_equivalence_checks.csv` (with the witness for `PROVEN_NEQ`) and summarized in
`formal_gate_summary.md` and the post-hoc `controlled_hypothesis_summary.md`. Raw evidence is the
three bundles under `experiment-artifacts/` (`…-150030-`, `…-153025-`, `…-153138-raw-run-data.zip`,
each with a verified SHA256SUMS).

## Scope and caveats

- Equivalence remains result-set (bag) equivalence; ordering is only enforced when the outer query
  has an `ORDER BY`. `EMPIRICAL_EQ` is bounded-search confidence, not a proof.
- The supported fragment is deliberately narrow; coverage (8/11 here) is reported, never inflated.
- Synthetic instances are small and constraint-respecting; they target structural disagreements
  (duplicates, NULL semantics, anti-join vs `NOT IN`), not data-distribution-specific behavior.
  This is also why the three seeds agree: the decisive instances are structural, not random.
- The gate runs against synthetic temp tables in a rolled-back transaction; it never reads or
  modifies the evaluated database's real data.
