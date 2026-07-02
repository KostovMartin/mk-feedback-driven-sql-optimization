# Controlled Post-Hoc Analysis

Input directory: `experiment-runs/real-world-evaluation/real-world-sf1-mixed-unraid-20260701-090642`

Generated at: 2026-07-01T10:25:38.5867209Z

## Run Provenance

| Field | Value |
|-------|-------|
| Run ID | real-world-sf1-mixed-unraid-20260701-090642 |
| Candidate source | mixed |
| Model | qwen3.6:35b-a3b-q4_K_M |
| Scale factor | 1 |
| Workload manifest | /app/tpch/real-world/real-world-mixed-corpus.json |
| Search parameter sets/query | 70 |
| Held-out parameter sets/query | 30 |
| Benchmark iterations | 1 |
| Minimum promotion pairs | 30 |
| Promotion alpha | 0.05 |
| Promotion improvement threshold % | 2.0 |

## Integrity

| Metric | Value |
|--------|-------|
| Benchmark rows | 540 |
| Valid pairs | 270 |
| Invalid pairs | 0 |
| Search pairs | 240 |
| Held-out pairs | 30 |
| Workload case rows | 10 |

## Workload Outcomes

| Status / outcome | Cases | Generated | Returned | Safety-passed | Search pairs | Held-out pairs | Failures |
|------------------|-------|-----------|----------|---------------|--------------|----------------|----------|
| completed / held_out_completed | 1 | 1 | 1 | 1 | 30 | 30 | 0 |
| completed / candidate_pool | 7 | 9 | 9 | 9 | 210 | 0 | 0 |
| completed / no_candidate | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| completed / no_validated_candidate | 1 | 1 | 1 | 1 | 0 | 0 | 0 |

## Candidate Funnel

| Stage | Count |
|-------|-------|
| Workload cases | 10 |
| Invocations | 10 |
| Candidates generated from workload cases | 12 |
| Candidates returned from workload cases | 11 |
| Candidates rejected from workload cases | 1 |
| Candidates after dedup from workload cases | 11 |
| Candidates after safety from workload cases | 11 |
| Candidate rows recorded | 11 |
| Safe candidates | 10 |
| Semantically validated candidates | 10 |
| Semantically failed candidates | 1 |
| Promoted candidates | 1 |
| Candidates rejected with reason | 0 |

## Candidate Source Breakdown

| Source | Detail | Candidates | Safe | Validated | Failed | Promoted | Validation rate % | Promotion rate % | Rejection reasons |
|--------|--------|------------|------|-----------|--------|----------|-------------------|------------------|-------------------|
| llm | llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 9 | 8 | 8 | 1 | 1 | 88.89 | 11.11 |  |
| rule | rule:in_to_exists | 1 | 1 | 1 | 0 | 0 | 100.00 | 0.00 |  |
| rule | rule:redundant_group_by_elimination | 1 | 1 | 1 | 0 | 0 | 100.00 | 0.00 |  |

## Search-Phase Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Promotion status |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|------------------|
| real_world_rw_01_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 104.86 | 36.54 | 65.15 | 0.000000 | 58.31 to 72.47 | promoted |
| real_world_rw_02_parameterized | rule:rule:in_to_exists | 30 | 47.00 | 37.47 | 20.28 | 0.327719 | -18.05 to 51.24 | pool |
| real_world_rw_03_parameterized | rule:rule:redundant_group_by_elimination | 30 | 182.22 | 180.74 | 0.81 | 0.306003 | -2.01 to 2.69 | pool |
| real_world_rw_04_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 94.40 | 159.25 | -68.71 | 1.000000 | -74.77 to -67.25 | pool |
| real_world_rw_05_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 351.36 | 347.61 | 1.07 | 0.917908 | -2.04 to 1.77 | pool |
| real_world_rw_07_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 264.49 | 264.46 | 0.01 | 0.686827 | -1.87 to 1.04 | pool |
| real_world_rw_08_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 373.17 | 369.17 | 1.07 | 0.088596 | -1.62 to 3.54 | pool |
| real_world_rw_10_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 350.93 | 384.68 | -9.62 | 0.914701 | -65.66 to 18.89 | pool |

## Held-Out Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Decision | Result |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|----------|--------|
| real_world_rw_01_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 96.74 | 34.99 | 63.83 | 0.000000 | 57.85 to 71.99 | promote | positive pilot evidence |

## Promoted Query Text

### real_world_rw_01_parameterized

