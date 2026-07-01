# Controlled Post-Hoc Analysis

Input directory: `D:\mk-feedback-driven-sql-optimization\experiment-runs\tpch-evaluation\tpch-sf1-mixed-duckdb-20260630-153651`

Generated at: 2026-06-30T13:04:02.1000821Z

## Run Provenance

| Field | Value |
|-------|-------|
| Run ID | tpch-sf1-mixed-duckdb-20260630-153651 |
| Candidate source | mixed |
| Model | qwen3.6:35b-a3b-q4_K_M |
| Scale factor | 1 |
| Workload manifest | /app/tpch/tpch-parameterized-mixed-corpus.json |
| Search parameter sets/query | 70 |
| Held-out parameter sets/query | 30 |
| Benchmark iterations | 5 |
| Minimum promotion pairs | 30 |
| Promotion alpha | 0.05 |
| Promotion improvement threshold % | 2.0 |

## Integrity

| Metric | Value |
|--------|-------|
| Benchmark rows | 780 |
| Valid pairs | 390 |
| Invalid pairs | 0 |
| Search pairs | 390 |
| Held-out pairs | 0 |
| Workload case rows | 22 |

## Workload Outcomes

| Status / outcome | Cases | Generated | Returned | Safety-passed | Search pairs | Held-out pairs | Failures |
|------------------|-------|-----------|----------|---------------|--------------|----------------|----------|
| completed / no_candidate | 4 | 1 | 0 | 0 | 0 | 0 | 0 |
| completed / no_validated_candidate | 5 | 5 | 5 | 5 | 0 | 0 | 0 |
| completed / candidate_pool | 13 | 13 | 13 | 13 | 390 | 0 | 0 |

## Candidate Funnel

| Stage | Count |
|-------|-------|
| Workload cases | 22 |
| Invocations | 22 |
| Candidates generated from workload cases | 19 |
| Candidates returned from workload cases | 18 |
| Candidates rejected from workload cases | 1 |
| Candidates after dedup from workload cases | 18 |
| Candidates after safety from workload cases | 18 |
| Candidate rows recorded | 18 |
| Safe candidates | 13 |
| Semantically validated candidates | 13 |
| Semantically failed candidates | 5 |
| Promoted candidates | 0 |
| Candidates rejected with reason | 0 |

## Candidate Source Breakdown

| Source | Detail | Candidates | Safe | Validated | Failed | Promoted | Validation rate % | Promotion rate % | Rejection reasons |
|--------|--------|------------|------|-----------|--------|----------|-------------------|------------------|-------------------|
| llm | llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 18 | 13 | 13 | 5 | 0 | 72.22 | 0.00 |  |

## Search-Phase Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Promotion status |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|------------------|
| tpch_q03_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 33.39 | 33.47 | -0.24 | 0.664910 | -5.31 to 5.00 | pool |
| tpch_q04_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 33.12 | 115.09 | -247.50 | 1.000000 | -255.89 to -239.53 | pool |
| tpch_q10_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 40.59 | 40.40 | 0.47 | 0.773918 | -4.19 to 1.83 | pool |
| tpch_q12_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 41.94 | 41.50 | 1.04 | 0.417646 | -2.01 to 2.68 | pool |
| tpch_q13_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 102.39 | 102.51 | -0.12 | 0.971156 | -2.14 to 2.08 | pool |
| tpch_q14_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 37.56 | 37.30 | 0.71 | 0.961639 | -5.71 to 2.08 | pool |
| tpch_q15_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 32.08 | 62.07 | -93.44 | 1.000000 | -103.49 to -91.43 | pool |
| tpch_q16_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 23.05 | 24.64 | -6.90 | 0.999999 | -8.84 to -5.74 | pool |
| tpch_q17_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 21.29 | 113.06 | -431.13 | 1.000000 | -446.61 to -417.78 | pool |
| tpch_q18_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 155.09 | 662.69 | -327.31 | 1.000000 | -356.71 to -320.42 | pool |
| tpch_q19_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 51.35 | 98.50 | -91.82 | 1.000000 | -93.22 to -90.33 | pool |
| tpch_q20_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 41.71 | 49.57 | -18.83 | 1.000000 | -22.22 to -18.36 | pool |
| tpch_q21_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 99.81 | 99.14 | 0.67 | 0.149422 | -1.17 to 3.37 | pool |

## Held-Out Evidence

Not estimated: no valid held-out benchmark pairs were exported.

## Promoted Query Text

No promoted candidate SQL text was exported.

## H1 Improvement

Attempted templates used for hit-rate denominator: 22

Not estimated: no promoted candidate has held-out paired measurements in this export.

## Equivalence Evidence

| Metric | Value |
|--------|-------|
| Equivalence checks | 18 |
| Passed checks | 13 |
| Failed checks | 5 |

