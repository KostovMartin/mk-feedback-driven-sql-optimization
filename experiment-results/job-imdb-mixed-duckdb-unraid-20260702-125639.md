# Controlled Post-Hoc Analysis

Input directory: `experiment-runs/job-imdb-evaluation/job-imdb-mixed-duckdb-unraid-20260702-125639`

Generated at: 2026-07-02T15:40:42.0407909Z

## Execution Environment

Split-host execution: the benchmark timing host (databases, rewrite-service, workload-runner) ran on the NAS; the LLM served candidates from a separate GPU host over `OLLAMA_URL` (model serving does not affect benchmark timing). Target engine: DuckDB 1.5.2.

| Role | Field | Value |
|------|-------|-------|
| Compute (timing) | CPU | AMD Ryzen AI 9 HX PRO 370 w/ Radeon 890M |
| Compute (timing) | Logical processors | 24 |
| Compute (timing) | Memory | 132563611648 bytes (~123 GiB) |
| Compute (timing) | OS | Linux 6.18.33-Unraid (Unraid 7.3.1) |
| Compute (timing) | Docker / Compose | 29.5.2 / 2.40.3 |
| Model serving | CPU | AMD Ryzen 9 5950X 16-Core |
| Model serving | Logical processors | 32 |
| Model serving | Memory | 68627525632 bytes (~64 GiB) |
| Model serving | OS | Windows 11 Pro 10.0.26200 |
| Model serving | GPU | NVIDIA GeForce RTX 5090, 34191474688 bytes (~32 GiB) VRAM, driver 596.36 |
| Model serving | Docker / Ollama | 29.5.3 / 0.20.7 |
| Model serving | Model | qwen3.6:35b-a3b-q4_K_M |
## Run Provenance

| Field | Value |
|-------|-------|
| Run ID | job-imdb-mixed-duckdb-unraid-20260702-125639 |
| Candidate source | mixed |
| Model | qwen3.6:35b-a3b-q4_K_M |
| Scale factor | n/a |
| Workload manifest | /app/job-imdb/job-imdb-mixed-corpus.json |
| Search parameter sets/query | n/a |
| Held-out parameter sets/query | n/a |
| Benchmark iterations | 5 |
| Minimum promotion pairs | 30 |
| Promotion alpha | 0.05 |
| Promotion improvement threshold % | 2.0 |

## Integrity

| Metric | Value |
|--------|-------|
| Benchmark rows | 5880 |
| Valid pairs | 2940 |
| Invalid pairs | 0 |
| Search pairs | 2910 |
| Held-out pairs | 30 |
| Workload case rows | 113 |

## Workload Outcomes

| Status / outcome | Cases | Generated | Returned | Safety-passed | Search pairs | Held-out pairs | Failures |
|------------------|-------|-----------|----------|---------------|--------------|----------------|----------|
| completed / candidate_pool | 96 | 220 | 213 | 213 | 2880 | 0 | 0 |
| completed / held_out_completed | 1 | 3 | 3 | 3 | 30 | 30 | 0 |
| completed / no_candidate | 8 | 8 | 0 | 0 | 0 | 0 | 0 |
| completed / no_validated_candidate | 8 | 16 | 16 | 16 | 0 | 0 | 0 |

## Candidate Funnel

| Stage | Count |
|-------|-------|
| Workload cases | 113 |
| Invocations | 113 |
| Candidates generated from workload cases | 247 |
| Candidates returned from workload cases | 232 |
| Candidates rejected from workload cases | 15 |
| Candidates after dedup from workload cases | 232 |
| Candidates after safety from workload cases | 232 |
| Candidate rows recorded | 232 |
| Safe candidates | 212 |
| Semantically validated candidates | 212 |
| Semantically failed candidates | 20 |
| Promoted candidates | 1 |
| Candidates rejected with reason | 0 |

## Candidate Source Breakdown

| Source | Detail | Candidates | Safe | Validated | Failed | Promoted | Validation rate % | Promotion rate % | Rejection reasons |
|--------|--------|------------|------|-----------|--------|----------|-------------------|------------------|-------------------|
| rule | rule:implicit_to_explicit_join | 67 | 63 | 63 | 4 | 1 | 94.03 | 1.49 |  |
| rule | rule:implicit_to_explicit_join_alternate_order | 67 | 63 | 63 | 4 | 0 | 94.03 | 0.00 |  |
| llm | llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 98 | 86 | 86 | 12 | 0 | 87.76 | 0.00 |  |

