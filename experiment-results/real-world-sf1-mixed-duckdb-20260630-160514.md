# Controlled Post-Hoc Analysis

Input directory: `D:\mk-feedback-driven-sql-optimization\experiment-runs\real-world-evaluation\real-world-sf1-mixed-duckdb-20260630-160514`

Generated at: 2026-06-30T13:13:23.0345189Z

## Run Provenance

| Field | Value |
|-------|-------|
| Run ID | real-world-sf1-mixed-duckdb-20260630-160514 |
| Candidate source | mixed |
| Model | qwen3.6:35b-a3b-q4_K_M |
| Scale factor | 1 |
| Workload manifest | /app/tpch/real-world/real-world-mixed-corpus.json |
| Search parameter sets/query | 70 |
| Held-out parameter sets/query | 30 |
| Benchmark iterations | 5 |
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
| completed / candidate_pool | 7 | 9 | 9 | 9 | 210 | 0 | 0 |
| completed / no_candidate | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| completed / no_validated_candidate | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| completed / held_out_completed | 1 | 1 | 1 | 1 | 30 | 30 | 0 |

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
| real_world_rw_01_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 14.53 | 15.55 | -7.07 | 0.984508 | -19.37 to 10.08 | pool |
| real_world_rw_02_parameterized | rule:rule:in_to_exists | 30 | 21.34 | 127.62 | -498.07 | 1.000000 | -507.21 to -486.00 | pool |
| real_world_rw_03_parameterized | rule:rule:redundant_group_by_elimination | 30 | 31.06 | 30.63 | 1.39 | 0.003320 | 0.58 to 9.60 | pool |
| real_world_rw_04_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 10.38 | 11.26 | -8.43 | 1.000000 | -11.44 to -6.46 | pool |
| real_world_rw_05_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 36.19 | 36.45 | -0.72 | 0.213977 | -3.41 to 1.41 | pool |
| real_world_rw_07_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 6.87 | 6.88 | -0.14 | 0.803475 | -10.15 to 3.04 | pool |
| real_world_rw_08_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 27.89 | 27.62 | 0.96 | 0.000010 | 0.04 to 1.76 | pool |
| real_world_rw_10_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 29.50 | 13.29 | 54.93 | 0.000000 | 54.30 to 55.80 | promoted |

## Held-Out Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Decision | Result |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|----------|--------|
| real_world_rw_10_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 29.69 | 13.31 | 55.16 | 0.000000 | 54.43 to 56.17 | promote | positive pilot evidence |

## Promoted Query Text

### real_world_rw_10_parameterized

| Field | Value |
|-------|-------|
| Candidate ID | 94f82ffc-d3a6-4118-90c8-c082cf7e2be5 |
| Template fingerprint | 243dcefdc17956d7008f1f26a83232dda7aee875081453bd08661d7ccdb7ea81 |
| Query file | rw_10.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT
  (
    SELECT SUM(l_extendedprice)
    FROM lineitem
    WHERE l_shipmode = $1::text
      AND l_shipdate >= $4::date
      AND l_shipdate < $5::date
  ) AS mode1_revenue,
  (
    SELECT SUM(l_extendedprice)
    FROM lineitem
    WHERE l_shipmode = $2::text
      AND l_shipdate >= $4::date
      AND l_shipdate < $5::date
  ) AS mode2_revenue,
  (
    SELECT SUM(l_extendedprice)
    FROM lineitem
    WHERE l_shipmode = $3::text
      AND l_shipdate >= $4::date
      AND l_shipdate < $5::date
  ) AS mode3_revenue;

``

Promoted SQL:

``sql
SELECT
  SUM(CASE WHEN l_shipmode = $1::text THEN l_extendedprice END) AS mode1_revenue,
  SUM(CASE WHEN l_shipmode = $2::text THEN l_extendedprice END) AS mode2_revenue,
  SUM(CASE WHEN l_shipmode = $3::text THEN l_extendedprice END) AS mode3_revenue
FROM lineitem
WHERE l_shipdate >= $4::date
  AND l_shipdate < $5::date;
``

## H1 Improvement

Attempted templates used for hit-rate denominator: 10

| Workload | Pairs | Held-out improvement % | p-value | 95% bootstrap CI % | Result |
|----------|-------|------------------------|---------|--------------------|--------|
| real_world_rw_10_parameterized | 30 | 55.16 | 0.000000 | 54.43 to 56.17 | positive pilot evidence |

## Equivalence Evidence

| Metric | Value |
|--------|-------|
| Equivalence checks | 11 |
| Passed checks | 10 |
| Failed checks | 1 |

| Method | Passed | Checks | Rows compared total | Rows compared median | Median execution ms |
|--------|--------|--------|---------------------|----------------------|---------------------|
| full_comparison | True | 10 | 244297 | 32359 | 248.71 |
| full_comparison | False | 1 | 0 | 0 | 0.00 |

Failed equivalence checks:

| Candidate | Method | Check type | Original rows | Candidate rows | Rows compared | Mismatch detail |
|-----------|--------|------------|---------------|----------------|---------------|-----------------|
| 7eba4fec-d279-45d1-87ab-67d499615d33 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Not implemented Error: Cannot perform non-inner join on subquery!", "error_type": "NotImplementedException"} |

## Negative and Null Outcomes

Workload cases that did not produce a promoted outcome:

| Workload | Status / outcome | Failure stage | Failure reason | Generated | Returned | Safety-passed | Benchmark pairs |
|----------|------------------|---------------|----------------|-----------|----------|---------------|-----------------|
| real_world_rw_01_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_02_parameterized | completed / candidate_pool |  |  | 2 | 2 | 2 | 30 |
| real_world_rw_03_parameterized | completed / candidate_pool |  |  | 2 | 2 | 2 | 30 |
| real_world_rw_04_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_05_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_06_parameterized | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| real_world_rw_07_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_08_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| real_world_rw_09_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| real_world_rw_10_parameterized | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |

Rejected, failed, demoted, or evicted candidates:

| Candidate | Template | Source | Semantic status | Promotion status | Rejection reason |
|-----------|----------|--------|-----------------|------------------|------------------|
| 7eba4fec-d279-45d1-87ab-67d499615d33 | a85e835a1423dec3217d4271c4f21e8ac8da6e0760c74391038023512628455d | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |

## Monitoring Evidence

| Metric | Value |
|--------|-------|
| Monitoring enabled | True |
| Metrics path | metrics |
| Metrics files | 6 |

| File | Size bytes |
|------|------------|
| docker-containers.csv | 383891 |
| gpu.csv | 52 |
| host.csv | 59880 |
| monitoring-manifest.json | 7114 |
| prometheus-window.json | 7400 |
| rewrite-service.csv | 23756 |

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
