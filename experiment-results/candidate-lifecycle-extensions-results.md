# Candidate Lifecycle Extensions: Drift Monitoring, Budgeted Selection, and Forgone-Improvement Sampling

Curated, reader-facing interpretation of the runs that extend the candidate lifecycle
beyond a single activation decision: a post-activation monitoring stage that can demote a
regressed candidate, a selection step that chooses among several measured candidates, and a
measurement-only re-check of candidates that were validated but never benchmarked. It also
records the supporting configuration lookups. All values are from recorded runs; nothing is
synthesized. Raw evidence is in the run-data bundles under `experiment-artifacts/` (with
SHA256SUMS); machine-readable per-run exports are produced locally under `experiment-runs/`
(gitignored). These are research-prototype evaluations, not production claims; the language
model is a candidate proposer only, and equivalence is empirical result-set equivalence over
the configured data and parameters.

## 1. Drift monitoring and demotion of an activated candidate (run `drift-rules-m-20260612-221215`)

Exercises the `Activated -> Monitored -> Demoted` transition, fallback restoration, and
revalidation with a live CUSUM detector over paired re-measurements (TPC-H SF1; tau=10
executions, k=1.0, h=4.0, m=30 pairs/batch, 3 executions averaged per measurement).

- Activation: confirmed improvement 65.8% (baseline 334.44 ms, candidate 114.29 ms,
  p = 9.3e-10); the candidate is a directly supplied (seeded) FILTER rewrite of a
  three-independent-subquery baseline.
- Drift onset: after batch 3, via `CREATE INDEX rw_drift_shipmode_ix ON lineitem
  (l_shipmode, l_shipdate, l_extendedprice)` (a recorded physical-design change).
- Detection: batch 4 (delay = 1 batch / 70 executions); post-drift batch improvement
  -74.5% (candidate slower than baseline), CUSUM S = 139.4 > h = 4.
- Response: candidate demoted, original query restored as fallback, post-restoration
  check recorded, then candidate revalidated to the candidate pool.
- Cumulative excess runtime incurred between onset and restoration: 431.15 ms, equal to
  the Proposition 2 bound 431.15 ms (per-execution excess Delta = 10.78 ms); the bound is
  tight because detection occurred on the first re-measurement after onset.
- Negative control (a parallel return-flag scenario the drift index does not cover):
  monitored over 10 batches, CUSUM never signalled, `monitor_ok`.

Scope note: the index-sensitive deterministic rule families (column-prune, alternate-order
join) are no-ops to the PostgreSQL planner (projection pushdown; join reordering below the
collapse limit), so a rule-generated, index-reversible improvement is not achievable on
PostgreSQL at SF1 or SF10. The drift run therefore uses a seeded candidate as a controlled
fixture; it substantiates the monitoring mechanism, not a spontaneously drifting rule candidate.

## 2. Choosing among several measured candidates (run `job-imdb-budget2-20260612-223257`)

JOB/IMDB subset of 54 templates that had both a validated rule candidate and a validated
LLM candidate in the recorded run `job-imdb-mixed-20260523-101959`; per-template
measurement budget = 2, fixed-literal 30-pair methodology.

- All 54 templates measured two candidates each; the selection argmax was exercised on all 54.
- 7 templates were promoted by the argmax; in 5 of those 7 the budget-1 single-slot
  allocation would have selected differently (or promoted nothing).
- Example (`job_imdb_9c`): the first-admitted rule candidate measured -0.35% (infeasible),
  while the alternate-order variant measured +19.94% (feasible); the argmax selected the
  alternate-order candidate, whereas the budget-1 allocation would have spent its slot on
  the infeasible candidate and promoted nothing.
- This shows the selection is a real maximization once more than one candidate is measured,
  not feasibility confirmation of a single candidate.

Accuracy note: the two measured candidates per case were the two deterministic join-rule
variants (rule candidates precede the LLM candidate in admission order, so budget = 2 did
not reach the LLM). The argmax is over rule rewrites; a rule-vs-LLM comparison would require
a larger budget or a different admission policy.

## 3. Measuring validated-but-never-benchmarked candidates (run `job-imdb-forgone-20260613-090152`)

Seeded random sample (seed 424242) of 20 never-measured validated candidates from run
`job-imdb-mixed-20260523-101959`, re-measured with the standard 30-pair methodology;
promotion disabled (measurement only).

- 19 of 20 measured (1 candidate raised an exception under measurement, reported as such).
- 6 of 19 reached the >= 2% effect threshold; 2 of 19 satisfied both the effect and the
  one-sided paired test (alpha = 0.05); the remainder were neutral or negative.
- Interpretation: the improvement left on the table by measuring only a subset is small,
  supporting the budgeted-measurement design (most unmeasured candidates were not
  confirmable improvements).

## 4. Supporting configuration lookups

- Bootstrap: percentile bootstrap, B = 2000 resamples, fixed seed 8675309
  (`scripts/lib/analyze-results.ps1`; see `docs/statistical-analysis-configuration.md`).
- Allocation rule: the per-case measurement slot is assigned by the deterministic
  initial-pull-by-creation-order path of the bandit (earliest-created unpulled arm, with
  rule candidates created before the LLM candidate) at one optimizer round - not Thompson
  sampling and not a configured rule-family priority. See `docs/allocation-rule-verification.md`.
- TPC-H Q10 plans: recorded EXPLAIN plans for the original and promoted rewrite are in
  `experiment-results/tpch-q10-explain-plans.md` (original 240.058 ms, promoted 172.260 ms).

## Recorded-run bundles

- `experiment-artifacts/drift-rules-m-20260612-221215-raw-run-data.zip`
- `experiment-artifacts/job-imdb-budget2-20260612-223257-raw-run-data.zip`
- `experiment-artifacts/job-imdb-forgone-20260613-090152-raw-run-data.zip`

Each has a matching `*-SHA256SUMS.txt`.