## Search-Phase Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Promotion status |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|------------------|
| job_imdb_1a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 20.19 | 20.62 | -2.15 | 0.786023 | -4.39 to 1.33 | pool |
| job_imdb_1b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 17.34 | 17.33 | 0.03 | 0.748619 | -2.27 to 1.95 | pool |
| job_imdb_1c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 17.81 | 17.90 | -0.51 | 0.935323 | -2.31 to 1.06 | pool |
| job_imdb_1d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 20.41 | 20.46 | -0.26 | 0.708121 | -1.59 to 1.57 | pool |
| job_imdb_2a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 43.57 | 44.14 | -1.31 | 0.957967 | -2.86 to 0.19 | pool |
| job_imdb_2b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 43.53 | 44.23 | -1.61 | 0.995647 | -2.88 to -0.26 | pool |
| job_imdb_2c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 32.04 | 32.37 | -1.04 | 0.885724 | -2.73 to 0.95 | pool |
| job_imdb_2d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 50.71 | 51.03 | -0.64 | 0.897295 | -2.23 to 0.81 | pool |
| job_imdb_3a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 139.33 | 139.77 | -0.31 | 0.693997 | -0.93 to 0.96 | pool |
| job_imdb_3b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 87.66 | 87.37 | 0.33 | 0.169371 | -0.20 to 0.71 | pool |
| job_imdb_3c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 158.81 | 158.59 | 0.13 | 0.649984 | -0.82 to 0.93 | pool |
| job_imdb_4a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 104.53 | 104.79 | -0.24 | 0.642434 | -1.34 to 0.80 | pool |
| job_imdb_4b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 31.50 | 30.97 | 1.70 | 0.085299 | -0.49 to 2.81 | pool |
| job_imdb_4c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 148.29 | 148.62 | -0.23 | 0.342524 | -1.06 to 1.44 | pool |
| job_imdb_5a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 50.68 | 50.75 | -0.14 | 0.809101 | -1.61 to 0.64 | pool |
| job_imdb_5b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 131.02 | 131.22 | -0.15 | 0.889677 | -0.66 to 0.20 | pool |
| job_imdb_5c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 121.33 | 121.14 | 0.15 | 0.284929 | -0.26 to 1.04 | pool |
| job_imdb_6a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 145.71 | 146.11 | -0.27 | 0.435604 | -0.67 to 0.25 | pool |
| job_imdb_6b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 86.71 | 85.94 | 0.88 | 0.000566 | 0.37 to 1.67 | pool |
| job_imdb_6c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 133.64 | 133.58 | 0.05 | 0.291879 | -0.32 to 0.38 | pool |
| job_imdb_6d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 155.69 | 155.09 | 0.39 | 0.048051 | -0.02 to 1.14 | pool |
| job_imdb_6e_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 147.20 | 147.72 | -0.35 | 0.845740 | -0.79 to 0.32 | pool |
| job_imdb_6f_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 278.25 | 277.58 | 0.24 | 0.532301 | -0.37 to 0.64 | pool |
| job_imdb_7a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 75.67 | 75.71 | -0.06 | 0.835765 | -0.80 to 0.57 | pool |
| job_imdb_7b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 44.69 | 46.53 | -4.13 | 0.999965 | -4.91 to -2.61 | pool |
| job_imdb_7c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 444.99 | 440.75 | 0.95 | 0.085299 | -0.31 to 2.26 | pool |
| job_imdb_8a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 95.69 | 95.87 | -0.19 | 0.755077 | -0.96 to 0.86 | pool |
| job_imdb_8b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 97.53 | 97.99 | -0.47 | 0.949801 | -2.20 to 0.68 | pool |
| job_imdb_8c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 411.25 | 411.78 | -0.13 | 0.548387 | -0.62 to 0.92 | pool |
| job_imdb_8d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 137.49 | 137.66 | -0.12 | 0.634829 | -0.89 to 0.64 | pool |
| job_imdb_9a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 206.47 | 206.81 | -0.17 | 0.500000 | -0.46 to 0.24 | pool |
| job_imdb_9b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 129.36 | 129.27 | 0.07 | 0.475763 | -1.59 to 0.95 | pool |
| job_imdb_9c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 180.76 | 179.14 | 0.90 | 0.005299 | 0.34 to 1.34 | pool |
| job_imdb_9d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 249.68 | 259.27 | -3.84 | 1.000000 | -4.38 to -3.31 | pool |
| job_imdb_10a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 91.30 | 91.02 | 0.30 | 0.459648 | -0.75 to 0.85 | pool |
| job_imdb_10b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 77.02 | 76.89 | 0.17 | 0.075943 | -0.17 to 1.24 | pool |
| job_imdb_10c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 356.63 | 356.58 | 0.01 | 0.728736 | -0.32 to 0.25 | pool |
| job_imdb_11a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 21.57 | 20.09 | 6.87 | 0.000000 | 5.61 to 7.87 | pool |
| job_imdb_11b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 19.02 | 16.97 | 10.77 | 0.000000 | 9.74 to 11.94 | promoted |
| job_imdb_11c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 115.42 | 115.63 | -0.19 | 0.403915 | -1.62 to 1.83 | pool |
| job_imdb_11d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 289.17 | 288.38 | 0.27 | 0.403915 | -2.77 to 3.21 | pool |
| job_imdb_12a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 48.81 | 49.37 | -1.15 | 0.693997 | -2.43 to 0.35 | pool |
| job_imdb_12c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 77.90 | 77.61 | 0.37 | 0.067368 | -0.40 to 0.97 | pool |
| job_imdb_13a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 45.25 | 45.43 | -0.38 | 0.467699 | -2.17 to 3.26 | pool |
| job_imdb_13c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 85.40 | 130.24 | -52.50 | 1.000000 | -54.69 to -49.84 | pool |
| job_imdb_13d_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 104.20 | 104.53 | -0.31 | 0.580304 | -1.25 to 0.55 | pool |
| job_imdb_14a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 73.55 | 73.54 | 0.02 | 0.467699 | -1.73 to 1.51 | pool |
| job_imdb_14c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 108.70 | 108.02 | 0.63 | 0.067368 | -0.30 to 1.27 | pool |
| job_imdb_16a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 122.48 | 122.01 | 0.38 | 0.114276 | -0.37 to 0.98 | pool |
| job_imdb_16b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 445.22 | 447.80 | -0.58 | 0.889677 | -1.51 to 0.40 | pool |
| job_imdb_16c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 172.53 | 173.11 | -0.34 | 0.357566 | -0.76 to 0.76 | pool |
| job_imdb_16d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 162.31 | 162.61 | -0.18 | 0.451613 | -1.02 to 0.65 | pool |
| job_imdb_17a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 240.57 | 243.90 | -1.38 | 1.000000 | -1.90 to -0.89 | pool |
| job_imdb_17b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 333.47 | 333.61 | -0.04 | 0.814630 | -0.91 to 0.59 | pool |
| job_imdb_17c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 332.05 | 331.20 | 0.26 | 0.159198 | -0.17 to 0.77 | pool |
| job_imdb_17d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 353.41 | 353.78 | -0.11 | 0.797753 | -0.59 to 0.20 | pool |
| job_imdb_17e_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 260.52 | 264.51 | -1.53 | 1.000000 | -2.11 to -1.36 | pool |
| job_imdb_17f_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 362.81 | 363.36 | -0.15 | 0.642434 | -0.49 to 0.37 | pool |
| job_imdb_18a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 301.10 | 303.74 | -0.87 | 0.999696 | -1.13 to -0.50 | pool |
| job_imdb_18b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 231.99 | 230.74 | 0.54 | 0.000190 | 0.15 to 1.01 | pool |
| job_imdb_18c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 300.02 | 300.47 | -0.15 | 0.803475 | -0.41 to 0.10 | pool |
| job_imdb_19a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 245.68 | 247.41 | -0.70 | 0.969717 | -1.28 to 0.23 | pool |
| job_imdb_19b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 146.98 | 146.44 | 0.37 | 0.018217 | -0.30 to 1.74 | pool |
| job_imdb_19c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 282.44 | 282.75 | -0.11 | 0.877527 | -1.17 to 0.69 | pool |
| job_imdb_19d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 333.89 | 332.13 | 0.53 | 0.244923 | -0.47 to 1.42 | pool |
| job_imdb_20c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 214.58 | 214.46 | 0.06 | 0.208065 | -0.31 to 0.87 | pool |
| job_imdb_21a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 30.99 | 29.26 | 5.56 | 0.000000 | 4.03 to 6.28 | pool |
| job_imdb_21b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 29.01 | 27.27 | 6.00 | 0.000000 | 3.67 to 8.48 | pool |
| job_imdb_21c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 31.69 | 30.03 | 5.23 | 0.000000 | 4.02 to 5.97 | pool |
| job_imdb_22a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 126.87 | 125.63 | 0.98 | 0.174606 | -0.54 to 1.34 | pool |
| job_imdb_22b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 103.51 | 102.29 | 1.18 | 0.008727 | 0.29 to 1.87 | pool |
| job_imdb_22c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 233.59 | 232.47 | 0.48 | 0.036622 | 0.09 to 0.90 | pool |
| job_imdb_22d_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 351.65 | 349.45 | 0.63 | 0.000519 | 0.22 to 0.97 | pool |
| job_imdb_23a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 125.35 | 124.36 | 0.79 | 0.027461 | -0.08 to 1.70 | pool |
| job_imdb_23b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 92.15 | 89.02 | 3.40 | 0.000001 | 2.22 to 6.51 | pool |
| job_imdb_23c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 132.93 | 133.23 | -0.23 | 0.264553 | -1.02 to 1.34 | pool |
| job_imdb_24a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 205.19 | 204.55 | 0.31 | 0.411788 | -0.70 to 1.19 | pool |
| job_imdb_24b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 99.55 | 98.90 | 0.65 | 0.030283 | -0.31 to 1.62 | pool |
| job_imdb_25a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 277.14 | 277.34 | -0.07 | 0.483837 | -0.35 to 0.21 | pool |
| job_imdb_25b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 99.28 | 98.37 | 0.91 | 0.118326 | -0.24 to 1.56 | pool |
| job_imdb_25c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 369.13 | 368.35 | 0.21 | 0.022454 | -0.02 to 0.64 | pool |
| job_imdb_26b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 125.35 | 225.85 | -80.18 | 1.000000 | -81.88 to -78.87 | pool |
| job_imdb_27a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 28.73 | 35.33 | -22.99 | 1.000000 | -24.31 to -22.15 | pool |
| job_imdb_28a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 200.88 | 200.85 | 0.02 | 0.945284 | -0.91 to 0.67 | pool |
| job_imdb_28b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 120.93 | 120.68 | 0.20 | 0.335090 | -0.32 to 0.84 | pool |
| job_imdb_29a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 136.70 | 260.26 | -90.39 | 1.000000 | -91.82 to -89.70 | pool |
| job_imdb_29b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 134.74 | 132.54 | 1.63 | 0.000000 | 1.37 to 2.08 | pool |
| job_imdb_30a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 247.36 | 246.38 | 0.39 | 0.005299 | -0.10 to 0.62 | pool |
| job_imdb_30b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 134.46 | 267.84 | -99.20 | 1.000000 | -99.75 to -98.11 | pool |
| job_imdb_30c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 312.76 | 312.82 | -0.02 | 0.524237 | -0.56 to 0.45 | pool |
| job_imdb_31a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 241.69 | 240.22 | 0.61 | 0.002169 | 0.05 to 0.81 | pool |
| job_imdb_31c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 285.22 | 285.13 | 0.03 | 0.427636 | -0.47 to 0.25 | pool |
| job_imdb_32a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 8.43 | 8.45 | -0.28 | 0.483837 | -1.35 to 1.12 | pool |
| job_imdb_32b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 24.70 | 24.75 | -0.21 | 0.306003 | -1.49 to 2.26 | pool |
| job_imdb_33a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 33.60 | 31.24 | 7.02 | 0.000000 | 5.15 to 9.01 | pool |
| job_imdb_33b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 45.22 | 43.08 | 4.72 | 0.000000 | 3.28 to 5.81 | pool |
| job_imdb_33c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 44.08 | 42.82 | 2.85 | 0.000172 | 0.79 to 4.08 | pool |

