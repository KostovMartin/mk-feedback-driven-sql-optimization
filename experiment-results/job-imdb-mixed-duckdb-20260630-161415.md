# Controlled Post-Hoc Analysis

Input directory: `D:\mk-feedback-driven-sql-optimization\experiment-runs\job-imdb-evaluation\job-imdb-mixed-duckdb-20260630-161415`

Generated at: 2026-07-01T05:03:31.4283290Z

## Run Provenance

| Field | Value |
|-------|-------|
| Run ID | job-imdb-mixed-duckdb-20260630-161415 |
| Candidate source | mixed |
| Model | qwen3.6:35b-a3b-q4_K_M |
| Scale factor | n/a |
| Workload manifest | /app/job-imdb/job-imdb-mixed-corpus.json |
| Search parameter sets/query | 30 |
| Held-out parameter sets/query | 30 |
| Benchmark iterations | 5 |
| Minimum promotion pairs | 30 |
| Promotion alpha | 0.05 |
| Promotion improvement threshold % | 2.0 |

## Integrity

| Metric | Value |
|--------|-------|
| Benchmark rows | 5640 |
| Valid pairs | 2820 |
| Invalid pairs | 0 |
| Search pairs | 2820 |
| Held-out pairs | 0 |
| Workload case rows | 113 |

## Workload Outcomes

| Status / outcome | Cases | Generated | Returned | Safety-passed | Search pairs | Held-out pairs | Failures |
|------------------|-------|-----------|----------|---------------|--------------|----------------|----------|
| completed / candidate_pool | 94 | 218 | 207 | 207 | 2820 | 0 | 0 |
| completed / no_validated_candidate | 6 | 16 | 15 | 15 | 0 | 0 | 0 |
| completed / no_candidate | 13 | 13 | 0 | 0 | 0 | 0 | 0 |

## Candidate Funnel

| Stage | Count |
|-------|-------|
| Workload cases | 113 |
| Invocations | 113 |
| Candidates generated from workload cases | 247 |
| Candidates returned from workload cases | 222 |
| Candidates rejected from workload cases | 25 |
| Candidates after dedup from workload cases | 222 |
| Candidates after safety from workload cases | 222 |
| Candidate rows recorded | 222 |
| Safe candidates | 206 |
| Semantically validated candidates | 206 |
| Semantically failed candidates | 16 |
| Promoted candidates | 0 |
| Candidates rejected with reason | 0 |

## Candidate Source Breakdown

| Source | Detail | Candidates | Safe | Validated | Failed | Promoted | Validation rate % | Promotion rate % | Rejection reasons |
|--------|--------|------------|------|-----------|--------|----------|-------------------|------------------|-------------------|
| rule | rule:implicit_to_explicit_join | 67 | 62 | 62 | 5 | 0 | 92.54 | 0.00 |  |
| rule | rule:implicit_to_explicit_join_alternate_order | 67 | 62 | 62 | 5 | 0 | 92.54 | 0.00 |  |
| llm | llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 88 | 82 | 82 | 6 | 0 | 93.18 | 0.00 |  |

