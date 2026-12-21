# Adversarial Equivalence Gate — Run `real-world-formal-gate-20260614-150030` (seed 7)

One of three recorded gate runs (seeds 7, 13, 23) over the same candidate set; see
[adversarial-equivalence-gate-results.md](adversarial-equivalence-gate-results.md) for the
cross-run summary and the method description. All values are from this recorded run; nothing is
synthesized.

## Configuration

| Field | Value |
|---|---|
| Run ID | `real-world-formal-gate-20260614-150030` |
| Source (provenance) run | `real-world-sf1-mixed-20260524-214617` |
| Candidates replayed | 11 (all marked `validated` in the provenance run) |
| Instance budget | 12 |
| Seed | 7 |
| Engine | PostgreSQL 18.3 |
| Mode | gate-recorded (no benchmarking, no activation) |

## Verdicts

| Verdict | Count | Candidates |
|---|---|---|
| `EMPIRICAL_EQ` (survived all 12 instances) | 7 | rw_01, rw_02 (×2), rw_03 (×2), rw_05, rw_10 |
| `PROVEN_NEQ` (refuted by counterexample) | 1 | rw_04 |
| `UNSUPPORTED_FRAGMENT` (outside fragment) | 3 | rw_07, rw_08, rw_09 |

8 of 11 candidates fell inside the supported fragment; of those, 7 were empirically equivalent and
1 was refuted. Total gate time 519 ms over the 8 gated candidates (max 108 ms per candidate).

### `PROVEN_NEQ`: rw_04

The candidate (LLM, `qwen3.6:35b-a3b-q4_K_M`) rewrites a `SELECT DISTINCT … JOIN …` baseline into
`… FROM supplier s WHERE EXISTS (…)` without `DISTINCT`. `EXISTS` deduplicates by supplier row;
`DISTINCT` deduplicates by the projected `(s_name, s_address, s_phone)`. The gate's witness is a
3-row instance with two distinct suppliers sharing those projected values, both matching the
predicate: the original returns the shared row once, the candidate twice
(`only_in_candidate = [["v1","v1","v1"]]`, refuted on the duplicate instance, 3 instances tried).
This rewrite passed the provenance run's real-data comparison only because real TPC-H supplier
names are unique. Full discussion in the cross-run summary.

## Evidence

- Per-candidate verdicts (with witness): `formal_equivalence_checks.csv` in the run export.
- Raw bundle: `experiment-artifacts/real-world-formal-gate-20260614-150030-raw-run-data.zip`
  (+ SHA256SUMS, verified OK).

## Reproduce

```
.\scripts\reproduction\formal-gate\run-formal-gate-experiment.ps1 -SourceRunId real-world-sf1-mixed-20260524-214617 -InstanceBudget 12 -Seed 7
```