## Held-Out Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Decision | Result |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|----------|--------|
| job_imdb_11b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 19.22 | 17.06 | 11.24 | 0.000000 | 9.95 to 12.74 | promote | positive pilot evidence |

## Promoted Query Text

### job_imdb_11b_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 253c4527-1259-4c9f-9ccb-3427073946f3 |
| Template fingerprint | 97b1a511367e7f4c3534524b0f7f006c5cc41dc12a1ffbbeecb244c2fe63fca3 |
| Query file | 11b.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn.name) AS from_company,
       MIN(lt.link) AS movie_link_type,
       MIN(t.title) AS sequel_movie
FROM company_name AS cn,
     company_type AS ct,
     keyword AS k,
     link_type AS lt,
     movie_companies AS mc,
     movie_keyword AS mk,
     movie_link AS ml,
     title AS t
WHERE cn.country_code !='[pl]'
  AND (cn.name LIKE '%Film%'
       OR cn.name LIKE '%Warner%')
  AND ct.kind ='production companies'
  AND k.keyword ='sequel'
  AND lt.link LIKE '%follows%'
  AND mc.note IS NULL
  AND t.production_year = 1998
  AND t.title LIKE '%Money%'
  AND lt.id = ml.link_type_id
  AND ml.movie_id = t.id
  AND t.id = mk.movie_id
  AND mk.keyword_id = k.id
  AND t.id = mc.movie_id
  AND mc.company_type_id = ct.id
  AND mc.company_id = cn.id
  AND ml.movie_id = mk.movie_id
  AND ml.movie_id = mc.movie_id
  AND mk.movie_id = mc.movie_id;