## Search-Phase Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Promotion status |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|------------------|
| job_imdb_1a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 15.98 | 16.64 | -4.09 | 0.999990 | -7.10 to -0.62 | pool |
| job_imdb_1b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 13.75 | 13.71 | 0.26 | 0.634829 | -0.82 to 1.52 | pool |
| job_imdb_1c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 13.53 | 13.59 | -0.48 | 0.365171 | -1.80 to 0.96 | pool |
| job_imdb_1d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 16.28 | 16.36 | -0.50 | 0.945284 | -1.29 to -0.03 | pool |
| job_imdb_2a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 34.84 | 34.99 | -0.43 | 0.989575 | -1.24 to 0.34 | pool |
| job_imdb_2b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 34.68 | 34.85 | -0.49 | 0.755077 | -0.85 to 0.50 | pool |
| job_imdb_2c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 23.91 | 24.33 | -1.76 | 0.999141 | -2.77 to -1.09 | pool |
| job_imdb_2d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 41.74 | 42.31 | -1.37 | 0.999844 | -2.38 to -0.54 | pool |
| job_imdb_3a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 142.61 | 143.34 | -0.51 | 0.619467 | -1.08 to 0.23 | pool |
| job_imdb_3b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 95.71 | 95.47 | 0.25 | 0.284929 | -0.24 to 0.66 | pool |
| job_imdb_3c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 208.48 | 207.81 | 0.32 | 0.278057 | -0.75 to 1.30 | pool |
| job_imdb_4a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 118.72 | 120.45 | -1.46 | 0.664910 | -4.02 to 1.05 | pool |
| job_imdb_4b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 26.30 | 26.29 | 0.06 | 0.059538 | -0.34 to 1.64 | pool |
| job_imdb_4c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 200.69 | 198.28 | 1.20 | 0.327719 | -1.55 to 3.59 | pool |
| job_imdb_5a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 48.78 | 48.77 | 0.02 | 0.419696 | -0.66 to 0.66 | pool |
| job_imdb_5b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 57.18 | 57.49 | -0.53 | 0.864497 | -1.16 to 0.26 | pool |
| job_imdb_5c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 126.58 | 127.72 | -0.90 | 0.992731 | -2.22 to 0.22 | pool |
| job_imdb_6a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 150.62 | 150.61 | 0.01 | 0.611716 | -0.49 to 0.43 | pool |
| job_imdb_6b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 81.83 | 81.30 | 0.65 | 0.033332 | -0.51 to 1.50 | pool |
| job_imdb_6c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 127.84 | 128.58 | -0.58 | 0.999208 | -1.62 to 0.03 | pool |
| job_imdb_6d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 185.32 | 184.54 | 0.42 | 0.271264 | -0.49 to 0.93 | pool |
| job_imdb_6e_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 153.08 | 153.09 | -0.01 | 0.491917 | -0.60 to 0.96 | pool |
| job_imdb_6f_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 330.73 | 332.31 | -0.48 | 0.877527 | -1.70 to 0.48 | pool |
| job_imdb_7a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 79.10 | 78.50 | 0.75 | 0.320413 | -0.58 to 1.31 | pool |
| job_imdb_7b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 45.56 | 46.38 | -1.80 | 0.998720 | -2.79 to -0.59 | pool |
| job_imdb_8a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 95.96 | 96.67 | -0.74 | 0.540352 | -4.95 to 1.66 | pool |
| job_imdb_8b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 98.60 | 99.73 | -1.14 | 0.580304 | -3.08 to 3.88 | pool |
| job_imdb_8c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 580.89 | 580.51 | 0.07 | 0.291879 | -1.57 to 1.54 | pool |
| job_imdb_8d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 127.79 | 126.94 | 0.67 | 0.002888 | -0.20 to 1.34 | pool |
| job_imdb_9a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 199.18 | 200.80 | -0.81 | 0.755077 | -1.78 to 0.24 | pool |
| job_imdb_9b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 120.49 | 122.46 | -1.64 | 0.619467 | -6.08 to 2.26 | pool |
| job_imdb_9c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 189.46 | 189.50 | -0.02 | 0.564396 | -3.21 to 3.62 | pool |
| job_imdb_9d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 241.15 | 248.37 | -2.99 | 1.000000 | -3.53 to -2.39 | pool |
| job_imdb_10a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 91.46 | 91.77 | -0.34 | 0.443597 | -1.09 to 1.03 | pool |
| job_imdb_10b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 78.65 | 78.44 | 0.26 | 0.715071 | -1.08 to 1.70 | pool |
| job_imdb_10c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 403.81 | 404.59 | -0.19 | 0.291879 | -0.55 to 0.43 | pool |
| job_imdb_11a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 12.56 | 11.95 | 4.84 | 0.000000 | 3.43 to 6.90 | pool |
| job_imdb_11b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 11.12 | 10.40 | 6.47 | 0.000000 | 4.83 to 7.11 | pool |
| job_imdb_11c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 90.99 | 91.63 | -0.71 | 0.524237 | -2.22 to 0.81 | pool |
| job_imdb_11d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 281.88 | 281.74 | 0.05 | 0.467699 | -2.25 to 1.27 | pool |
| job_imdb_12a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 41.56 | 42.04 | -1.16 | 0.972539 | -1.94 to 0.05 | pool |
| job_imdb_12c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 69.49 | 69.77 | -0.41 | 0.619467 | -1.36 to 0.78 | pool |
| job_imdb_13b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 90.24 | 176.96 | -96.10 | 1.000000 | -98.23 to -93.45 | pool |
| job_imdb_13d_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 98.76 | 98.86 | -0.10 | 0.859957 | -1.28 to 0.74 | pool |
| job_imdb_14a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 62.80 | 63.50 | -1.11 | 0.991784 | -2.56 to -0.17 | pool |
| job_imdb_14c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 105.73 | 106.11 | -0.35 | 0.809101 | -1.41 to 0.97 | pool |
| job_imdb_16a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 127.65 | 126.95 | 0.55 | 0.000333 | -0.04 to 1.38 | pool |
| job_imdb_16b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 585.29 | 589.10 | -0.65 | 0.835765 | -1.52 to 0.63 | pool |
| job_imdb_16c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 171.47 | 171.59 | -0.07 | 0.144683 | -1.20 to 1.22 | pool |
| job_imdb_16d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 160.99 | 160.04 | 0.59 | 0.380533 | -0.57 to 1.44 | pool |
| job_imdb_17a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 295.03 | 298.89 | -1.31 | 0.999990 | -2.52 to -0.80 | pool |
| job_imdb_17b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 456.26 | 459.11 | -0.62 | 0.773918 | -2.39 to 0.60 | pool |
| job_imdb_17c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 447.09 | 448.03 | -0.21 | 0.976370 | -1.37 to 0.42 | pool |
| job_imdb_17d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 469.11 | 470.76 | -0.35 | 0.251381 | -1.40 to 2.11 | pool |
| job_imdb_17e_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 334.40 | 347.40 | -3.89 | 0.999931 | -5.44 to -1.07 | pool |
| job_imdb_17f_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 478.75 | 483.01 | -0.89 | 0.996680 | -1.80 to -0.09 | pool |
| job_imdb_18a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 341.78 | 343.96 | -0.64 | 0.877527 | -1.52 to -0.05 | pool |
| job_imdb_18b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 254.46 | 252.75 | 0.67 | 0.001010 | -0.05 to 1.09 | pool |
| job_imdb_18c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 339.49 | 338.91 | 0.17 | 0.298904 | -0.20 to 0.42 | pool |
| job_imdb_19a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 249.35 | 252.22 | -1.15 | 0.977546 | -4.47 to 0.60 | pool |
| job_imdb_19b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 131.32 | 134.65 | -2.53 | 0.572364 | -6.56 to 4.80 | pool |
| job_imdb_19c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 305.15 | 311.49 | -2.08 | 0.998990 | -4.77 to -0.58 | pool |
| job_imdb_19d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 357.06 | 356.59 | 0.13 | 0.365171 | -1.02 to 0.84 | pool |
| job_imdb_20b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 194.33 | 302.21 | -55.51 | 1.000000 | -57.22 to -54.59 | pool |
| job_imdb_21a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 20.41 | 19.69 | 3.54 | 0.000000 | 2.18 to 4.75 | pool |
| job_imdb_21b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 18.58 | 18.02 | 2.97 | 0.000003 | 2.19 to 4.82 | pool |
| job_imdb_21c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 20.71 | 20.03 | 3.27 | 0.000001 | 1.91 to 4.61 | pool |
| job_imdb_22a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 114.56 | 114.23 | 0.29 | 0.483837 | -1.07 to 1.22 | pool |
| job_imdb_22b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 91.80 | 92.12 | -0.35 | 0.264553 | -1.49 to 1.03 | pool |
| job_imdb_22c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 275.15 | 275.28 | -0.05 | 0.251381 | -0.92 to 1.87 | pool |
| job_imdb_22d_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 418.22 | 420.28 | -0.49 | 0.809101 | -2.05 to 1.80 | pool |
| job_imdb_23a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 120.53 | 119.54 | 0.82 | 0.034946 | -0.79 to 3.16 | pool |
| job_imdb_23b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 80.24 | 80.72 | -0.60 | 0.174606 | -13.52 to 13.62 | pool |
| job_imdb_23c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 126.39 | 126.30 | 0.08 | 0.672281 | -2.10 to 1.70 | pool |
| job_imdb_24a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 244.75 | 239.53 | 2.13 | 0.190899 | -2.31 to 6.39 | pool |
| job_imdb_24b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 117.28 | 114.51 | 2.35 | 0.524237 | -3.21 to 6.56 | pool |
| job_imdb_25a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 297.17 | 295.41 | 0.59 | 0.000519 | 0.15 to 0.92 | pool |
| job_imdb_25b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 90.95 | 90.26 | 0.77 | 0.011705 | 0.05 to 1.62 | pool |
| job_imdb_25c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 446.74 | 446.62 | 0.03 | 0.174606 | -0.30 to 0.44 | pool |
| job_imdb_26c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 224.92 | 314.71 | -39.92 | 1.000000 | -40.55 to -39.04 | pool |
| job_imdb_27b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 16.47 | 19.94 | -21.05 | 1.000000 | -22.62 to -19.51 | pool |
| job_imdb_28a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 188.93 | 190.10 | -0.62 | 0.427636 | -1.20 to 0.32 | pool |
| job_imdb_28b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 118.08 | 117.25 | 0.70 | 0.013114 | -0.14 to 1.42 | pool |
| job_imdb_28c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 210.55 | 211.21 | -0.32 | 0.516163 | -1.30 to 0.89 | pool |
| job_imdb_29b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 123.08 | 121.71 | 1.11 | 0.002169 | -0.04 to 1.78 | pool |
| job_imdb_30a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 272.23 | 271.78 | 0.16 | 0.264553 | -0.34 to 0.61 | pool |
| job_imdb_30c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 363.05 | 364.54 | -0.41 | 0.877527 | -2.26 to 0.77 | pool |
| job_imdb_31a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 257.61 | 257.63 | -0.01 | 0.427636 | -0.55 to 0.76 | pool |
| job_imdb_31c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 303.86 | 303.72 | 0.05 | 0.208065 | -0.51 to 0.49 | pool |
| job_imdb_32a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 4.36 | 4.37 | -0.17 | 0.977546 | -0.83 to 0.67 | pool |
| job_imdb_32b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 18.16 | 18.01 | 0.81 | 0.070142 | -0.57 to 2.13 | pool |
| job_imdb_33a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 25.62 | 24.94 | 2.66 | 0.000040 | 0.83 to 3.67 | pool |
| job_imdb_33b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 41.08 | 38.98 | 5.12 | 0.000000 | 3.65 to 7.28 | pool |
| job_imdb_33c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 36.83 | 36.66 | 0.46 | 0.059538 | -1.02 to 1.76 | pool |