| Method | Passed | Checks | Rows compared total | Rows compared median | Median execution ms |
|--------|--------|--------|---------------------|----------------------|---------------------|
| full_comparison | False | 5 | 30261 | 15 | 161.51 |
| full_comparison | True | 13 | 55911 | 30 | 430.11 |

Failed equivalence checks:

| Candidate | Method | Check type | Original rows | Candidate rows | Rows compared | Mismatch detail |
|-----------|--------|------------|---------------|----------------|---------------|-----------------|
| 14de94a0-ed6c-4ed9-b276-931f78e90f5a | full_comparison | initial | 100 | 0 | 100 | {"side": "candidate", "reason": "query_execution_error", "message": "Conversion Error: Unimplemented type for cast (DECIMAL(15,2) -> STRUCT(min_supplycost DECIMAL(15,2))) when casting from source column ps_supplycost\n\nLINE 26:   AND ps_supplycost = min_cost\n               ^", "error_type": "ConversionException"} |
| 026c7516-8929-480a-ac2b-980646d00d35 | full_comparison | initial | 15 | 15 | 15 | {"reason": "ordered_rows_mismatch"} |
| 2e1d21c7-ad10-4441-bd73-bf085d2e8d77 | full_comparison | initial | 12 | 12 | 12 | {"reason": "ordered_rows_mismatch"} |
| c3bb43dc-c9b9-4073-83d2-0739be912af0 | full_comparison | initial | 2 | 0 | 2 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: Referenced column \"l_partkey\" not found in FROM clause!\nCandidate bindings: \"p_partkey\", \"s_nationkey\", \"s_suppkey\", \"s_address\", \"p_name\"\n\nLINE 10:   JOIN supplier ON p_partkey = l_partkey\n                                        ^", "error_type": "BinderException"} |
| c499cb32-d628-48f2-8fea-3c4fd35d6090 | full_comparison | initial | 30132 | 0 | 30132 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: column val must appear in the GROUP BY clause or be used in an aggregate function", "error_type": "BinderException"} |

## Negative and Null Outcomes

Workload cases that did not produce a promoted outcome:

| Workload | Status / outcome | Failure stage | Failure reason | Generated | Returned | Safety-passed | Benchmark pairs |
|----------|------------------|---------------|----------------|-----------|----------|---------------|-----------------|
| tpch_q01_parameterized | completed / no_candidate |  |  | 0 | 0 | 0 | 0 |
| tpch_q02_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q03_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q04_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q05_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q06_parameterized | completed / no_candidate |  |  | 0 | 0 | 0 | 0 |
| tpch_q07_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q08_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q09_parameterized | completed / no_candidate |  |  | 0 | 0 | 0 | 0 |
| tpch_q10_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q11_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q12_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q13_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q14_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q15_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q16_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q17_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q18_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q19_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q20_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q21_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q22_parameterized | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |

Rejected, failed, demoted, or evicted candidates:

| Candidate | Template | Source | Semantic status | Promotion status | Rejection reason |
|-----------|----------|--------|-----------------|------------------|------------------|
| 14de94a0-ed6c-4ed9-b276-931f78e90f5a | c22cec7f78eaa7695f14de60a73d2ac647941991655e29adca0037e9c0f2787e | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 026c7516-8929-480a-ac2b-980646d00d35 | c4eacc82d15c07abb7287958c3b4b243a9983de9b6c9cd2ac51300323d21f70b | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 2e1d21c7-ad10-4441-bd73-bf085d2e8d77 | dedcfabc9aa4a4348343f3343dc63b94554caceb2b176059b84d834ee6683c1a | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| c3bb43dc-c9b9-4073-83d2-0739be912af0 | 26905ae5bb1db0ad4d85cd45c47e840c79e0bada5c24d2efac6f2947e2d79d97 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| c499cb32-d628-48f2-8fea-3c4fd35d6090 | 06339d9197a4ee5fbdc344631b2a0b9af6252094944c27e1fd0855db9c377c7f | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |

## Monitoring Evidence

| Metric | Value |
|--------|-------|
| Monitoring enabled | True |
| Metrics path | metrics |
| Metrics files | 6 |

| File | Size bytes |
|------|------------|
| docker-containers.csv | 1298514 |
| gpu.csv | 52 |
| host.csv | 210381 |
| monitoring-manifest.json | 7115 |
| prometheus-window.json | 7406 |
| rewrite-service.csv | 102924 |

## H2-H5 Status

| Hypothesis | Status | Reason |
|------------|--------|--------|
| H2 convergence | not_estimated | Convergence requires repeated non-deterministic invocations and a growing candidate pool. |
| H3 empirical regret | not_estimated | Empirical regret needs multiple benchmark-selection rounds over at least two validated candidates per template. |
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