``

Promoted SQL:

``sql
SELECT min(cn.name) AS from_company, min(lt.link) AS movie_link_type, min(t.title) AS sequel_movie
FROM company_name AS cn INNER JOIN movie_companies AS mc ON mc.company_id = cn.id INNER JOIN title AS t ON t.id = mc.movie_id INNER JOIN movie_link AS ml ON ml.movie_id = t.id AND ml.movie_id = mc.movie_id INNER JOIN link_type AS lt ON lt.id = ml.link_type_id INNER JOIN movie_keyword AS mk ON t.id = mk.movie_id AND ml.movie_id = mk.movie_id AND mk.movie_id = mc.movie_id INNER JOIN keyword AS k ON mk.keyword_id = k.id INNER JOIN company_type AS ct ON mc.company_type_id = ct.id
WHERE cn.country_code <> '[pl]' AND (cn.name LIKE '%Film%' OR cn.name LIKE '%Warner%') AND ct.kind = 'production companies' AND k.keyword = 'sequel' AND lt.link LIKE '%follows%' AND mc.note IS NULL AND t.production_year = 1998 AND t.title LIKE '%Money%';
``

## H1 Improvement

Attempted templates used for hit-rate denominator: 113

| Workload | Pairs | Held-out improvement % | p-value | 95% bootstrap CI % | Result |
|----------|-------|------------------------|---------|--------------------|--------|
| job_imdb_11b_fixed_literal | 30 | 11.24 | 0.000000 | 9.95 to 12.74 | positive pilot evidence |

