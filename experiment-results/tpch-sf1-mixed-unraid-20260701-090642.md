# Controlled Post-Hoc Analysis

Input directory: `experiment-runs/tpch-evaluation/tpch-sf1-mixed-unraid-20260701-090642`

Generated at: 2026-07-01T09:47:25.9984471Z

## Run Provenance

| Field | Value |
|-------|-------|
| Run ID | tpch-sf1-mixed-unraid-20260701-090642 |
| Candidate source | mixed |
| Model | qwen3.6:35b-a3b-q4_K_M |
| Scale factor | 1 |
| Workload manifest | /app/tpch/tpch-parameterized-mixed-corpus.json |
| Search parameter sets/query | 70 |
| Held-out parameter sets/query | 30 |
| Benchmark iterations | 1 |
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
| completed / candidate_pool | 11 | 11 | 11 | 11 | 330 | 0 | 0 |
| completed / no_validated_candidate | 7 | 7 | 7 | 7 | 0 | 0 | 0 |
| completed / no_candidate | 4 | 2 | 0 | 0 | 0 | 0 | 0 |

## Candidate Funnel

| Stage | Count |
|-------|-------|
| Workload cases | 22 |
| Invocations | 22 |
| Candidates generated from workload cases | 20 |
| Candidates returned from workload cases | 18 |
| Candidates rejected from workload cases | 2 |
| Candidates after dedup from workload cases | 18 |
| Candidates after safety from workload cases | 18 |
| Candidate rows recorded | 18 |
| Safe candidates | 11 |
| Semantically validated candidates | 11 |
| Semantically failed candidates | 7 |
| Promoted candidates | 0 |
| Candidates rejected with reason | 0 |

## Candidate Source Breakdown

| Source | Detail | Candidates | Safe | Validated | Failed | Promoted | Validation rate % | Promotion rate % | Rejection reasons |
|--------|--------|------------|------|-----------|--------|----------|-------------------|------------------|-------------------|
| llm | llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 18 | 11 | 11 | 7 | 0 | 61.11 | 0.00 |  |

## Search-Phase Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Promotion status |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|------------------|
| tpch_q01_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 1791.49 | 1803.65 | -0.68 | 0.999956 | -1.00 to -0.23 | pool |
| tpch_q03_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 360.56 | 363.90 | -0.92 | 0.959836 | -1.47 to 0.54 | pool |
| tpch_q05_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 224.73 | 225.85 | -0.50 | 0.435604 | -1.62 to 1.31 | pool |
| tpch_q10_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 218.99 | 218.37 | 0.28 | 0.118326 | -0.88 to 4.09 | pool |
| tpch_q11_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 83.57 | 102.63 | -22.80 | 0.572364 | -39.00 to 25.62 | pool |
| tpch_q12_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 387.07 | 387.60 | -0.13 | 0.701096 | -1.06 to 0.82 | pool |
| tpch_q15_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 307.83 | 605.04 | -96.55 | 1.000000 | -100.23 to -94.22 | pool |
| tpch_q17_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 609.52 | 1947.49 | -219.51 | 1.000000 | -225.71 to -215.57 | pool |
| tpch_q18_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 2864.33 | 5819.84 | -103.18 | 1.000000 | -104.54 to -99.15 | pool |
| tpch_q19_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 45.25 | 59.16 | -30.72 | 1.000000 | -62.62 to -17.09 | pool |
| tpch_q21_parameterized | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 467.97 | 466.36 | 0.34 | 0.043969 | -0.65 to 1.26 | pool |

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
| Passed checks | 11 |
| Failed checks | 7 |

| Method | Passed | Checks | Rows compared total | Rows compared median | Median execution ms |
|--------|--------|--------|---------------------|----------------------|---------------------|
| full_comparison | True | 11 | 3185 | 15 | 2336.34 |
| full_comparison | False | 7 | 14 | 0 | 0.00 |

Failed equivalence checks:

| Candidate | Method | Check type | Original rows | Candidate rows | Rows compared | Mismatch detail |
|-----------|--------|------------|---------------|----------------|---------------|-----------------|
| 3d7911fe-4939-49d7-9b26-f33ba20ad83a | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "only '%s', '%b', '%t' are allowed as placeholders, got '%''", "error_type": "ProgrammingError"} |
| 3f7fc242-0179-4763-a98f-01326f3693c8 | full_comparison | initial | 12 | 12 | 12 | {"reason": "ordered_rows_mismatch"} |
| 9362848c-15e5-4050-89d1-52306a1e69b7 | full_comparison | initial | 2 | 0 | 2 | {"side": "candidate", "reason": "query_execution_error", "message": "column \"l_suppkey\" does not exist\nLINE 5: JOIN supplier ON s_suppkey = l_suppkey\n                                     ^\nHINT:  Perhaps you meant to reference the column \"supplier.s_suppkey\".", "error_type": "UndefinedColumn"} |
| 4c8a787b-cfff-46c0-bd83-c2c9be64c7aa | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "only '%s', '%b', '%t' are allowed as placeholders, got '%''", "error_type": "ProgrammingError"} |
| c19fc2fe-939f-4001-adf1-3b37a7efd510 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "only '%s', '%b', '%t' are allowed as placeholders, got '%''", "error_type": "ProgrammingError"} |
| 3bedb5e9-ef42-48a2-8417-f5ca3ebf93e7 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "only '%s', '%b', '%t' are allowed as placeholders, got '%''", "error_type": "ProgrammingError"} |
| 97e9355c-7703-4467-9f36-d11fb81b265b | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "only '%s', '%b', '%t' are allowed as placeholders, got '%''", "error_type": "ProgrammingError"} |

## Negative and Null Outcomes

Workload cases that did not produce a promoted outcome:

| Workload | Status / outcome | Failure stage | Failure reason | Generated | Returned | Safety-passed | Benchmark pairs |
|----------|------------------|---------------|----------------|-----------|----------|---------------|-----------------|
| tpch_q01_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q02_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q03_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q04_parameterized | completed / no_candidate |  |  | 0 | 0 | 0 | 0 |
| tpch_q05_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q06_parameterized | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| tpch_q07_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q08_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q09_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q10_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q11_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q12_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q13_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q14_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q15_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q16_parameterized | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| tpch_q17_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q18_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q19_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q20_parameterized | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| tpch_q21_parameterized | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| tpch_q22_parameterized | completed / no_candidate |  |  | 0 | 0 | 0 | 0 |

Rejected, failed, demoted, or evicted candidates:

| Candidate | Template | Source | Semantic status | Promotion status | Rejection reason |
|-----------|----------|--------|-----------------|------------------|------------------|
| 3d7911fe-4939-49d7-9b26-f33ba20ad83a | c22cec7f78eaa7695f14de60a73d2ac647941991655e29adca0037e9c0f2787e | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 3f7fc242-0179-4763-a98f-01326f3693c8 | dedcfabc9aa4a4348343f3343dc63b94554caceb2b176059b84d834ee6683c1a | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 9362848c-15e5-4050-89d1-52306a1e69b7 | 26905ae5bb1db0ad4d85cd45c47e840c79e0bada5c24d2efac6f2947e2d79d97 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 4c8a787b-cfff-46c0-bd83-c2c9be64c7aa | ec0c04e6293178d12a65d8735b22460d8a800f50527fc3c54559a1dcf4e11d1b | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| c19fc2fe-939f-4001-adf1-3b37a7efd510 | 35dfb3e538afdf28ec0525c957a014e320a3d6a9406eef297d2b2a90641a820b | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 3bedb5e9-ef42-48a2-8417-f5ca3ebf93e7 | 8ba24aa502bb399e95bf96f526c18edbf7876f08c289a5a0e547f22ddf5e2349 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 97e9355c-7703-4467-9f36-d11fb81b265b | b500faac2de734a9dd2bb907891eef18d723b57c5473f883f9a42767a9b6f9e6 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |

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