| Field | Value |
|-------|-------|
| Candidate ID | af792bef-6676-4156-9074-085cd10c97fe |
| Template fingerprint | 8389a004eea95458ea560aed44b0759e45fb3b8fb41892d7cc67bdf9f513680c |
| Query file | rw_01.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT
  o.o_orderkey,
  o.o_totalprice,
  (SELECT c.c_name FROM customer c WHERE c.c_custkey = o.o_custkey) AS customer_name,
  (
    SELECT n.n_name
    FROM nation n
    JOIN customer c2 ON c2.c_nationkey = n.n_nationkey
    WHERE c2.c_custkey = o.o_custkey
  ) AS nation_name
FROM orders o
WHERE o.o_orderdate >= $1::date
  AND o.o_orderdate < $2::date;

``

Promoted SQL:

``sql
SELECT
  o.o_orderkey,
  o.o_totalprice,
  c.c_name AS customer_name,
  n.n_name AS nation_name
FROM orders o
JOIN customer c ON c.c_custkey = o.o_custkey
JOIN nation n ON n.n_nationkey = c.c_nationkey
WHERE o.o_orderdate >= $1::date
  AND o.o_orderdate < $2::date;
``

## H1 Improvement

Attempted templates used for hit-rate denominator: 10

| Workload | Pairs | Held-out improvement % | p-value | 95% bootstrap CI % | Result |
|----------|-------|------------------------|---------|--------------------|--------|
| real_world_rw_01_parameterized | 30 | 63.83 | 0.000000 | 57.85 to 71.99 | positive pilot evidence |

## Equivalence Evidence

| Metric | Value |
|--------|-------|
| Equivalence checks | 11 |
| Passed checks | 10 |
| Failed checks | 1 |

| Method | Passed | Checks | Rows compared total | Rows compared median | Median execution ms |
|--------|--------|--------|---------------------|----------------------|---------------------|
| full_comparison | True | 10 | 244297 | 32359 | 1216.89 |
| full_comparison | False | 1 | 28 | 28 | 6.41 |

Failed equivalence checks:

| Candidate | Method | Check type | Original rows | Candidate rows | Rows compared | Mismatch detail |
|-----------|--------|------------|---------------|----------------|---------------|-----------------|
| 63e0b1e0-17cf-4409-ac83-08add05f48e2 | full_comparison | initial | 28 | 27 | 28 | {"reason": "row_multiset_mismatch", "only_in_original": [["int:1375842", "date:1996-11-11", "date:1996-09-28"]], "only_in_candidate": []} |

## Negative and Null Outcomes

Workload cases that did not produce a promoted outcome:

| Workload | Status / outcome | Failure stage | Failure reason | Generated | Returned | Safety-passed | Benchmark pairs |
|----------|------------------|---------------|----------------|-----------|----------|---------------|-----------------|
| real_world_rw_01_parameterized | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_02_parameterized | completed / candidate_pool |  |  | 2 | 2 | 2 | 30 |
| real_world_rw_03_parameterized | completed / candidate_pool |  |  | 2 | 2 | 2 | 30 |
| real_world_rw_04_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_05_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_06_parameterized | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| real_world_rw_07_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_08_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_09_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| real_world_rw_10_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |

Rejected, failed, demoted, or evicted candidates:

| Candidate | Template | Source | Semantic status | Promotion status | Rejection reason |
|-----------|----------|--------|-----------------|------------------|------------------|
| 63e0b1e0-17cf-4409-ac83-08add05f48e2 | a85e835a1423dec3217d4271c4f21e8ac8da6e0760c74391038023512628455d | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |

## Monitoring Evidence

| Metric | Value |
|--------|-------|
| Monitoring enabled | False |
| Metrics path |  |
| Metrics files | not captured |

## H2-H5 Status

| Hypothesis | Status | Reason |
|------------|--------|--------|
| H2 convergence | not_estimated | Convergence requires repeated non-deterministic invocations and a growing candidate pool. |
| H3 empirical regret | partial_evidence_available | Empirical regret needs multiple benchmark-selection rounds over at least two validated candidates per template. |
| H4 model scale | candidate_source_summary_available | Model-scale claims require comparable local model runs at a fixed invocation budget. |
| H5 complementarity | not_estimated | Complementarity needs EXPLAIN/plan evidence and optional PostgreSQL planner-toggle probes. |

This report is a post-hoc analysis artifact. It does not turn a controlled pilot into a public benchmark result.

## Statistical Analysis Configuration

| Setting | Value |
| --- | --- |
| Bootstrap variant | percentile (resample pairs with replacement) |
| Bootstrap resamples (B) | 2000 |
| Bootstrap seed policy | fixed seed 8675309, single shared System.Random |
| Confidence level | 95% (2.5th / 97.5th percentiles) |
| Paired test | one-sided Wilcoxon signed-rank (exact), alpha = 0.05 |
| Practical threshold (theta) | 2% |
| Reference | docs/statistical-analysis-configuration.md |