## Equivalence Evidence

| Metric | Value |
|--------|-------|
| Equivalence checks | 232 |
| Passed checks | 212 |
| Failed checks | 20 |

| Method | Passed | Checks | Rows compared total | Rows compared median | Median execution ms |
|--------|--------|--------|---------------------|----------------------|---------------------|
| full_comparison | True | 212 | 636 | 3 | 830.88 |
| full_comparison | False | 20 | 8 | 0 | 0.00 |

Failed equivalence checks:

| Candidate | Method | Check type | Original rows | Candidate rows | Rows compared | Mismatch detail |
|-----------|--------|------------|---------------|----------------|---------------|-----------------|
| 25f6eeb0-422d-47a4-b78f-58721dbcd500 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "Catalog Error: Table with name mc does not exist!\nDid you mean \"movie_companies\"?\n\nLINE 3:     FROM mc\n                 ^", "error_type": "CatalogException"} |
| ae37c510-aa69-43f3-8510-ab3a91f74d6c | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "IO Error: Failed to create directory \"/data/imdb.duckdb.tmp\": Read-only file system", "error_type": "IOException"} |
| 03ced4b9-6888-45f7-8e9f-c39c34b814d6 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| bc8da688-b584-47b6-a4b9-8ba697ec8c96 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 1e734781-390b-4aa4-8939-4699e3793ca1 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| c50be6fd-f639-4c37-a689-92a027771428 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| f7268b9a-2810-4c3d-8f61-fd1678447a3c | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 9fd77f16-4feb-4020-a5a6-39e45d1df648 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 3284392e-4ccb-4e34-a258-cf3dd80b8575 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 0f6ffaea-349d-4a24-9c99-52e3024b2ba4 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 1d579ca3-5bd1-4917-bd60-38b7f52a2991 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 6876f5a5-5cd9-47d8-9cc1-f220e505ed81 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \".\"\n\nLINE 1: SELECT MIN(at.title) AS aka_title,\n                     ^", "error_type": "ParserException"} |
| 34773287-4912-4ba7-b5f8-de83f3a600f5 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \".\"\n\nLINE 1: SELECT MIN(at.title) AS aka_title,\n                     ^", "error_type": "ParserException"} |
| 26502801-73a4-44c2-bca3-0d27ebaac731 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \".\"\n\nLINE 1: SELECT MIN(at.title) AS aka_title,\n                     ^", "error_type": "ParserException"} |
| d8b543fc-2174-48eb-bf65-102c92d4100c | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: Referenced table \"n\" not found!\nCandidate tables: \"sub\"\n\nLINE 1: SELECT MIN(n.name) AS voicing_actress,\n                   ^", "error_type": "BinderException"} |
| 4375245c-1a50-4094-b59a-52c8e71c4115 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: Referenced table \"t\" not found!\nCandidate tables: \"cc\"\n\nLINE 6:   JOIN cast_info ci ON t.id = ci.movie_id\n                               ^", "error_type": "BinderException"} |
| 0e9df555-2e59-40d9-a1e4-90df1a69b94f | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: Referenced table \"t\" not found!\nCandidate tables: \"sub\"\n\nLINE 1: SELECT MIN(t.title) AS complete_downey_ironman_movie\n                   ^", "error_type": "BinderException"} |
| 32447ba9-e85a-43dc-ab19-e88ac6f6cd89 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: Referenced table \"mc\" not found!\nCandidate tables: \"an\"\n\nLINE 8:   JOIN company_name cn ON cn.id = mc.company_id\n                                          ^", "error_type": "BinderException"} |
| bdf81b0d-d9c4-4053-9a56-11c5efded2c8 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: Referenced table \"chn\" not found!\nCandidate tables: \"sub\"\n\nLINE 1: SELECT MIN(chn.name) AS voiced_char_name,\n                   ^", "error_type": "BinderException"} |
| 30b476c8-41e5-4a92-944c-bd40c55c8969 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: Table \"mk\" does not have a column named \"keyword\"\n\nCandidate bindings: : \"keyword_id\"\n\nLINE 21:   AND mk.keyword IN ('murder', 'murder-in-title', 'blood', 'violence...\n               ^", "error_type": "BinderException"} |