## Held-Out Evidence

Not estimated: no valid held-out benchmark pairs were exported.

## Promoted Query Text

No promoted candidate SQL text was exported.

## H1 Improvement

Attempted templates used for hit-rate denominator: 113

Not estimated: no promoted candidate has held-out paired measurements in this export.

## Equivalence Evidence

| Metric | Value |
|--------|-------|
| Equivalence checks | 222 |
| Passed checks | 206 |
| Failed checks | 16 |

| Method | Passed | Checks | Rows compared total | Rows compared median | Median execution ms |
|--------|--------|--------|---------------------|----------------------|---------------------|
| full_comparison | True | 206 | 206 | 1 | 408.38 |
| full_comparison | False | 16 | 2 | 0 | 0.00 |

Failed equivalence checks:

| Candidate | Method | Check type | Original rows | Candidate rows | Rows compared | Mismatch detail |
|-----------|--------|------------|---------------|----------------|---------------|-----------------|
| 6b880d2b-00c4-4e3d-89f4-8d8c4039e102 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "IO Error: Failed to create directory \"/data/imdb.duckdb.tmp\": Read-only file system", "error_type": "IOException"} |
| 84b5cf80-6c30-4e9e-8e06-37040440efc3 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "IO Error: Failed to create directory \"/data/imdb.duckdb.tmp\": Read-only file system", "error_type": "IOException"} |
| a2f9ba6b-ea4d-4a31-b0d0-57a2f01b0911 | full_comparison | initial | 1 | 1 | 1 | {"reason": "row_multiset_mismatch", "only_in_original": [["str:Afghanistan:24 June 2012", "str:1.0", "str:&Me"]], "only_in_candidate": [["<NULL>", "<NULL>", "<NULL>"]]} |
| 8da44765-e98d-41a6-be8e-2e6e72fca086 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 79729e9b-91fd-47b5-b3ad-4646581ca4fb | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 7c1a66a6-0901-41bc-be39-eb6414beb9aa | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 634e3491-5a24-461d-9ddb-992df8c0d65f | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| f8dfbdc8-866b-491b-ba34-0693be0ba9aa | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 4e99cf79-b8e3-4c1a-a5b5-274de124e472 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| e11a2a0d-5f62-444c-868e-d53832e4774c | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| cd865025-b6f3-46dc-9b49-289bfd613b50 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 7386b099-5960-4e13-89a2-98a6fd00642a | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \"at\"\n\nLINE 3: FROM aka_title AS at,\n                          ^", "error_type": "ParserException"} |
| 5e04176b-7569-4766-9be8-c1fbb7aaff5c | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \".\"\n\nLINE 1: SELECT MIN(at.title) AS aka_title,\n                     ^", "error_type": "ParserException"} |
| 8f2d11b9-4ea4-41e3-bf7b-145d4c741e51 | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \".\"\n\nLINE 1: SELECT MIN(at.title) AS aka_title,\n                     ^", "error_type": "ParserException"} |
| 7d36ebae-fca1-4388-ba62-1bbc8b605e6e | full_comparison | initial | 0 | 0 | 0 | {"side": "original", "reason": "query_execution_error", "message": "Parser Error: syntax error at or near \".\"\n\nLINE 1: SELECT MIN(at.title) AS aka_title,\n                     ^", "error_type": "ParserException"} |
| 3f7feb29-3528-425c-8f71-efe6026b7c03 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "Binder Error: Referenced table \"kt\" not found!\nCandidate tables: \"sub\"\n\nLINE 1: SELECT MIN(kt.kind) AS movie_kind,\n                   ^", "error_type": "BinderException"} |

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
| job_imdb_7c_fixed_literal | completed / no_validated_candidate |  |  | 3 | 2 | 2 | 0 |
| job_imdb_8a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_8b_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_8c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_8d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_9a_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_9b_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_9c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_9d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_10a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_10b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_10c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_11a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_11b_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_11c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_11d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_12a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_12b_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_12c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_13a_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_13b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_13c_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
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
| job_imdb_19b_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_19c_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_19d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_20a_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_20b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_20c_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_21a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_21b_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_21c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_22a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_22b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_22c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_22d_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_23a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_23b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_23c_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_24a_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_24b_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_25a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_25b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_25c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_26a_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_26b_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_26c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_27a_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_27b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_27c_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_28a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_28b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_28c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_29a_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_29b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_29c_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_30a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_30b_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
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
| 6b880d2b-00c4-4e3d-89f4-8d8c4039e102 | 775f29f22388040cba48e7af927042673ae8ac466d236a950f60ad5d16422497 | rule:rule:implicit_to_explicit_join | failed | pool |  |
| 84b5cf80-6c30-4e9e-8e06-37040440efc3 | 775f29f22388040cba48e7af927042673ae8ac466d236a950f60ad5d16422497 | rule:rule:implicit_to_explicit_join_alternate_order | failed | pool |  |
| a2f9ba6b-ea4d-4a31-b0d0-57a2f01b0911 | 62717a70f8a390e448e83b489ff718458d0bd413eb7cc062849095bdd9b079ae | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 8da44765-e98d-41a6-be8e-2e6e72fca086 | 36fe5b1ee963a82e3ee03ad3e0bd2a2ae5d564ffd4e5ca84a64bbe0246d37f80 | rule:rule:implicit_to_explicit_join | failed | pool |  |
| 79729e9b-91fd-47b5-b3ad-4646581ca4fb | 36fe5b1ee963a82e3ee03ad3e0bd2a2ae5d564ffd4e5ca84a64bbe0246d37f80 | rule:rule:implicit_to_explicit_join_alternate_order | failed | pool |  |
| 7c1a66a6-0901-41bc-be39-eb6414beb9aa | 36fe5b1ee963a82e3ee03ad3e0bd2a2ae5d564ffd4e5ca84a64bbe0246d37f80 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 634e3491-5a24-461d-9ddb-992df8c0d65f | 3171ddfdf0b359849bb9835a96e833dc30890114cc9ed388a0c45329aba96928 | rule:rule:implicit_to_explicit_join | failed | pool |  |
| f8dfbdc8-866b-491b-ba34-0693be0ba9aa | 3171ddfdf0b359849bb9835a96e833dc30890114cc9ed388a0c45329aba96928 | rule:rule:implicit_to_explicit_join_alternate_order | failed | pool |  |
| 4e99cf79-b8e3-4c1a-a5b5-274de124e472 | 3171ddfdf0b359849bb9835a96e833dc30890114cc9ed388a0c45329aba96928 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| e11a2a0d-5f62-444c-868e-d53832e4774c | 3c5549f45a287b22ea8a5431e102bda57453b6a47088e474f94b2cf93d305b9d | rule:rule:implicit_to_explicit_join | failed | pool |  |
| cd865025-b6f3-46dc-9b49-289bfd613b50 | 3c5549f45a287b22ea8a5431e102bda57453b6a47088e474f94b2cf93d305b9d | rule:rule:implicit_to_explicit_join_alternate_order | failed | pool |  |
| 7386b099-5960-4e13-89a2-98a6fd00642a | 3c5549f45a287b22ea8a5431e102bda57453b6a47088e474f94b2cf93d305b9d | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 5e04176b-7569-4766-9be8-c1fbb7aaff5c | 577d464ec7c763d83802a1bd19b6072182e2890eec5c0580cdf9548366624eb4 | rule:rule:implicit_to_explicit_join | failed | pool |  |
| 8f2d11b9-4ea4-41e3-bf7b-145d4c741e51 | 577d464ec7c763d83802a1bd19b6072182e2890eec5c0580cdf9548366624eb4 | rule:rule:implicit_to_explicit_join_alternate_order | failed | pool |  |
| 7d36ebae-fca1-4388-ba62-1bbc8b605e6e | 577d464ec7c763d83802a1bd19b6072182e2890eec5c0580cdf9548366624eb4 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 3f7feb29-3528-425c-8f71-efe6026b7c03 | 5b7ac53f0c8f1ec7b919f15ccb26fad88538f9e00242060864e4bd87c0ded3c3 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |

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
