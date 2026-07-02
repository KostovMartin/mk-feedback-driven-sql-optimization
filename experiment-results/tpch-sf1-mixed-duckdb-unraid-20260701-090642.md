# Controlled Post-Hoc Analysis

Input directory: `experiment-runs/tpch-evaluation/tpch-sf1-mixed-duckdb-unraid-20260701-090642`

Generated at: 2026-07-01T10:16:23.1639754Z

## Run Provenance

| Field | Value |
|-------|-------|
| Run ID | tpch-sf1-mixed-duckdb-unraid-20260701-090642 |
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
| Benchmark rows | 660 |
| Valid pairs | 330 |
| Invalid pairs | 0 |
| Search pairs | 330 |
| Held-out pairs | 0 |
| Workload case rows | 22 |

## Workload Outcomes

| Status / outcome | Cases | Generated | Returned | Safety-passed | Search pairs | Held-out pairs | Failures |
|------------------|-------|-----------|----------|---------------|--------------|----------------|----------|
| completed / no_candidate | 7 | 3 | 0 | 0 | 0 | 0 | 0 |
| completed / candidate_pool | 11 | 11 | 11 | 11 | 330 | 0 | 0 |
| completed / no_validated_candidate | 4 | 4 | 4 | 4 | 0 | 0 | 0 |

## Candidate Funnel

| Stage | Count |
|-------|-------|
| Workload cases | 22 |
| Invocations | 22 |
| Candidates generated from workload cases | 18 |
| Candidates returned from workload cases | 15 |
| Candidates rejected from workload cases | 3 |
| Candidates after dedup from workload cases | 15 |
| Candidates after safety from workload cases | 15 |
| Candidate rows recorded | 15 |
| Safe candidates | 11 |
| Semantically validated candidates | 11 |
| Semantically failed candidates | 4 |
| Promoted candidates | 0 |
| Candidates rejected with reason | 0 |

## Candidate Source Breakdown

| Source | Detail | Candidates | Safe | Validated | Failed | Promoted | Validation rate % | Promotion rate % | Rejection reasons |
|--------|--------|------------|------|-----------|--------|----------|-------------------|------------------|-------------------|
| llm | llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 15 | 11 | 11 | 4 | 0 | 73.33 | 0.00 |  |

## Search-Phase Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Promotion status |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|------------------|
| tpch_q03_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 52.54 | 52.79 | -0.49 | 0.820061 | -1.22 to 0.36 | pool |
| tpch_q04_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 55.34 | 166.66 | -201.17 | 1.000000 | -205.38 to -194.11 | pool |
| tpch_q05_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 61.60 | 61.62 | -0.03 | 0.131061 | -1.37 to 1.16 | pool |
| tpch_q09_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 149.73 | 149.64 | 0.06 | 0.070142 | -0.34 to 0.62 | pool |
| tpch_q10_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 62.30 | 61.87 | 0.69 | 0.342524 | -0.80 to 1.45 | pool |
| tpch_q12_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 72.87 | 72.74 | 0.18 | 0.000002 | 0.09 to 0.71 | pool |
| tpch_q14_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 57.48 | 57.69 | -0.36 | 0.701096 | -0.86 to 0.74 | pool |
| tpch_q17_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 39.37 | 175.02 | -344.56 | 1.000000 | -352.65 to -341.27 | pool |
| tpch_q19_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 85.03 | 160.07 | -88.24 | 1.000000 | -89.88 to -87.40 | pool |
| tpch_q20_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 71.03 | 69.56 | 2.07 | 0.000001 | 0.53 to 3.29 | pool |
| tpch_q21_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 162.13 | 1261.44 | -678.03 | 1.000000 | -704.49 to -672.09 | pool |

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
| Equivalence checks | 15 |
| Passed checks | 11 |
| Failed checks | 4 |

| Method | Passed | Checks | Rows compared total | Rows compared median | Median execution ms |
|--------|--------|--------|---------------------|----------------------|---------------------|
| full_comparison | True | 11 | 1494 | 15 | 648.38 |
| full_comparison | False | 4 | 91927 | 7 | 294.33 |

Failed equivalence checks:

| Candidate | Method | Check type | Original rows | Candidate rows | Rows compared | Mismatch detail |
|-----------|--------|------------|---------------|----------------|---------------|-----------------|
| f6552e4b-e323-4ca6-8645-b5471b44a60c | full_comparison | initial | 12 | 12 | 12 | {"reason": "ordered_rows_mismatch"} |
| bdde768c-a03f-41f8-ae51-47d7372731b2 | full_comparison | initial | 2 | 0 | 2 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: Referenced column \"l_suppkey\" not found in FROM clause!\nCandidate bindings: \"s_suppkey\", \"p_partkey\", \"p_size\", \"p_type\", \"s_nationkey\"\n\nLINE 5: JOIN supplier ON s_suppkey = l_suppkey\n                                     ^", "error_type": "BinderException"} |
| c776522e-7a97-4f04-84a0-624fbf702ef7 | full_comparison | initial | 91912 | 91912 | 91912 | {"reason": "ordered_rows_mismatch"} |
| fd1e35ba-5f5c-411a-9987-f0a5263c1b9c | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "Catalog Error: Table with name revenue does not exist!\nDid you mean \"pg_sequence\"?\n\nLINE 18:   AND total_revenue = (SELECT MAX(total_revenue) FROM revenue)\n                                                               ^", "error_type": "CatalogException"} |

## Negative and Null Outcomes

Workload cases that did not produce a promoted outcome:

| Workload | Status / outcome | Failure stage | Failure reason | Generated | Returned | Safety-passed | Benchmark pairs |
|----------|------------------|---------------|----------------|-----------|----------|---------------|-----------------|
| tpch_q01_parameterized | completed / no_candidate |  |  | 0 | 0 | 0 | 0 |
| tpch_q02_parameterized | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| tpch_q03_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q04_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q05_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q06_parameterized | completed / no_candidate |  |  | 0 | 0 | 0 | 0 |
| tpch_q07_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q08_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q09_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q10_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q11_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q12_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q13_parameterized | completed / no_candidate |  |  | 0 | 0 | 0 | 0 |
| tpch_q14_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q15_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q16_parameterized | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| tpch_q17_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q18_parameterized | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| tpch_q19_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q20_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q21_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q22_parameterized | completed / no_candidate |  |  | 0 | 0 | 0 | 0 |

Rejected, failed, demoted, or evicted candidates:

| Candidate | Template | Source | Semantic status | Promotion status | Rejection reason |
|-----------|----------|--------|-----------------|------------------|------------------|
| f6552e4b-e323-4ca6-8645-b5471b44a60c | dedcfabc9aa4a4348343f3343dc63b94554caceb2b176059b84d834ee6683c1a | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| bdde768c-a03f-41f8-ae51-47d7372731b2 | 26905ae5bb1db0ad4d85cd45c47e840c79e0bada5c24d2efac6f2947e2d79d97 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| c776522e-7a97-4f04-84a0-624fbf702ef7 | 06339d9197a4ee5fbdc344631b2a0b9af6252094944c27e1fd0855db9c377c7f | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| fd1e35ba-5f5c-411a-9987-f0a5263c1b9c | 29a021050127af608626e9490d99cc2f12186c302cbe1c0e9efefc9de51723f0 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |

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