## Negative and Null Outcomes

Workload cases that did not produce a promoted outcome:

| Workload | Status / outcome | Failure stage | Failure reason | Generated | Returned | Safety-passed | Benchmark pairs |
|----------|------------------|---------------|----------------|-----------|----------|---------------|-----------------|
| job_imdb_1a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_1b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_1c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_1d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_2a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_2b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_2c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_2d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_3a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_3b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_3c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_4a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_4b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_4c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_5a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_5b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_5c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_6a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_6b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_6c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_6d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_6e_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_6f_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_7a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_7b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_7c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_8a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_8b_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_8c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_8d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_9a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_9b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_9c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_9d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_10a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_10b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_10c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_11a_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_11b_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_11c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_11d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_12a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_12b_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_12c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_13a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_13b_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_13c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_13d_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_14a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_14b_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_14c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_15a_fixed_literal | completed / no_validated_candidate |  |  | 3 | 3 | 3 | 0 |
| job_imdb_15b_fixed_literal | completed / no_validated_candidate |  |  | 3 | 3 | 3 | 0 |
| job_imdb_15c_fixed_literal | completed / no_validated_candidate |  |  | 3 | 3 | 3 | 0 |
| job_imdb_15d_fixed_literal | completed / no_validated_candidate |  |  | 3 | 3 | 3 | 0 |
| job_imdb_16a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_16b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_16c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_16d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_17a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_17b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_17c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_17d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_17e_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_17f_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_18a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_18b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_18c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_19a_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_19b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_19c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_19d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_20a_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_20b_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_20c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_21a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_21b_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_21c_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_22a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_22b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_22c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_22d_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_23a_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_23b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_23c_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_24a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_24b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_25a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_25b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_25c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_26a_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_26b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_26c_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_27a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_27b_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_27c_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_28a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_28b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_28c_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_29a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_29b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_29c_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_30a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_30b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_30c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_31a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_31b_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_31c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_32a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_32b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_33a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_33b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_33c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |

Rejected, failed, demoted, or evicted candidates:

| Candidate | Template | Source | Semantic status | Promotion status | Rejection reason |
|-----------|----------|--------|-----------------|------------------|------------------|
| 25f6eeb0-422d-47a4-b78f-58721dbcd500 | 29bb8b173f9a3dd793e0a90bb8248f2788902be36dc6de8e310a4e285a750cef | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| ae37c510-aa69-43f3-8510-ab3a91f74d6c | 137343b59b89deb1231e8104d55f89c39d3e6df568b264f56f2b6fd816b0ab65 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 03ced4b9-6888-45f7-8e9f-c39c34b814d6 | 36fe5b1ee963a82e3ee03ad3e0bd2a2ae5d564ffd4e5ca84a64bbe0246d37f80 | rule:rule:implicit_to_explicit_join | failed | pool |  |
| bc8da688-b584-47b6-a4b9-8ba697ec8c96 | 36fe5b1ee963a82e3ee03ad3e0bd2a2ae5d564ffd4e5ca84a64bbe0246d37f80 | rule:rule:implicit_to_explicit_join_alternate_order | failed | pool |  |
| 1e734781-390b-4aa4-8939-4699e3793ca1 | 36fe5b1ee963a82e3ee03ad3e0bd2a2ae5d564ffd4e5ca84a64bbe0246d37f80 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| c50be6fd-f639-4c37-a689-92a027771428 | 3171ddfdf0b359849bb9835a96e833dc30890114cc9ed388a0c45329aba96928 | rule:rule:implicit_to_explicit_join | failed | pool |  |
| f7268b9a-2810-4c3d-8f61-fd1678447a3c | 3171ddfdf0b359849bb9835a96e833dc30890114cc9ed388a0c45329aba96928 | rule:rule:implicit_to_explicit_join_alternate_order | failed | pool |  |
| 9fd77f16-4feb-4020-a5a6-39e45d1df648 | 3171ddfdf0b359849bb9835a96e833dc30890114cc9ed388a0c45329aba96928 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 3284392e-4ccb-4e34-a258-cf3dd80b8575 | 3c5549f45a287b22ea8a5431e102bda57453b6a47088e474f94b2cf93d305b9d | rule:rule:implicit_to_explicit_join | failed | pool |  |
| 0f6ffaea-349d-4a24-9c99-52e3024b2ba4 | 3c5549f45a287b22ea8a5431e102bda57453b6a47088e474f94b2cf93d305b9d | rule:rule:implicit_to_explicit_join_alternate_order | failed | pool |  |
| 1d579ca3-5bd1-4917-bd60-38b7f52a2991 | 3c5549f45a287b22ea8a5431e102bda57453b6a47088e474f94b2cf93d305b9d | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 6876f5a5-5cd9-47d8-9cc1-f220e505ed81 | 577d464ec7c763d83802a1bd19b6072182e2890eec5c0580cdf9548366624eb4 | rule:rule:implicit_to_explicit_join | failed | pool |  |
| 34773287-4912-4ba7-b5f8-de83f3a600f5 | 577d464ec7c763d83802a1bd19b6072182e2890eec5c0580cdf9548366624eb4 | rule:rule:implicit_to_explicit_join_alternate_order | failed | pool |  |
| 26502801-73a4-44c2-bca3-0d27ebaac731 | 577d464ec7c763d83802a1bd19b6072182e2890eec5c0580cdf9548366624eb4 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| d8b543fc-2174-48eb-bf65-102c92d4100c | c384f595b3737901d5c6c1275eecab552d2f0af78d357df24bd379143abcc404 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 4375245c-1a50-4094-b59a-52c8e71c4115 | b6b8bcb5e6030aed164ac37b9b18f8c9cf3f2ac6962d177355a176e3d910a5f6 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 0e9df555-2e59-40d9-a1e4-90df1a69b94f | a76861c7a591c2f90bba0c386e0508a2f2a53bf5d020bc85c5e4af907722e2cb | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 32447ba9-e85a-43dc-ab19-e88ac6f6cd89 | 3e32bc0fcb29ea85fc3619daf8d551c2366709c40bb04ff77ccfaddb29132548 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| bdf81b0d-d9c4-4053-9a56-11c5efded2c8 | 95c5739c8905e37a39898528f1d10f3c69052421df83f4052bacbb12af496d9f | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 30b476c8-41e5-4a92-944c-bd40c55c8969 | 7b2df0e493c2dd4c4e5612d94fd5de36f3ebec93bb2a8304fc90ef5bf3d0af49 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |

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
