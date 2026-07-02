# Controlled Post-Hoc Analysis

Input directory: `experiment-runs/job-imdb-evaluation/job-imdb-mixed-unraid-20260701-102515`

Generated at: 2026-07-02T06:01:56.0122826Z

## Run Provenance

| Field | Value |
|-------|-------|
| Run ID | job-imdb-mixed-unraid-20260701-102515 |
| Candidate source | mixed |
| Model | qwen3.6:35b-a3b-q4_K_M |
| Scale factor | n/a |
| Workload manifest | /app/job-imdb/job-imdb-mixed-corpus.json |
| Search parameter sets/query | n/a |
| Held-out parameter sets/query | n/a |
| Benchmark iterations | 1 |
| Minimum promotion pairs | 30 |
| Promotion alpha | 0.05 |
| Promotion improvement threshold % | 2.0 |

## Integrity

| Metric | Value |
|--------|-------|
| Benchmark rows | 7140 |
| Valid pairs | 3570 |
| Invalid pairs | 0 |
| Search pairs | 2940 |
| Held-out pairs | 630 |
| Workload case rows | 113 |

## Workload Outcomes

| Status / outcome | Cases | Generated | Returned | Safety-passed | Search pairs | Held-out pairs | Failures |
|------------------|-------|-----------|----------|---------------|--------------|----------------|----------|
| completed / candidate_pool | 77 | 189 | 185 | 185 | 2310 | 0 | 0 |
| completed / no_validated_candidate | 8 | 8 | 8 | 8 | 0 | 0 | 0 |
| completed / held_out_completed | 21 | 41 | 41 | 41 | 630 | 630 | 0 |
| completed / no_candidate | 5 | 5 | 0 | 0 | 0 | 0 | 0 |
| failed / exception | 2 | 4 | 4 | 4 | 0 | 0 | 2 |

## Candidate Funnel

| Stage | Count |
|-------|-------|
| Workload cases | 113 |
| Invocations | 113 |
| Candidates generated from workload cases | 247 |
| Candidates returned from workload cases | 238 |
| Candidates rejected from workload cases | 9 |
| Candidates after dedup from workload cases | 238 |
| Candidates after safety from workload cases | 238 |
| Candidate rows recorded | 238 |
| Safe candidates | 226 |
| Semantically validated candidates | 226 |
| Semantically failed candidates | 12 |
| Promoted candidates | 21 |
| Candidates rejected with reason | 0 |

## Candidate Source Breakdown

| Source | Detail | Candidates | Safe | Validated | Failed | Promoted | Validation rate % | Promotion rate % | Rejection reasons |
|--------|--------|------------|------|-----------|--------|----------|-------------------|------------------|-------------------|
| rule | rule:implicit_to_explicit_join | 67 | 67 | 67 | 0 | 10 | 100.00 | 14.93 |  |
| rule | rule:implicit_to_explicit_join_alternate_order | 67 | 67 | 67 | 0 | 0 | 100.00 | 0.00 |  |
| llm | llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 104 | 92 | 92 | 12 | 11 | 88.46 | 10.58 |  |

## Search-Phase Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Promotion status |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|------------------|
| job_imdb_1a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 43.89 | 44.26 | -0.86 | 0.897295 | -3.16 to 0.64 | pool |
| job_imdb_1b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 40.94 | 41.25 | -0.77 | 0.742076 | -3.35 to 2.06 | pool |
| job_imdb_1c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 42.54 | 39.60 | 6.91 | 0.000000 | 5.35 to 8.35 | pool |
| job_imdb_1d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 41.15 | 41.05 | 0.24 | 0.169371 | -1.33 to 3.33 | pool |
| job_imdb_2a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 551.42 | 553.26 | -0.33 | 0.855317 | -1.14 to 0.15 | pool |
| job_imdb_2b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 540.45 | 541.08 | -0.12 | 0.427636 | -0.41 to 0.53 | pool |
| job_imdb_2c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 514.77 | 515.11 | -0.07 | 0.475763 | -0.51 to 0.65 | pool |
| job_imdb_2d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 710.88 | 708.09 | 0.39 | 0.238553 | -0.23 to 0.69 | pool |
| job_imdb_3a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 125.37 | 124.42 | 0.76 | 0.082092 | -0.27 to 1.81 | pool |
| job_imdb_3b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 83.43 | 83.03 | 0.48 | 0.131061 | -0.82 to 2.15 | pool |
| job_imdb_3c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 245.91 | 245.24 | 0.28 | 0.154260 | -0.42 to 1.30 | pool |
| job_imdb_4a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 80.68 | 80.91 | -0.28 | 0.664910 | -2.11 to 1.20 | pool |
| job_imdb_4b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 45.03 | 44.77 | 0.58 | 0.572364 | -4.08 to 3.36 | pool |
| job_imdb_4c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 88.27 | 88.86 | -0.68 | 0.786023 | -3.08 to 2.11 | pool |
| job_imdb_5a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 111.24 | 108.34 | 2.61 | 0.000001 | 1.70 to 3.11 | pool |
| job_imdb_5b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 101.45 | 101.46 | 0.00 | 0.532301 | -0.82 to 0.82 | pool |
| job_imdb_5c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 816.17 | 817.12 | -0.12 | 0.855317 | -0.77 to 0.49 | pool |
| job_imdb_6a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 12.93 | 13.09 | -1.27 | 0.649984 | -7.96 to 4.32 | pool |
| job_imdb_6b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 254.56 | 255.48 | -0.36 | 0.780017 | -0.80 to 0.46 | pool |
| job_imdb_6c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 8.29 | 8.27 | 0.25 | 0.634829 | -2.88 to 2.47 | pool |
| job_imdb_6d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 3047.18 | 3039.46 | 0.25 | 0.102705 | -0.14 to 0.81 | pool |
| job_imdb_6e_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 13.53 | 13.44 | 0.66 | 0.728736 | -9.69 to 5.39 | pool |
| job_imdb_6f_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 3070.10 | 3069.33 | 0.03 | 0.357566 | -0.42 to 0.51 | pool |
| job_imdb_7a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 1083.84 | 1195.72 | -10.32 | 1.000000 | -11.23 to -9.24 | pool |
| job_imdb_7b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 272.29 | 277.99 | -2.09 | 0.999975 | -2.81 to -1.11 | pool |
| job_imdb_7c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 1404.09 | 2964.54 | -111.14 | 1.000000 | -111.72 to -110.45 | pool |
| job_imdb_8a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 1142.55 | 1143.29 | -0.06 | 0.855317 | -0.70 to 0.66 | pool |
| job_imdb_8b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 123.24 | 123.53 | -0.23 | 0.664910 | -1.07 to 0.44 | pool |
| job_imdb_8c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 2944.58 | 2912.19 | 1.10 | 0.000476 | 0.53 to 1.88 | pool |
| job_imdb_8d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 1333.31 | 1321.02 | 0.92 | 0.004353 | 0.13 to 1.34 | pool |
| job_imdb_9a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 195.78 | 194.97 | 0.42 | 0.202247 | -0.54 to 1.26 | pool |
| job_imdb_9b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 194.84 | 193.62 | 0.63 | 0.232273 | -0.84 to 0.93 | pool |
| job_imdb_9c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 1422.37 | 1430.39 | -0.56 | 0.999068 | -0.83 to -0.22 | pool |
| job_imdb_9d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 2397.45 | 2381.45 | 0.67 | 0.082092 | -1.13 to 8.90 | pool |
| job_imdb_10a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 2017.99 | 2013.87 | 0.20 | 0.005652 | -0.09 to 0.66 | pool |
| job_imdb_10b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 165.20 | 164.86 | 0.20 | 0.226082 | -1.03 to 1.31 | pool |
| job_imdb_10c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 1675.05 | 1672.39 | 0.16 | 0.388284 | -0.38 to 0.78 | pool |
| job_imdb_11a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 51.14 | 52.06 | -1.80 | 0.859957 | -3.33 to 0.79 | pool |
| job_imdb_11b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 8.36 | 7.95 | 4.86 | 0.001094 | 0.08 to 10.62 | pool |
| job_imdb_11c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 173.63 | 168.15 | 3.15 | 0.000000 | 2.85 to 3.78 | pool |
| job_imdb_11d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 157.08 | 187.55 | -19.40 | 1.000000 | -20.01 to -18.14 | pool |
| job_imdb_12a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 156.34 | 156.79 | -0.29 | 0.735447 | -1.49 to 0.95 | pool |
| job_imdb_12c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 574.39 | 575.90 | -0.26 | 0.767727 | -1.13 to 0.41 | pool |
| job_imdb_13a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 1046.80 | 778.27 | 25.65 | 0.000000 | 25.36 to 26.11 | promoted |
| job_imdb_14a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 379.15 | 379.87 | -0.19 | 0.451613 | -0.66 to 0.43 | pool |
| job_imdb_14c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 816.17 | 874.40 | -7.14 | 1.000000 | -7.52 to -6.81 | pool |
| job_imdb_15a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 252.47 | 247.19 | 2.09 | 0.000000 | 1.72 to 2.80 | pool |
| job_imdb_15b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 35.72 | 28.79 | 19.40 | 0.000000 | 15.66 to 21.84 | promoted |
| job_imdb_15c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 481.82 | 430.60 | 10.63 | 0.000000 | 9.94 to 10.95 | promoted |
| job_imdb_15d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 529.18 | 524.43 | 0.90 | 0.000006 | 0.46 to 1.14 | pool |
| job_imdb_16a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 232.10 | 232.29 | -0.08 | 0.451613 | -0.43 to 0.26 | pool |
| job_imdb_16b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 18693.27 | 18691.29 | 0.01 | 0.144683 | -0.12 to 0.21 | pool |
| job_imdb_16c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 1626.55 | 1628.92 | -0.15 | 0.748619 | -0.50 to 0.24 | pool |
| job_imdb_16d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 1304.63 | 1304.34 | 0.02 | 0.271264 | -0.14 to 0.45 | pool |
| job_imdb_17a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 12309.80 | 13393.61 | -8.80 | 1.000000 | -9.08 to -8.59 | pool |
| job_imdb_17b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 10211.54 | 10156.15 | 0.54 | 0.000365 | 0.08 to 0.86 | pool |
| job_imdb_17c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 9919.27 | 9924.84 | -0.06 | 0.357566 | -0.28 to 0.40 | pool |
| job_imdb_17d_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 10083.73 | 10062.28 | 0.21 | 0.052420 | -0.05 to 0.43 | pool |
| job_imdb_17e_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 13485.17 | 13463.96 | 0.16 | 0.126718 | -0.19 to 0.52 | pool |
| job_imdb_17f_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 12569.25 | 12573.01 | -0.03 | 0.388284 | -0.26 to 0.27 | pool |
| job_imdb_18a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 262.09 | 253.29 | 3.36 | 0.000000 | 2.43 to 4.04 | pool |
| job_imdb_18b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 178.03 | 176.59 | 0.81 | 0.122473 | -0.49 to 1.69 | pool |
| job_imdb_18c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 10506.93 | 10796.03 | -2.75 | 1.000000 | -2.99 to -2.58 | pool |
| job_imdb_19a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 217.18 | 197.00 | 9.29 | 0.000000 | 8.53 to 10.10 | promoted |
| job_imdb_19b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 113.07 | 91.20 | 19.34 | 0.000000 | 17.40 to 20.75 | promoted |
| job_imdb_19c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 1850.91 | 16190.48 | -774.73 | 1.000000 | -783.00 to -764.54 | pool |
| job_imdb_20b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 1134.57 | 1334.09 | -17.59 | 1.000000 | -18.25 to -16.94 | pool |
| job_imdb_20c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 539.60 | 1166.29 | -116.14 | 1.000000 | -118.18 to -114.54 | pool |
| job_imdb_21a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 66.71 | 54.49 | 18.32 | 0.000000 | 17.07 to 19.74 | promoted |
| job_imdb_21b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 63.19 | 52.92 | 16.25 | 0.000000 | 15.18 to 17.32 | promoted |
| job_imdb_21c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 66.39 | 55.96 | 15.71 | 0.000000 | 14.26 to 17.16 | promoted |
| job_imdb_22a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 623.69 | 578.92 | 7.18 | 0.000000 | 6.83 to 7.45 | promoted |
| job_imdb_22b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 445.92 | 520.25 | -16.67 | 1.000000 | -17.14 to -16.30 | pool |
| job_imdb_22c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 1992.84 | 980.63 | 50.79 | 0.000000 | 50.61 to 50.86 | promoted |
| job_imdb_22d_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 1129.36 | 3102.06 | -174.67 | 1.000000 | -176.11 to -173.78 | pool |
| job_imdb_23a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 200.87 | 418.18 | -108.19 | 1.000000 | -109.76 to -107.30 | pool |
| job_imdb_23b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 75.62 | 37.23 | 50.76 | 0.000000 | 49.96 to 51.24 | promoted |
| job_imdb_23c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 457.54 | 420.81 | 8.03 | 0.000000 | 7.74 to 8.40 | promoted |
| job_imdb_24a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 606.68 | 1306.11 | -115.29 | 1.000000 | -115.94 to -113.28 | pool |
| job_imdb_24b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 141.91 | 57.26 | 59.65 | 0.000000 | 59.05 to 63.48 | promoted |
| job_imdb_25a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 4186.05 | 2927.79 | 30.06 | 0.000000 | 29.78 to 30.29 | promoted |
| job_imdb_25b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 437.51 | 456.12 | -4.25 | 1.000000 | -4.85 to -3.56 | pool |
| job_imdb_25c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 12222.04 | 11579.65 | 5.26 | 0.000000 | 5.08 to 5.50 | promoted |
| job_imdb_27b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 155.83 | 97.95 | 37.15 | 0.000000 | 36.72 to 37.92 | promoted |
| job_imdb_27c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 181.45 | 100.95 | 44.36 | 0.000000 | 43.88 to 44.70 | promoted |
| job_imdb_28a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 1254.43 | 3056.02 | -143.62 | 1.000000 | -144.06 to -142.72 | pool |
| job_imdb_28c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 1073.90 | 1055.58 | 1.71 | 0.000000 | 1.45 to 2.17 | pool |
| job_imdb_29b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 170.26 | 633.33 | -271.98 | 1.000000 | -273.66 to -270.04 | pool |
| job_imdb_29c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 331.20 | 926.04 | -179.60 | 1.000000 | -180.28 to -179.05 | pool |
| job_imdb_30a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 8707.26 | 635.21 | 92.70 | 0.000000 | 92.66 to 92.75 | promoted |
| job_imdb_30b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 614.94 | 640.29 | -4.12 | 1.000000 | -4.53 to -3.02 | pool |
| job_imdb_30c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 4127.38 | 8415.63 | -103.90 | 1.000000 | -104.46 to -103.46 | pool |
| job_imdb_31a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 2756.77 | 25364.60 | -820.08 | 1.000000 | -821.89 to -819.13 | pool |
| job_imdb_32a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 10.86 | 10.82 | 0.38 | 0.911404 | -4.32 to 4.63 | pool |
| job_imdb_32b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 124.74 | 129.14 | -3.53 | 1.000000 | -3.98 to -2.71 | pool |
| job_imdb_33a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 131.67 | 43.92 | 66.65 | 0.000000 | 66.35 to 66.82 | promoted |
| job_imdb_33b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 122.31 | 40.90 | 66.56 | 0.000000 | 65.96 to 66.84 | promoted |
| job_imdb_33c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 169.64 | 52.26 | 69.19 | 0.000000 | 68.92 to 69.38 | promoted |

## Held-Out Evidence

| Workload | Source | Pairs | Baseline median ms | Candidate median ms | Improvement % | p-value | 95% bootstrap CI % | Decision | Result |
|----------|--------|-------|--------------------|---------------------|---------------|---------|--------------------|----------|--------|
| job_imdb_13a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 1050.20 | 776.72 | 26.04 | 0.000000 | 25.58 to 26.22 | promote | positive pilot evidence |
| job_imdb_15b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 36.18 | 28.40 | 21.52 | 0.000000 | 17.16 to 23.00 | promote | positive pilot evidence |
| job_imdb_15c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 481.05 | 433.02 | 9.98 | 0.000000 | 9.62 to 10.78 | promote | positive pilot evidence |
| job_imdb_19a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 216.02 | 196.01 | 9.26 | 0.000000 | 8.31 to 9.64 | promote | positive pilot evidence |
| job_imdb_19b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 109.74 | 91.33 | 16.77 | 0.000000 | 15.88 to 17.81 | promote | positive pilot evidence |
| job_imdb_21a_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 67.01 | 54.54 | 18.61 | 0.000000 | 16.23 to 19.47 | promote | positive pilot evidence |
| job_imdb_21b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 62.69 | 51.98 | 17.08 | 0.000000 | 14.55 to 18.37 | promote | positive pilot evidence |
| job_imdb_21c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 66.74 | 55.72 | 16.51 | 0.000000 | 14.09 to 17.61 | promote | positive pilot evidence |
| job_imdb_22a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 624.58 | 578.84 | 7.32 | 0.000000 | 7.15 to 7.49 | promote | positive pilot evidence |
| job_imdb_22c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 1992.59 | 981.34 | 50.75 | 0.000000 | 50.62 to 50.88 | promote | positive pilot evidence |
| job_imdb_23b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 75.60 | 36.91 | 51.18 | 0.000000 | 49.59 to 51.57 | promote | positive pilot evidence |
| job_imdb_23c_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 456.98 | 419.26 | 8.25 | 0.000000 | 7.80 to 8.59 | promote | positive pilot evidence |
| job_imdb_24b_fixed_literal | rule:rule:implicit_to_explicit_join | 30 | 143.29 | 52.48 | 63.37 | 0.000000 | 59.62 to 65.47 | promote | positive pilot evidence |
| job_imdb_25a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 4201.70 | 2928.78 | 30.30 | 0.000000 | 29.93 to 30.56 | promote | positive pilot evidence |
| job_imdb_25c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 12220.39 | 11571.21 | 5.31 | 0.000000 | 4.96 to 5.67 | promote | positive pilot evidence |
| job_imdb_27b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 155.83 | 97.89 | 37.18 | 0.000000 | 36.80 to 37.88 | promote | positive pilot evidence |
| job_imdb_27c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 181.01 | 100.41 | 44.53 | 0.000000 | 44.02 to 45.25 | promote | positive pilot evidence |
| job_imdb_30a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 8718.21 | 633.94 | 92.73 | 0.000000 | 92.69 to 92.75 | promote | positive pilot evidence |
| job_imdb_33a_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 131.66 | 43.99 | 66.59 | 0.000000 | 66.39 to 66.69 | promote | positive pilot evidence |
| job_imdb_33b_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 121.77 | 40.22 | 66.97 | 0.000000 | 66.73 to 67.30 | promote | positive pilot evidence |
| job_imdb_33c_fixed_literal | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | 30 | 170.43 | 52.58 | 69.15 | 0.000000 | 68.93 to 69.33 | promote | positive pilot evidence |

## Promoted Query Text

### job_imdb_13a_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 6796c145-e209-4a6d-b58e-a22d88268032 |
| Template fingerprint | 62717a70f8a390e448e83b489ff718458d0bd413eb7cc062849095bdd9b079ae |
| Query file | 13a.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(mi.info) AS release_date,
       MIN(miidx.info) AS rating,
       MIN(t.title) AS german_movie
FROM company_name AS cn,
     company_type AS ct,
     info_type AS it,
     info_type AS it2,
     kind_type AS kt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_info_idx AS miidx,
     title AS t
WHERE cn.country_code ='[de]'
  AND ct.kind ='production companies'
  AND it.info ='rating'
  AND it2.info ='release dates'
  AND kt.kind ='movie'
  AND mi.movie_id = t.id
  AND it2.id = mi.info_type_id
  AND kt.id = t.kind_id
  AND mc.movie_id = t.id
  AND cn.id = mc.company_id
  AND ct.id = mc.company_type_id
  AND miidx.movie_id = t.id
  AND it.id = miidx.info_type_id
  AND mi.movie_id = miidx.movie_id
  AND mi.movie_id = mc.movie_id
  AND miidx.movie_id = mc.movie_id;

``

Promoted SQL:

``sql
SELECT MIN(mi.info) AS release_date,
       MIN(miidx.info) AS rating,
       MIN(t.title) AS german_movie
FROM company_name cn
JOIN movie_companies mc ON cn.id = mc.company_id
JOIN company_type ct ON mc.company_type_id = ct.id
JOIN title t ON mc.movie_id = t.id
JOIN movie_info mi ON t.id = mi.movie_id
JOIN info_type it2 ON mi.info_type_id = it2.id
JOIN movie_info_idx miidx ON t.id = miidx.movie_id
JOIN info_type it ON miidx.info_type_id = it.id
JOIN kind_type kt ON t.kind_id = kt.id
WHERE cn.country_code = '[de]'
  AND ct.kind = 'production companies'
  AND it.info = 'rating'
  AND it2.info = 'release dates'
  AND kt.kind = 'movie';
``

### job_imdb_15b_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 4409112a-bdf8-4810-b105-f0bdcd0d9025 |
| Template fingerprint | 3171ddfdf0b359849bb9835a96e833dc30890114cc9ed388a0c45329aba96928 |
| Query file | 15b.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(mi.info) AS release_date,
       MIN(t.title) AS youtube_movie
FROM aka_title AS at,
     company_name AS cn,
     company_type AS ct,
     info_type AS it1,
     keyword AS k,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     title AS t
WHERE cn.country_code = '[us]'
  AND cn.name = 'YouTube'
  AND it1.info = 'release dates'
  AND mc.note LIKE '%(200%)%'
  AND mc.note LIKE '%(worldwide)%'
  AND mi.note LIKE '%internet%'
  AND mi.info LIKE 'USA:% 200%'
  AND t.production_year BETWEEN 2005 AND 2010
  AND t.id = at.movie_id
  AND t.id = mi.movie_id
  AND t.id = mk.movie_id
  AND t.id = mc.movie_id
  AND mk.movie_id = mi.movie_id
  AND mk.movie_id = mc.movie_id
  AND mk.movie_id = at.movie_id
  AND mi.movie_id = mc.movie_id
  AND mi.movie_id = at.movie_id
  AND mc.movie_id = at.movie_id
  AND k.id = mk.keyword_id
  AND it1.id = mi.info_type_id
  AND cn.id = mc.company_id
  AND ct.id = mc.company_type_id;

``

Promoted SQL:

``sql
SELECT min(mi.info) AS release_date, min(t.title) AS youtube_movie
FROM aka_title AS at INNER JOIN title AS t ON t.id = at.movie_id INNER JOIN movie_info AS mi ON t.id = mi.movie_id AND mi.movie_id = at.movie_id INNER JOIN movie_keyword AS mk ON t.id = mk.movie_id AND mk.movie_id = mi.movie_id AND mk.movie_id = at.movie_id INNER JOIN movie_companies AS mc ON t.id = mc.movie_id AND mk.movie_id = mc.movie_id AND mi.movie_id = mc.movie_id AND mc.movie_id = at.movie_id INNER JOIN keyword AS k ON k.id = mk.keyword_id INNER JOIN info_type AS it1 ON it1.id = mi.info_type_id INNER JOIN company_name AS cn ON cn.id = mc.company_id INNER JOIN company_type AS ct ON ct.id = mc.company_type_id
WHERE cn.country_code = '[us]' AND cn.name = 'YouTube' AND it1.info = 'release dates' AND mc.note LIKE '%(200%)%' AND mc.note LIKE '%(worldwide)%' AND mi.note LIKE '%internet%' AND mi.info LIKE 'USA:% 200%' AND t.production_year BETWEEN 2005 AND 2010;
``

### job_imdb_15c_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | ce717aee-88f2-4662-9818-9352b0a2c63e |
| Template fingerprint | 3c5549f45a287b22ea8a5431e102bda57453b6a47088e474f94b2cf93d305b9d |
| Query file | 15c.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(mi.info) AS release_date,
       MIN(t.title) AS modern_american_internet_movie
FROM aka_title AS at,
     company_name AS cn,
     company_type AS ct,
     info_type AS it1,
     keyword AS k,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     title AS t
WHERE cn.country_code = '[us]'
  AND it1.info = 'release dates'
  AND mi.note LIKE '%internet%'
  AND mi.info IS NOT NULL
  AND (mi.info LIKE 'USA:% 199%'
       OR mi.info LIKE 'USA:% 200%')
  AND t.production_year > 1990
  AND t.id = at.movie_id
  AND t.id = mi.movie_id
  AND t.id = mk.movie_id
  AND t.id = mc.movie_id
  AND mk.movie_id = mi.movie_id
  AND mk.movie_id = mc.movie_id
  AND mk.movie_id = at.movie_id
  AND mi.movie_id = mc.movie_id
  AND mi.movie_id = at.movie_id
  AND mc.movie_id = at.movie_id
  AND k.id = mk.keyword_id
  AND it1.id = mi.info_type_id
  AND cn.id = mc.company_id
  AND ct.id = mc.company_type_id;

``

Promoted SQL:

``sql
SELECT min(mi.info) AS release_date, min(t.title) AS modern_american_internet_movie
FROM aka_title AS at INNER JOIN title AS t ON t.id = at.movie_id INNER JOIN movie_info AS mi ON t.id = mi.movie_id AND mi.movie_id = at.movie_id INNER JOIN movie_keyword AS mk ON t.id = mk.movie_id AND mk.movie_id = mi.movie_id AND mk.movie_id = at.movie_id INNER JOIN movie_companies AS mc ON t.id = mc.movie_id AND mk.movie_id = mc.movie_id AND mi.movie_id = mc.movie_id AND mc.movie_id = at.movie_id INNER JOIN keyword AS k ON k.id = mk.keyword_id INNER JOIN info_type AS it1 ON it1.id = mi.info_type_id INNER JOIN company_name AS cn ON cn.id = mc.company_id INNER JOIN company_type AS ct ON ct.id = mc.company_type_id
WHERE cn.country_code = '[us]' AND it1.info = 'release dates' AND mi.note LIKE '%internet%' AND mi.info IS NOT NULL AND (mi.info LIKE 'USA:% 199%' OR mi.info LIKE 'USA:% 200%') AND t.production_year > 1990;
``

### job_imdb_19a_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 2d440ce0-0368-416d-824e-ad4ba1444938 |
| Template fingerprint | a6d670bc78c659e662860c857085917d25f18aa96acab2b51c1fce9487b5857d |
| Query file | 19a.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(n.name) AS voicing_actress,
       MIN(t.title) AS voiced_movie
FROM aka_name AS an,
     char_name AS chn,
     cast_info AS ci,
     company_name AS cn,
     info_type AS it,
     movie_companies AS mc,
     movie_info AS mi,
     name AS n,
     role_type AS rt,
     title AS t
WHERE ci.note IN ('(voice)',
                  '(voice: Japanese version)',
                  '(voice) (uncredited)',
                  '(voice: English version)')
  AND cn.country_code ='[us]'
  AND it.info = 'release dates'
  AND mc.note IS NOT NULL
  AND (mc.note LIKE '%(USA)%'
       OR mc.note LIKE '%(worldwide)%')
  AND mi.info IS NOT NULL
  AND (mi.info LIKE 'Japan:%200%'
       OR mi.info LIKE 'USA:%200%')
  AND n.gender ='f'
  AND n.name LIKE '%Ang%'
  AND rt.role ='actress'
  AND t.production_year BETWEEN 2005 AND 2009
  AND t.id = mi.movie_id
  AND t.id = mc.movie_id
  AND t.id = ci.movie_id
  AND mc.movie_id = ci.movie_id
  AND mc.movie_id = mi.movie_id
  AND mi.movie_id = ci.movie_id
  AND cn.id = mc.company_id
  AND it.id = mi.info_type_id
  AND n.id = ci.person_id
  AND rt.id = ci.role_id
  AND n.id = an.person_id
  AND ci.person_id = an.person_id
  AND chn.id = ci.person_role_id;

``

Promoted SQL:

``sql
SELECT min(n.name) AS voicing_actress, min(t.title) AS voiced_movie
FROM aka_name AS an INNER JOIN name AS n ON n.id = an.person_id INNER JOIN cast_info AS ci ON n.id = ci.person_id AND ci.person_id = an.person_id INNER JOIN title AS t ON t.id = ci.movie_id INNER JOIN movie_info AS mi ON t.id = mi.movie_id AND mi.movie_id = ci.movie_id INNER JOIN movie_companies AS mc ON t.id = mc.movie_id AND mc.movie_id = ci.movie_id AND mc.movie_id = mi.movie_id INNER JOIN company_name AS cn ON cn.id = mc.company_id INNER JOIN info_type AS it ON it.id = mi.info_type_id INNER JOIN role_type AS rt ON rt.id = ci.role_id INNER JOIN char_name AS chn ON chn.id = ci.person_role_id
WHERE ci.note IN ('(voice)', '(voice: Japanese version)', '(voice) (uncredited)', '(voice: English version)') AND cn.country_code = '[us]' AND it.info = 'release dates' AND mc.note IS NOT NULL AND (mc.note LIKE '%(USA)%' OR mc.note LIKE '%(worldwide)%') AND mi.info IS NOT NULL AND (mi.info LIKE 'Japan:%200%' OR mi.info LIKE 'USA:%200%') AND n.gender = 'f' AND n.name LIKE '%Ang%' AND rt.role = 'actress' AND t.production_year BETWEEN 2005 AND 2009;
``

### job_imdb_19b_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 70514d0e-9f8d-4717-90fc-644f975dc7fc |
| Template fingerprint | 8d24166918763e4cc83ee1706567c3b0b1d5747612ab2e2d219c95f6a3e60405 |
| Query file | 19b.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(n.name) AS voicing_actress,
       MIN(t.title) AS kung_fu_panda
FROM aka_name AS an,
     char_name AS chn,
     cast_info AS ci,
     company_name AS cn,
     info_type AS it,
     movie_companies AS mc,
     movie_info AS mi,
     name AS n,
     role_type AS rt,
     title AS t
WHERE ci.note = '(voice)'
  AND cn.country_code ='[us]'
  AND it.info = 'release dates'
  AND mc.note LIKE '%(200%)%'
  AND (mc.note LIKE '%(USA)%'
       OR mc.note LIKE '%(worldwide)%')
  AND mi.info IS NOT NULL
  AND (mi.info LIKE 'Japan:%2007%'
       OR mi.info LIKE 'USA:%2008%')
  AND n.gender ='f'
  AND n.name LIKE '%Angel%'
  AND rt.role ='actress'
  AND t.production_year BETWEEN 2007 AND 2008
  AND t.title LIKE '%Kung%Fu%Panda%'
  AND t.id = mi.movie_id
  AND t.id = mc.movie_id
  AND t.id = ci.movie_id
  AND mc.movie_id = ci.movie_id
  AND mc.movie_id = mi.movie_id
  AND mi.movie_id = ci.movie_id
  AND cn.id = mc.company_id
  AND it.id = mi.info_type_id
  AND n.id = ci.person_id
  AND rt.id = ci.role_id
  AND n.id = an.person_id
  AND ci.person_id = an.person_id
  AND chn.id = ci.person_role_id;

``

Promoted SQL:

``sql
SELECT min(n.name) AS voicing_actress, min(t.title) AS kung_fu_panda
FROM aka_name AS an INNER JOIN name AS n ON n.id = an.person_id INNER JOIN cast_info AS ci ON n.id = ci.person_id AND ci.person_id = an.person_id INNER JOIN title AS t ON t.id = ci.movie_id INNER JOIN movie_info AS mi ON t.id = mi.movie_id AND mi.movie_id = ci.movie_id INNER JOIN movie_companies AS mc ON t.id = mc.movie_id AND mc.movie_id = ci.movie_id AND mc.movie_id = mi.movie_id INNER JOIN company_name AS cn ON cn.id = mc.company_id INNER JOIN info_type AS it ON it.id = mi.info_type_id INNER JOIN role_type AS rt ON rt.id = ci.role_id INNER JOIN char_name AS chn ON chn.id = ci.person_role_id
WHERE ci.note = '(voice)' AND cn.country_code = '[us]' AND it.info = 'release dates' AND mc.note LIKE '%(200%)%' AND (mc.note LIKE '%(USA)%' OR mc.note LIKE '%(worldwide)%') AND mi.info IS NOT NULL AND (mi.info LIKE 'Japan:%2007%' OR mi.info LIKE 'USA:%2008%') AND n.gender = 'f' AND n.name LIKE '%Angel%' AND rt.role = 'actress' AND t.production_year BETWEEN 2007 AND 2008 AND t.title LIKE '%Kung%Fu%Panda%';
``

### job_imdb_21a_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | bbb04e13-c8e4-4fe9-80d0-5e954c7401e3 |
| Template fingerprint | e91787ff551e5ddf95bf51f9761f402465d8b45c0306a3a346e1824b6c9e14af |
| Query file | 21a.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn.name) AS company_name,
       MIN(lt.link) AS link_type,
       MIN(t.title) AS western_follow_up
FROM company_name AS cn,
     company_type AS ct,
     keyword AS k,
     link_type AS lt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     movie_link AS ml,
     title AS t
WHERE cn.country_code !='[pl]'
  AND (cn.name LIKE '%Film%'
       OR cn.name LIKE '%Warner%')
  AND ct.kind ='production companies'
  AND k.keyword ='sequel'
  AND lt.link LIKE '%follow%'
  AND mc.note IS NULL
  AND mi.info IN ('Sweden',
                  'Norway',
                  'Germany',
                  'Denmark',
                  'Swedish',
                  'Denish',
                  'Norwegian',
                  'German')
  AND t.production_year BETWEEN 1950 AND 2000
  AND lt.id = ml.link_type_id
  AND ml.movie_id = t.id
  AND t.id = mk.movie_id
  AND mk.keyword_id = k.id
  AND t.id = mc.movie_id
  AND mc.company_type_id = ct.id
  AND mc.company_id = cn.id
  AND mi.movie_id = t.id
  AND ml.movie_id = mk.movie_id
  AND ml.movie_id = mc.movie_id
  AND mk.movie_id = mc.movie_id
  AND ml.movie_id = mi.movie_id
  AND mk.movie_id = mi.movie_id
  AND mc.movie_id = mi.movie_id;

``

Promoted SQL:

``sql
SELECT min(cn.name) AS company_name, min(lt.link) AS link_type, min(t.title) AS western_follow_up
FROM company_name AS cn INNER JOIN movie_companies AS mc ON mc.company_id = cn.id INNER JOIN title AS t ON t.id = mc.movie_id INNER JOIN movie_link AS ml ON ml.movie_id = t.id AND ml.movie_id = mc.movie_id INNER JOIN link_type AS lt ON lt.id = ml.link_type_id INNER JOIN movie_keyword AS mk ON t.id = mk.movie_id AND ml.movie_id = mk.movie_id AND mk.movie_id = mc.movie_id INNER JOIN keyword AS k ON mk.keyword_id = k.id INNER JOIN company_type AS ct ON mc.company_type_id = ct.id INNER JOIN movie_info AS mi ON mi.movie_id = t.id AND ml.movie_id = mi.movie_id AND mk.movie_id = mi.movie_id AND mc.movie_id = mi.movie_id
WHERE cn.country_code <> '[pl]' AND (cn.name LIKE '%Film%' OR cn.name LIKE '%Warner%') AND ct.kind = 'production companies' AND k.keyword = 'sequel' AND lt.link LIKE '%follow%' AND mc.note IS NULL AND mi.info IN ('Sweden', 'Norway', 'Germany', 'Denmark', 'Swedish', 'Denish', 'Norwegian', 'German') AND t.production_year BETWEEN 1950 AND 2000;
``

### job_imdb_21b_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | a54ee33d-4563-4206-8665-8f065960f1ca |
| Template fingerprint | 8e033eaed01490cbc286d04888763d59dc47a71e2836ebab799a699afe3b7a06 |
| Query file | 21b.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn.name) AS company_name,
       MIN(lt.link) AS link_type,
       MIN(t.title) AS german_follow_up
FROM company_name AS cn,
     company_type AS ct,
     keyword AS k,
     link_type AS lt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     movie_link AS ml,
     title AS t
WHERE cn.country_code !='[pl]'
  AND (cn.name LIKE '%Film%'
       OR cn.name LIKE '%Warner%')
  AND ct.kind ='production companies'
  AND k.keyword ='sequel'
  AND lt.link LIKE '%follow%'
  AND mc.note IS NULL
  AND mi.info IN ('Germany',
                  'German')
  AND t.production_year BETWEEN 2000 AND 2010
  AND lt.id = ml.link_type_id
  AND ml.movie_id = t.id
  AND t.id = mk.movie_id
  AND mk.keyword_id = k.id
  AND t.id = mc.movie_id
  AND mc.company_type_id = ct.id
  AND mc.company_id = cn.id
  AND mi.movie_id = t.id
  AND ml.movie_id = mk.movie_id
  AND ml.movie_id = mc.movie_id
  AND mk.movie_id = mc.movie_id
  AND ml.movie_id = mi.movie_id
  AND mk.movie_id = mi.movie_id
  AND mc.movie_id = mi.movie_id;

``

Promoted SQL:

``sql
SELECT min(cn.name) AS company_name, min(lt.link) AS link_type, min(t.title) AS german_follow_up
FROM company_name AS cn INNER JOIN movie_companies AS mc ON mc.company_id = cn.id INNER JOIN title AS t ON t.id = mc.movie_id INNER JOIN movie_link AS ml ON ml.movie_id = t.id AND ml.movie_id = mc.movie_id INNER JOIN link_type AS lt ON lt.id = ml.link_type_id INNER JOIN movie_keyword AS mk ON t.id = mk.movie_id AND ml.movie_id = mk.movie_id AND mk.movie_id = mc.movie_id INNER JOIN keyword AS k ON mk.keyword_id = k.id INNER JOIN company_type AS ct ON mc.company_type_id = ct.id INNER JOIN movie_info AS mi ON mi.movie_id = t.id AND ml.movie_id = mi.movie_id AND mk.movie_id = mi.movie_id AND mc.movie_id = mi.movie_id
WHERE cn.country_code <> '[pl]' AND (cn.name LIKE '%Film%' OR cn.name LIKE '%Warner%') AND ct.kind = 'production companies' AND k.keyword = 'sequel' AND lt.link LIKE '%follow%' AND mc.note IS NULL AND mi.info IN ('Germany', 'German') AND t.production_year BETWEEN 2000 AND 2010;
``

### job_imdb_21c_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 22c33e3f-b5cc-4900-88e9-1bf5abcc3257 |
| Template fingerprint | 122444bb5bdb5e4339e5abb5ff4d3e77177fa83b404cb9bd6ff6c989aeb7b1c7 |
| Query file | 21c.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn.name) AS company_name,
       MIN(lt.link) AS link_type,
       MIN(t.title) AS western_follow_up
FROM company_name AS cn,
     company_type AS ct,
     keyword AS k,
     link_type AS lt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     movie_link AS ml,
     title AS t
WHERE cn.country_code !='[pl]'
  AND (cn.name LIKE '%Film%'
       OR cn.name LIKE '%Warner%')
  AND ct.kind ='production companies'
  AND k.keyword ='sequel'
  AND lt.link LIKE '%follow%'
  AND mc.note IS NULL
  AND mi.info IN ('Sweden',
                  'Norway',
                  'Germany',
                  'Denmark',
                  'Swedish',
                  'Denish',
                  'Norwegian',
                  'German',
                  'English')
  AND t.production_year BETWEEN 1950 AND 2010
  AND lt.id = ml.link_type_id
  AND ml.movie_id = t.id
  AND t.id = mk.movie_id
  AND mk.keyword_id = k.id
  AND t.id = mc.movie_id
  AND mc.company_type_id = ct.id
  AND mc.company_id = cn.id
  AND mi.movie_id = t.id
  AND ml.movie_id = mk.movie_id
  AND ml.movie_id = mc.movie_id
  AND mk.movie_id = mc.movie_id
  AND ml.movie_id = mi.movie_id
  AND mk.movie_id = mi.movie_id
  AND mc.movie_id = mi.movie_id;

``

Promoted SQL:

``sql
SELECT min(cn.name) AS company_name, min(lt.link) AS link_type, min(t.title) AS western_follow_up
FROM company_name AS cn INNER JOIN movie_companies AS mc ON mc.company_id = cn.id INNER JOIN title AS t ON t.id = mc.movie_id INNER JOIN movie_link AS ml ON ml.movie_id = t.id AND ml.movie_id = mc.movie_id INNER JOIN link_type AS lt ON lt.id = ml.link_type_id INNER JOIN movie_keyword AS mk ON t.id = mk.movie_id AND ml.movie_id = mk.movie_id AND mk.movie_id = mc.movie_id INNER JOIN keyword AS k ON mk.keyword_id = k.id INNER JOIN company_type AS ct ON mc.company_type_id = ct.id INNER JOIN movie_info AS mi ON mi.movie_id = t.id AND ml.movie_id = mi.movie_id AND mk.movie_id = mi.movie_id AND mc.movie_id = mi.movie_id
WHERE cn.country_code <> '[pl]' AND (cn.name LIKE '%Film%' OR cn.name LIKE '%Warner%') AND ct.kind = 'production companies' AND k.keyword = 'sequel' AND lt.link LIKE '%follow%' AND mc.note IS NULL AND mi.info IN ('Sweden', 'Norway', 'Germany', 'Denmark', 'Swedish', 'Denish', 'Norwegian', 'German', 'English') AND t.production_year BETWEEN 1950 AND 2010;
``

### job_imdb_22a_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 9fc8860b-3878-4422-a6d4-0884ab3ba313 |
| Template fingerprint | f72c0b0b2163aa2901a756889636a934dce86e816cde9a59771c9f86df0d242c |
| Query file | 22a.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn.name) AS movie_company,
       MIN(mi_idx.info) AS rating,
       MIN(t.title) AS western_violent_movie
FROM company_name AS cn,
     company_type AS ct,
     info_type AS it1,
     info_type AS it2,
     keyword AS k,
     kind_type AS kt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_info_idx AS mi_idx,
     movie_keyword AS mk,
     title AS t
WHERE cn.country_code != '[us]'
  AND it1.info = 'countries'
  AND it2.info = 'rating'
  AND k.keyword IN ('murder',
                    'murder-in-title',
                    'blood',
                    'violence')
  AND kt.kind IN ('movie',
                  'episode')
  AND mc.note NOT LIKE '%(USA)%'
  AND mc.note LIKE '%(200%)%'
  AND mi.info IN ('Germany',
                  'German',
                  'USA',
                  'American')
  AND mi_idx.info < '7.0'
  AND t.production_year > 2008
  AND kt.id = t.kind_id
  AND t.id = mi.movie_id
  AND t.id = mk.movie_id
  AND t.id = mi_idx.movie_id
  AND t.id = mc.movie_id
  AND mk.movie_id = mi.movie_id
  AND mk.movie_id = mi_idx.movie_id
  AND mk.movie_id = mc.movie_id
  AND mi.movie_id = mi_idx.movie_id
  AND mi.movie_id = mc.movie_id
  AND mc.movie_id = mi_idx.movie_id
  AND k.id = mk.keyword_id
  AND it1.id = mi.info_type_id
  AND it2.id = mi_idx.info_type_id
  AND ct.id = mc.company_type_id
  AND cn.id = mc.company_id;

``

Promoted SQL:

``sql
SELECT MIN(cn.name) AS movie_company,
       MIN(mi_idx.info) AS rating,
       MIN(t.title) AS western_violent_movie
FROM title AS t
JOIN kind_type AS kt ON kt.id = t.kind_id
JOIN movie_info AS mi ON mi.movie_id = t.id
JOIN info_type AS it1 ON it1.id = mi.info_type_id
JOIN movie_keyword AS mk ON mk.movie_id = t.id
JOIN keyword AS k ON k.id = mk.keyword_id
JOIN movie_info_idx AS mi_idx ON mi_idx.movie_id = t.id
JOIN info_type AS it2 ON it2.id = mi_idx.info_type_id
JOIN movie_companies AS mc ON mc.movie_id = t.id
JOIN company_type AS ct ON ct.id = mc.company_type_id
JOIN company_name AS cn ON cn.id = mc.company_id
WHERE kt.kind IN ('movie', 'episode')
  AND it1.info = 'countries'
  AND mi.info IN ('Germany', 'German', 'USA', 'American')
  AND k.keyword IN ('murder', 'murder-in-title', 'blood', 'violence')
  AND mi_idx.info < '7.0'
  AND it2.info = 'rating'
  AND mc.note NOT LIKE '%(USA)%'
  AND mc.note LIKE '%(200%)%'
  AND cn.country_code != '[us]'
  AND t.production_year > 2008;
``

### job_imdb_22c_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | c974fa16-9f0b-450f-97df-44eacdf672a9 |
| Template fingerprint | 0092ce1bc11bca0b087a3e00fe8b24f48309deb5a4d95d86efa9d34529a6399a |
| Query file | 22c.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn.name) AS movie_company,
       MIN(mi_idx.info) AS rating,
       MIN(t.title) AS western_violent_movie
FROM company_name AS cn,
     company_type AS ct,
     info_type AS it1,
     info_type AS it2,
     keyword AS k,
     kind_type AS kt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_info_idx AS mi_idx,
     movie_keyword AS mk,
     title AS t
WHERE cn.country_code != '[us]'
  AND it1.info = 'countries'
  AND it2.info = 'rating'
  AND k.keyword IN ('murder',
                    'murder-in-title',
                    'blood',
                    'violence')
  AND kt.kind IN ('movie',
                  'episode')
  AND mc.note NOT LIKE '%(USA)%'
  AND mc.note LIKE '%(200%)%'
  AND mi.info IN ('Sweden',
                  'Norway',
                  'Germany',
                  'Denmark',
                  'Swedish',
                  'Danish',
                  'Norwegian',
                  'German',
                  'USA',
                  'American')
  AND mi_idx.info < '8.5'
  AND t.production_year > 2005
  AND kt.id = t.kind_id
  AND t.id = mi.movie_id
  AND t.id = mk.movie_id
  AND t.id = mi_idx.movie_id
  AND t.id = mc.movie_id
  AND mk.movie_id = mi.movie_id
  AND mk.movie_id = mi_idx.movie_id
  AND mk.movie_id = mc.movie_id
  AND mi.movie_id = mi_idx.movie_id
  AND mi.movie_id = mc.movie_id
  AND mc.movie_id = mi_idx.movie_id
  AND k.id = mk.keyword_id
  AND it1.id = mi.info_type_id
  AND it2.id = mi_idx.info_type_id
  AND ct.id = mc.company_type_id
  AND cn.id = mc.company_id;

``

Promoted SQL:

``sql
SELECT MIN(cn.name) AS movie_company,
       MIN(mi_idx.info) AS rating,
       MIN(t.title) AS western_violent_movie
FROM title t
JOIN kind_type kt ON kt.id = t.kind_id
JOIN movie_info mi ON t.id = mi.movie_id
JOIN info_type it1 ON it1.id = mi.info_type_id
JOIN movie_info_idx mi_idx ON t.id = mi_idx.movie_id
JOIN info_type it2 ON it2.id = mi_idx.info_type_id
JOIN movie_keyword mk ON t.id = mk.movie_id
JOIN keyword k ON k.id = mk.keyword_id
JOIN movie_companies mc ON t.id = mc.movie_id
JOIN company_type ct ON ct.id = mc.company_type_id
JOIN company_name cn ON cn.id = mc.company_id
WHERE cn.country_code != '[us]'
  AND it1.info = 'countries'
  AND it2.info = 'rating'
  AND k.keyword IN ('murder', 'murder-in-title', 'blood', 'violence')
  AND kt.kind IN ('movie', 'episode')
  AND mc.note NOT LIKE '%(USA)%'
  AND mc.note LIKE '%(200%)%'
  AND mi.info IN ('Sweden', 'Norway', 'Germany', 'Denmark', 'Swedish', 'Danish', 'Norwegian', 'German', 'USA', 'American')
  AND mi_idx.info < '8.5'
  AND t.production_year > 2005;
``

### job_imdb_23b_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 118a8ece-becf-4fce-aefe-172a6e5871f4 |
| Template fingerprint | 74c4cb7f9107122dee91a0a5ca33c8162e4ad828c6d4efb9b69ea960566e438d |
| Query file | 23b.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(kt.kind) AS movie_kind,
       MIN(t.title) AS complete_nerdy_internet_movie
FROM complete_cast AS cc,
     comp_cast_type AS cct1,
     company_name AS cn,
     company_type AS ct,
     info_type AS it1,
     keyword AS k,
     kind_type AS kt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     title AS t
WHERE cct1.kind = 'complete+verified'
  AND cn.country_code = '[us]'
  AND it1.info = 'release dates'
  AND k.keyword IN ('nerd',
                    'loner',
                    'alienation',
                    'dignity')
  AND kt.kind IN ('movie')
  AND mi.note LIKE '%internet%'
  AND mi.info LIKE 'USA:% 200%'
  AND t.production_year > 2000
  AND kt.id = t.kind_id
  AND t.id = mi.movie_id
  AND t.id = mk.movie_id
  AND t.id = mc.movie_id
  AND t.id = cc.movie_id
  AND mk.movie_id = mi.movie_id
  AND mk.movie_id = mc.movie_id
  AND mk.movie_id = cc.movie_id
  AND mi.movie_id = mc.movie_id
  AND mi.movie_id = cc.movie_id
  AND mc.movie_id = cc.movie_id
  AND k.id = mk.keyword_id
  AND it1.id = mi.info_type_id
  AND cn.id = mc.company_id
  AND ct.id = mc.company_type_id
  AND cct1.id = cc.status_id;

``

Promoted SQL:

``sql
SELECT min(kt.kind) AS movie_kind, min(t.title) AS complete_nerdy_internet_movie
FROM complete_cast AS cc INNER JOIN title AS t ON t.id = cc.movie_id INNER JOIN kind_type AS kt ON kt.id = t.kind_id INNER JOIN movie_info AS mi ON t.id = mi.movie_id AND mi.movie_id = cc.movie_id INNER JOIN movie_keyword AS mk ON t.id = mk.movie_id AND mk.movie_id = mi.movie_id AND mk.movie_id = cc.movie_id INNER JOIN movie_companies AS mc ON t.id = mc.movie_id AND mk.movie_id = mc.movie_id AND mi.movie_id = mc.movie_id AND mc.movie_id = cc.movie_id INNER JOIN keyword AS k ON k.id = mk.keyword_id INNER JOIN info_type AS it1 ON it1.id = mi.info_type_id INNER JOIN company_name AS cn ON cn.id = mc.company_id INNER JOIN company_type AS ct ON ct.id = mc.company_type_id INNER JOIN comp_cast_type AS cct1 ON cct1.id = cc.status_id
WHERE cct1.kind = 'complete+verified' AND cn.country_code = '[us]' AND it1.info = 'release dates' AND k.keyword IN ('nerd', 'loner', 'alienation', 'dignity') AND kt.kind IN ('movie') AND mi.note LIKE '%internet%' AND mi.info LIKE 'USA:% 200%' AND t.production_year > 2000;
``

### job_imdb_23c_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | b117f440-8c82-4417-9857-ff2740f7a9af |
| Template fingerprint | 641d3070316715f70424a099e55dfc74e6e7239bb0d897fefa6af0070b127305 |
| Query file | 23c.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(kt.kind) AS movie_kind,
       MIN(t.title) AS complete_us_internet_movie
FROM complete_cast AS cc,
     comp_cast_type AS cct1,
     company_name AS cn,
     company_type AS ct,
     info_type AS it1,
     keyword AS k,
     kind_type AS kt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     title AS t
WHERE cct1.kind = 'complete+verified'
  AND cn.country_code = '[us]'
  AND it1.info = 'release dates'
  AND kt.kind IN ('movie',
                  'tv movie',
                  'video movie',
                  'video game')
  AND mi.note LIKE '%internet%'
  AND mi.info IS NOT NULL
  AND (mi.info LIKE 'USA:% 199%'
       OR mi.info LIKE 'USA:% 200%')
  AND t.production_year > 1990
  AND kt.id = t.kind_id
  AND t.id = mi.movie_id
  AND t.id = mk.movie_id
  AND t.id = mc.movie_id
  AND t.id = cc.movie_id
  AND mk.movie_id = mi.movie_id
  AND mk.movie_id = mc.movie_id
  AND mk.movie_id = cc.movie_id
  AND mi.movie_id = mc.movie_id
  AND mi.movie_id = cc.movie_id
  AND mc.movie_id = cc.movie_id
  AND k.id = mk.keyword_id
  AND it1.id = mi.info_type_id
  AND cn.id = mc.company_id
  AND ct.id = mc.company_type_id
  AND cct1.id = cc.status_id;

``

Promoted SQL:

``sql
SELECT min(kt.kind) AS movie_kind, min(t.title) AS complete_us_internet_movie
FROM complete_cast AS cc INNER JOIN title AS t ON t.id = cc.movie_id INNER JOIN kind_type AS kt ON kt.id = t.kind_id INNER JOIN movie_info AS mi ON t.id = mi.movie_id AND mi.movie_id = cc.movie_id INNER JOIN movie_keyword AS mk ON t.id = mk.movie_id AND mk.movie_id = mi.movie_id AND mk.movie_id = cc.movie_id INNER JOIN movie_companies AS mc ON t.id = mc.movie_id AND mk.movie_id = mc.movie_id AND mi.movie_id = mc.movie_id AND mc.movie_id = cc.movie_id INNER JOIN keyword AS k ON k.id = mk.keyword_id INNER JOIN info_type AS it1 ON it1.id = mi.info_type_id INNER JOIN company_name AS cn ON cn.id = mc.company_id INNER JOIN company_type AS ct ON ct.id = mc.company_type_id INNER JOIN comp_cast_type AS cct1 ON cct1.id = cc.status_id
WHERE cct1.kind = 'complete+verified' AND cn.country_code = '[us]' AND it1.info = 'release dates' AND kt.kind IN ('movie', 'tv movie', 'video movie', 'video game') AND mi.note LIKE '%internet%' AND mi.info IS NOT NULL AND (mi.info LIKE 'USA:% 199%' OR mi.info LIKE 'USA:% 200%') AND t.production_year > 1990;
``

### job_imdb_24b_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 72a8e250-7921-48ba-af84-293aeef24d33 |
| Template fingerprint | 95c5739c8905e37a39898528f1d10f3c69052421df83f4052bacbb12af496d9f |
| Query file | 24b.sql |
| Source | rule:rule:implicit_to_explicit_join |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(chn.name) AS voiced_char_name,
       MIN(n.name) AS voicing_actress_name,
       MIN(t.title) AS kung_fu_panda
FROM aka_name AS an,
     char_name AS chn,
     cast_info AS ci,
     company_name AS cn,
     info_type AS it,
     keyword AS k,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     name AS n,
     role_type AS rt,
     title AS t
WHERE ci.note IN ('(voice)',
                  '(voice: Japanese version)',
                  '(voice) (uncredited)',
                  '(voice: English version)')
  AND cn.country_code ='[us]'
  AND cn.name = 'DreamWorks Animation'
  AND it.info = 'release dates'
  AND k.keyword IN ('hero',
                    'martial-arts',
                    'hand-to-hand-combat',
                    'computer-animated-movie')
  AND mi.info IS NOT NULL
  AND (mi.info LIKE 'Japan:%201%'
       OR mi.info LIKE 'USA:%201%')
  AND n.gender ='f'
  AND n.name LIKE '%An%'
  AND rt.role ='actress'
  AND t.production_year > 2010
  AND t.title LIKE 'Kung Fu Panda%'
  AND t.id = mi.movie_id
  AND t.id = mc.movie_id
  AND t.id = ci.movie_id
  AND t.id = mk.movie_id
  AND mc.movie_id = ci.movie_id
  AND mc.movie_id = mi.movie_id
  AND mc.movie_id = mk.movie_id
  AND mi.movie_id = ci.movie_id
  AND mi.movie_id = mk.movie_id
  AND ci.movie_id = mk.movie_id
  AND cn.id = mc.company_id
  AND it.id = mi.info_type_id
  AND n.id = ci.person_id
  AND rt.id = ci.role_id
  AND n.id = an.person_id
  AND ci.person_id = an.person_id
  AND chn.id = ci.person_role_id
  AND k.id = mk.keyword_id;

``

Promoted SQL:

``sql
SELECT min(chn.name) AS voiced_char_name, min(n.name) AS voicing_actress_name, min(t.title) AS kung_fu_panda
FROM aka_name AS an INNER JOIN name AS n ON n.id = an.person_id INNER JOIN cast_info AS ci ON n.id = ci.person_id AND ci.person_id = an.person_id INNER JOIN title AS t ON t.id = ci.movie_id INNER JOIN movie_info AS mi ON t.id = mi.movie_id AND mi.movie_id = ci.movie_id INNER JOIN movie_companies AS mc ON t.id = mc.movie_id AND mc.movie_id = ci.movie_id AND mc.movie_id = mi.movie_id INNER JOIN movie_keyword AS mk ON t.id = mk.movie_id AND mc.movie_id = mk.movie_id AND mi.movie_id = mk.movie_id AND ci.movie_id = mk.movie_id INNER JOIN company_name AS cn ON cn.id = mc.company_id INNER JOIN info_type AS it ON it.id = mi.info_type_id INNER JOIN role_type AS rt ON rt.id = ci.role_id INNER JOIN char_name AS chn ON chn.id = ci.person_role_id INNER JOIN keyword AS k ON k.id = mk.keyword_id
WHERE ci.note IN ('(voice)', '(voice: Japanese version)', '(voice) (uncredited)', '(voice: English version)') AND cn.country_code = '[us]' AND cn.name = 'DreamWorks Animation' AND it.info = 'release dates' AND k.keyword IN ('hero', 'martial-arts', 'hand-to-hand-combat', 'computer-animated-movie') AND mi.info IS NOT NULL AND (mi.info LIKE 'Japan:%201%' OR mi.info LIKE 'USA:%201%') AND n.gender = 'f' AND n.name LIKE '%An%' AND rt.role = 'actress' AND t.production_year > 2010 AND t.title LIKE 'Kung Fu Panda%';
``

### job_imdb_25a_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | c27f1cbc-49d8-4be2-bb29-19762a07f566 |
| Template fingerprint | 23839bacad13e78a23750a5368f58e1e8d67cad67c72ac5dd44576228ae78d27 |
| Query file | 25a.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(mi.info) AS movie_budget,
       MIN(mi_idx.info) AS movie_votes,
       MIN(n.name) AS male_writer,
       MIN(t.title) AS violent_movie_title
FROM cast_info AS ci,
     info_type AS it1,
     info_type AS it2,
     keyword AS k,
     movie_info AS mi,
     movie_info_idx AS mi_idx,
     movie_keyword AS mk,
     name AS n,
     title AS t
WHERE ci.note IN ('(writer)',
                  '(head writer)',
                  '(written by)',
                  '(story)',
                  '(story editor)')
  AND it1.info = 'genres'
  AND it2.info = 'votes'
  AND k.keyword IN ('murder',
                    'blood',
                    'gore',
                    'death',
                    'female-nudity')
  AND mi.info = 'Horror'
  AND n.gender = 'm'
  AND t.id = mi.movie_id
  AND t.id = mi_idx.movie_id
  AND t.id = ci.movie_id
  AND t.id = mk.movie_id
  AND ci.movie_id = mi.movie_id
  AND ci.movie_id = mi_idx.movie_id
  AND ci.movie_id = mk.movie_id
  AND mi.movie_id = mi_idx.movie_id
  AND mi.movie_id = mk.movie_id
  AND mi_idx.movie_id = mk.movie_id
  AND n.id = ci.person_id
  AND it1.id = mi.info_type_id
  AND it2.id = mi_idx.info_type_id
  AND k.id = mk.keyword_id;

``

Promoted SQL:

``sql
SELECT MIN(mi.info) AS movie_budget,
       MIN(mi_idx.info) AS movie_votes,
       MIN(n.name) AS male_writer,
       MIN(t.title) AS violent_movie_title
FROM title t
JOIN movie_info mi ON t.id = mi.movie_id
JOIN movie_info_idx mi_idx ON mi.movie_id = mi_idx.movie_id
JOIN cast_info ci ON mi.movie_id = ci.movie_id
JOIN movie_keyword mk ON mi.movie_id = mk.movie_id
JOIN name n ON ci.person_id = n.id
JOIN info_type it1 ON mi.info_type_id = it1.id
JOIN info_type it2 ON mi_idx.info_type_id = it2.id
JOIN keyword k ON mk.keyword_id = k.id
WHERE ci.note IN ('(writer)', '(head writer)', '(written by)', '(story)', '(story editor)')
  AND it1.info = 'genres'
  AND it2.info = 'votes'
  AND k.keyword IN ('murder', 'blood', 'gore', 'death', 'female-nudity')
  AND mi.info = 'Horror'
  AND n.gender = 'm';
``

### job_imdb_25c_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 2e63fbde-de29-4c47-b49c-ebb3de6b5ea5 |
| Template fingerprint | 4e791e7aa745860436cfcbbbe1faac96c818e047868b663130263fe955fa9450 |
| Query file | 25c.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(mi.info) AS movie_budget,
       MIN(mi_idx.info) AS movie_votes,
       MIN(n.name) AS male_writer,
       MIN(t.title) AS violent_movie_title
FROM cast_info AS ci,
     info_type AS it1,
     info_type AS it2,
     keyword AS k,
     movie_info AS mi,
     movie_info_idx AS mi_idx,
     movie_keyword AS mk,
     name AS n,
     title AS t
WHERE ci.note IN ('(writer)',
                  '(head writer)',
                  '(written by)',
                  '(story)',
                  '(story editor)')
  AND it1.info = 'genres'
  AND it2.info = 'votes'
  AND k.keyword IN ('murder',
                    'violence',
                    'blood',
                    'gore',
                    'death',
                    'female-nudity',
                    'hospital')
  AND mi.info IN ('Horror',
                  'Action',
                  'Sci-Fi',
                  'Thriller',
                  'Crime',
                  'War')
  AND n.gender = 'm'
  AND t.id = mi.movie_id
  AND t.id = mi_idx.movie_id
  AND t.id = ci.movie_id
  AND t.id = mk.movie_id
  AND ci.movie_id = mi.movie_id
  AND ci.movie_id = mi_idx.movie_id
  AND ci.movie_id = mk.movie_id
  AND mi.movie_id = mi_idx.movie_id
  AND mi.movie_id = mk.movie_id
  AND mi_idx.movie_id = mk.movie_id
  AND n.id = ci.person_id
  AND it1.id = mi.info_type_id
  AND it2.id = mi_idx.info_type_id
  AND k.id = mk.keyword_id;

``

Promoted SQL:

``sql
SELECT MIN(mi.info) AS movie_budget,
       MIN(mi_idx.info) AS movie_votes,
       MIN(n.name) AS male_writer,
       MIN(t.title) AS violent_movie_title
FROM title AS t
JOIN movie_info AS mi ON t.id = mi.movie_id
JOIN movie_info_idx AS mi_idx ON mi.movie_id = mi_idx.movie_id
JOIN movie_keyword AS mk ON mi_idx.movie_id = mk.movie_id
JOIN cast_info AS ci ON mk.movie_id = ci.movie_id
JOIN name AS n ON ci.person_id = n.id
JOIN info_type AS it1 ON mi.info_type_id = it1.id
JOIN info_type AS it2 ON mi_idx.info_type_id = it2.id
JOIN keyword AS k ON mk.keyword_id = k.id
WHERE ci.note IN ('(writer)', '(head writer)', '(written by)', '(story)', '(story editor)')
  AND it1.info = 'genres'
  AND it2.info = 'votes'
  AND k.keyword IN ('murder', 'violence', 'blood', 'gore', 'death', 'female-nudity', 'hospital')
  AND mi.info IN ('Horror', 'Action', 'Sci-Fi', 'Thriller', 'Crime', 'War')
  AND n.gender = 'm';
``

### job_imdb_27b_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | ff129dc7-bec9-4606-a38a-7108549e3bd1 |
| Template fingerprint | 00b2f4097f2d8f87887902f4a8c3d13e7755c1b728856a74db89ea83fc73ee17 |
| Query file | 27b.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn.name) AS producing_company,
       MIN(lt.link) AS link_type,
       MIN(t.title) AS complete_western_sequel
FROM complete_cast AS cc,
     comp_cast_type AS cct1,
     comp_cast_type AS cct2,
     company_name AS cn,
     company_type AS ct,
     keyword AS k,
     link_type AS lt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     movie_link AS ml,
     title AS t
WHERE cct1.kind IN ('cast',
                    'crew')
  AND cct2.kind = 'complete'
  AND cn.country_code !='[pl]'
  AND (cn.name LIKE '%Film%'
       OR cn.name LIKE '%Warner%')
  AND ct.kind ='production companies'
  AND k.keyword ='sequel'
  AND lt.link LIKE '%follow%'
  AND mc.note IS NULL
  AND mi.info IN ('Sweden',
                  'Germany',
                  'Swedish',
                  'German')
  AND t.production_year = 1998
  AND lt.id = ml.link_type_id
  AND ml.movie_id = t.id
  AND t.id = mk.movie_id
  AND mk.keyword_id = k.id
  AND t.id = mc.movie_id
  AND mc.company_type_id = ct.id
  AND mc.company_id = cn.id
  AND mi.movie_id = t.id
  AND t.id = cc.movie_id
  AND cct1.id = cc.subject_id
  AND cct2.id = cc.status_id
  AND ml.movie_id = mk.movie_id
  AND ml.movie_id = mc.movie_id
  AND mk.movie_id = mc.movie_id
  AND ml.movie_id = mi.movie_id
  AND mk.movie_id = mi.movie_id
  AND mc.movie_id = mi.movie_id
  AND ml.movie_id = cc.movie_id
  AND mk.movie_id = cc.movie_id
  AND mc.movie_id = cc.movie_id
  AND mi.movie_id = cc.movie_id;

``

Promoted SQL:

``sql
SELECT MIN(sub.producing_company) AS producing_company,
       MIN(sub.link_type) AS link_type,
       MIN(sub.complete_western_sequel) AS complete_western_sequel
FROM (
    SELECT cn.name AS producing_company,
           lt.link AS link_type,
           t.title AS complete_western_sequel
    FROM complete_cast cc
    JOIN comp_cast_type cct1 ON cct1.id = cc.subject_id
    JOIN comp_cast_type cct2 ON cct2.id = cc.status_id
    JOIN title t ON t.id = cc.movie_id
    JOIN movie_link ml ON ml.movie_id = t.id
    JOIN link_type lt ON lt.id = ml.link_type_id
    JOIN movie_keyword mk ON mk.movie_id = t.id
    JOIN keyword k ON k.id = mk.keyword_id
    JOIN movie_companies mc ON mc.movie_id = t.id
    JOIN company_type ct ON ct.id = mc.company_type_id
    JOIN company_name cn ON cn.id = mc.company_id
    JOIN movie_info mi ON mi.movie_id = t.id
    WHERE cct1.kind IN ('cast', 'crew')
      AND cct2.kind = 'complete'
      AND cn.country_code !='[pl]'
      AND cn.name LIKE '%Film%'
      AND ct.kind ='production companies'
      AND k.keyword ='sequel'
      AND lt.link LIKE '%follow%'
      AND mc.note IS NULL
      AND mi.info IN ('Sweden', 'Germany', 'Swedish', 'German')
      AND t.production_year = 1998
    UNION
    SELECT cn.name AS producing_company,
           lt.link AS link_type,
           t.title AS complete_western_sequel
    FROM complete_cast cc
    JOIN comp_cast_type cct1 ON cct1.id = cc.subject_id
    JOIN comp_cast_type cct2 ON cct2.id = cc.status_id
    JOIN title t ON t.id = cc.movie_id
    JOIN movie_link ml ON ml.movie_id = t.id
    JOIN link_type lt ON lt.id = ml.link_type_id
    JOIN movie_keyword mk ON mk.movie_id = t.id
    JOIN keyword k ON k.id = mk.keyword_id
    JOIN movie_companies mc ON mc.movie_id = t.id
    JOIN company_type ct ON ct.id = mc.company_type_id
    JOIN company_name cn ON cn.id = mc.company_id
    JOIN movie_info mi ON mi.movie_id = t.id
    WHERE cct1.kind IN ('cast', 'crew')
      AND cct2.kind = 'complete'
      AND cn.country_code !='[pl]'
      AND cn.name LIKE '%Warner%'
      AND ct.kind ='production companies'
      AND k.keyword ='sequel'
      AND lt.link LIKE '%follow%'
      AND mc.note IS NULL
      AND mi.info IN ('Sweden', 'Germany', 'Swedish', 'German')
      AND t.production_year = 1998
) sub;
``

### job_imdb_27c_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 1cd67462-1ce2-437c-af13-eefb51aac83d |
| Template fingerprint | 205e9f69c12363d7391d59e1bda2c6fe3462d5707669064873d09182e19723de |
| Query file | 27c.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn.name) AS producing_company,
       MIN(lt.link) AS link_type,
       MIN(t.title) AS complete_western_sequel
FROM complete_cast AS cc,
     comp_cast_type AS cct1,
     comp_cast_type AS cct2,
     company_name AS cn,
     company_type AS ct,
     keyword AS k,
     link_type AS lt,
     movie_companies AS mc,
     movie_info AS mi,
     movie_keyword AS mk,
     movie_link AS ml,
     title AS t
WHERE cct1.kind = 'cast'
  AND cct2.kind LIKE 'complete%'
  AND cn.country_code !='[pl]'
  AND (cn.name LIKE '%Film%'
       OR cn.name LIKE '%Warner%')
  AND ct.kind ='production companies'
  AND k.keyword ='sequel'
  AND lt.link LIKE '%follow%'
  AND mc.note IS NULL
  AND mi.info IN ('Sweden',
                  'Norway',
                  'Germany',
                  'Denmark',
                  'Swedish',
                  'Denish',
                  'Norwegian',
                  'German',
                  'English')
  AND t.production_year BETWEEN 1950 AND 2010
  AND lt.id = ml.link_type_id
  AND ml.movie_id = t.id
  AND t.id = mk.movie_id
  AND mk.keyword_id = k.id
  AND t.id = mc.movie_id
  AND mc.company_type_id = ct.id
  AND mc.company_id = cn.id
  AND mi.movie_id = t.id
  AND t.id = cc.movie_id
  AND cct1.id = cc.subject_id
  AND cct2.id = cc.status_id
  AND ml.movie_id = mk.movie_id
  AND ml.movie_id = mc.movie_id
  AND mk.movie_id = mc.movie_id
  AND ml.movie_id = mi.movie_id
  AND mk.movie_id = mi.movie_id
  AND mc.movie_id = mi.movie_id
  AND ml.movie_id = cc.movie_id
  AND mk.movie_id = cc.movie_id
  AND mc.movie_id = cc.movie_id
  AND mi.movie_id = cc.movie_id;

``

Promoted SQL:

``sql
SELECT MIN(producing_company) AS producing_company,
       MIN(link_type) AS link_type,
       MIN(complete_western_sequel) AS complete_western_sequel
FROM (
    SELECT cn.name AS producing_company,
           lt.link AS link_type,
           t.title AS complete_western_sequel
    FROM complete_cast AS cc
    JOIN comp_cast_type AS cct1 ON cct1.id = cc.subject_id
    JOIN comp_cast_type AS cct2 ON cct2.id = cc.status_id
    JOIN title AS t ON t.id = cc.movie_id
    JOIN movie_link AS ml ON ml.movie_id = t.id
    JOIN link_type AS lt ON lt.id = ml.link_type_id
    JOIN movie_keyword AS mk ON mk.movie_id = t.id
    JOIN keyword AS k ON k.id = mk.keyword_id
    JOIN movie_companies AS mc ON mc.movie_id = t.id
    JOIN company_type AS ct ON ct.id = mc.company_type_id
    JOIN company_name AS cn ON cn.id = mc.company_id
    JOIN movie_info AS mi ON mi.movie_id = t.id
    WHERE cct1.kind = 'cast'
      AND cct2.kind LIKE 'complete%'
      AND cn.country_code !='[pl]'
      AND cn.name LIKE '%Film%'
      AND ct.kind ='production companies'
      AND k.keyword ='sequel'
      AND lt.link LIKE '%follow%'
      AND mc.note IS NULL
      AND mi.info IN ('Sweden',
                      'Norway',
                      'Germany',
                      'Denmark',
                      'Swedish',
                      'Denish',
                      'Norwegian',
                      'German',
                      'English')
      AND t.production_year BETWEEN 1950 AND 2010
    UNION
    SELECT cn.name AS producing_company,
           lt.link AS link_type,
           t.title AS complete_western_sequel
    FROM complete_cast AS cc
    JOIN comp_cast_type AS cct1 ON cct1.id = cc.subject_id
    JOIN comp_cast_type AS cct2 ON cct2.id = cc.status_id
    JOIN title AS t ON t.id = cc.movie_id
    JOIN movie_link AS ml ON ml.movie_id = t.id
    JOIN link_type AS lt ON lt.id = ml.link_type_id
    JOIN movie_keyword AS mk ON mk.movie_id = t.id
    JOIN keyword AS k ON k.id = mk.keyword_id
    JOIN movie_companies AS mc ON mc.movie_id = t.id
    JOIN company_type AS ct ON ct.id = mc.company_type_id
    JOIN company_name AS cn ON cn.id = mc.company_id
    JOIN movie_info AS mi ON mi.movie_id = t.id
    WHERE cct1.kind = 'cast'
      AND cct2.kind LIKE 'complete%'
      AND cn.country_code !='[pl]'
      AND cn.name LIKE '%Warner%'
      AND ct.kind ='production companies'
      AND k.keyword ='sequel'
      AND lt.link LIKE '%follow%'
      AND mc.note IS NULL
      AND mi.info IN ('Sweden',
                      'Norway',
                      'Germany',
                      'Denmark',
                      'Swedish',
                      'Denish',
                      'Norwegian',
                      'German',
                      'English')
      AND t.production_year BETWEEN 1950 AND 2010
) AS combined;
``

### job_imdb_30a_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 90d5b427-221d-47da-9a22-d3b3c133b5d4 |
| Template fingerprint | 39ed27ec9f2550f96af0bce1df8c9ae126debd7071d893481ebdcc407dc0c032 |
| Query file | 30a.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(mi.info) AS movie_budget,
       MIN(mi_idx.info) AS movie_votes,
       MIN(n.name) AS writer,
       MIN(t.title) AS complete_violent_movie
FROM complete_cast AS cc,
     comp_cast_type AS cct1,
     comp_cast_type AS cct2,
     cast_info AS ci,
     info_type AS it1,
     info_type AS it2,
     keyword AS k,
     movie_info AS mi,
     movie_info_idx AS mi_idx,
     movie_keyword AS mk,
     name AS n,
     title AS t
WHERE cct1.kind IN ('cast',
                    'crew')
  AND cct2.kind ='complete+verified'
  AND ci.note IN ('(writer)',
                  '(head writer)',
                  '(written by)',
                  '(story)',
                  '(story editor)')
  AND it1.info = 'genres'
  AND it2.info = 'votes'
  AND k.keyword IN ('murder',
                    'violence',
                    'blood',
                    'gore',
                    'death',
                    'female-nudity',
                    'hospital')
  AND mi.info IN ('Horror',
                  'Thriller')
  AND n.gender = 'm'
  AND t.production_year > 2000
  AND t.id = mi.movie_id
  AND t.id = mi_idx.movie_id
  AND t.id = ci.movie_id
  AND t.id = mk.movie_id
  AND t.id = cc.movie_id
  AND ci.movie_id = mi.movie_id
  AND ci.movie_id = mi_idx.movie_id
  AND ci.movie_id = mk.movie_id
  AND ci.movie_id = cc.movie_id
  AND mi.movie_id = mi_idx.movie_id
  AND mi.movie_id = mk.movie_id
  AND mi.movie_id = cc.movie_id
  AND mi_idx.movie_id = mk.movie_id
  AND mi_idx.movie_id = cc.movie_id
  AND mk.movie_id = cc.movie_id
  AND n.id = ci.person_id
  AND it1.id = mi.info_type_id
  AND it2.id = mi_idx.info_type_id
  AND k.id = mk.keyword_id
  AND cct1.id = cc.subject_id
  AND cct2.id = cc.status_id;

``

Promoted SQL:

``sql
SELECT MIN(mi.info) AS movie_budget,
       MIN(mi_idx.info) AS movie_votes,
       MIN(n.name) AS writer,
       MIN(t.title) AS complete_violent_movie
FROM title AS t
JOIN movie_info AS mi ON t.id = mi.movie_id
JOIN movie_info_idx AS mi_idx ON t.id = mi_idx.movie_id
JOIN cast_info AS ci ON t.id = ci.movie_id
JOIN movie_keyword AS mk ON t.id = mk.movie_id
JOIN complete_cast AS cc ON t.id = cc.movie_id
JOIN comp_cast_type AS cct1 ON cc.subject_id = cct1.id
JOIN comp_cast_type AS cct2 ON cc.status_id = cct2.id
JOIN name AS n ON ci.person_id = n.id
JOIN info_type AS it1 ON mi.info_type_id = it1.id
JOIN info_type AS it2 ON mi_idx.info_type_id = it2.id
JOIN keyword AS k ON mk.keyword_id = k.id
WHERE cct1.kind IN ('cast', 'crew')
  AND cct2.kind = 'complete+verified'
  AND ci.note IN ('(writer)', '(head writer)', '(written by)', '(story)', '(story editor)')
  AND it1.info = 'genres'
  AND it2.info = 'votes'
  AND k.keyword IN ('murder', 'violence', 'blood', 'gore', 'death', 'female-nudity', 'hospital')
  AND mi.info IN ('Horror', 'Thriller')
  AND n.gender = 'm'
  AND t.production_year > 2000;
``

### job_imdb_33a_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 5ac42973-ba92-4790-a7b4-4bbb2a993c94 |
| Template fingerprint | 36fd085b56bb420acb49b583edd4c610289dd2aa2e2739afc553d2b6b44492b2 |
| Query file | 33a.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn1.name) AS first_company,
       MIN(cn2.name) AS second_company,
       MIN(mi_idx1.info) AS first_rating,
       MIN(mi_idx2.info) AS second_rating,
       MIN(t1.title) AS first_movie,
       MIN(t2.title) AS second_movie
FROM company_name AS cn1,
     company_name AS cn2,
     info_type AS it1,
     info_type AS it2,
     kind_type AS kt1,
     kind_type AS kt2,
     link_type AS lt,
     movie_companies AS mc1,
     movie_companies AS mc2,
     movie_info_idx AS mi_idx1,
     movie_info_idx AS mi_idx2,
     movie_link AS ml,
     title AS t1,
     title AS t2
WHERE cn1.country_code = '[us]'
  AND it1.info = 'rating'
  AND it2.info = 'rating'
  AND kt1.kind IN ('tv series')
  AND kt2.kind IN ('tv series')
  AND lt.link IN ('sequel',
                  'follows',
                  'followed by')
  AND mi_idx2.info < '3.0'
  AND t2.production_year BETWEEN 2005 AND 2008
  AND lt.id = ml.link_type_id
  AND t1.id = ml.movie_id
  AND t2.id = ml.linked_movie_id
  AND it1.id = mi_idx1.info_type_id
  AND t1.id = mi_idx1.movie_id
  AND kt1.id = t1.kind_id
  AND cn1.id = mc1.company_id
  AND t1.id = mc1.movie_id
  AND ml.movie_id = mi_idx1.movie_id
  AND ml.movie_id = mc1.movie_id
  AND mi_idx1.movie_id = mc1.movie_id
  AND it2.id = mi_idx2.info_type_id
  AND t2.id = mi_idx2.movie_id
  AND kt2.id = t2.kind_id
  AND cn2.id = mc2.company_id
  AND t2.id = mc2.movie_id
  AND ml.linked_movie_id = mi_idx2.movie_id
  AND ml.linked_movie_id = mc2.movie_id
  AND mi_idx2.movie_id = mc2.movie_id;

``

Promoted SQL:

``sql
SELECT MIN(cn1.name) AS first_company,
       MIN(cn2.name) AS second_company,
       MIN(mi_idx1.info) AS first_rating,
       MIN(mi_idx2.info) AS second_rating,
       MIN(t1.title) AS first_movie,
       MIN(t2.title) AS second_movie
FROM company_name cn1
JOIN movie_companies mc1 ON cn1.id = mc1.company_id
JOIN title t1 ON mc1.movie_id = t1.id
JOIN kind_type kt1 ON t1.kind_id = kt1.id
JOIN movie_info_idx mi_idx1 ON t1.id = mi_idx1.movie_id
JOIN info_type it1 ON mi_idx1.info_type_id = it1.id
JOIN movie_link ml ON t1.id = ml.movie_id
JOIN link_type lt ON ml.link_type_id = lt.id
JOIN movie_info_idx mi_idx2 ON ml.linked_movie_id = mi_idx2.movie_id
JOIN info_type it2 ON mi_idx2.info_type_id = it2.id
JOIN movie_companies mc2 ON ml.linked_movie_id = mc2.movie_id
JOIN title t2 ON mc2.movie_id = t2.id
JOIN kind_type kt2 ON t2.kind_id = kt2.id
JOIN company_name cn2 ON mc2.company_id = cn2.id
WHERE cn1.country_code = '[us]'
  AND it1.info = 'rating'
  AND it2.info = 'rating'
  AND kt1.kind IN ('tv series')
  AND kt2.kind IN ('tv series')
  AND lt.link IN ('sequel', 'follows', 'followed by')
  AND mi_idx2.info < '3.0'
  AND t2.production_year BETWEEN 2005 AND 2008;
``

### job_imdb_33b_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | 6c46eb02-9db0-473e-8191-67ef4ccc3457 |
| Template fingerprint | fde55c4bb32a4e64c2fde9058f7d6f412b26824179401393be0770bf46bdd813 |
| Query file | 33b.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn1.name) AS first_company,
       MIN(cn2.name) AS second_company,
       MIN(mi_idx1.info) AS first_rating,
       MIN(mi_idx2.info) AS second_rating,
       MIN(t1.title) AS first_movie,
       MIN(t2.title) AS second_movie
FROM company_name AS cn1,
     company_name AS cn2,
     info_type AS it1,
     info_type AS it2,
     kind_type AS kt1,
     kind_type AS kt2,
     link_type AS lt,
     movie_companies AS mc1,
     movie_companies AS mc2,
     movie_info_idx AS mi_idx1,
     movie_info_idx AS mi_idx2,
     movie_link AS ml,
     title AS t1,
     title AS t2
WHERE cn1.country_code = '[nl]'
  AND it1.info = 'rating'
  AND it2.info = 'rating'
  AND kt1.kind IN ('tv series')
  AND kt2.kind IN ('tv series')
  AND lt.link LIKE '%follow%'
  AND mi_idx2.info < '3.0'
  AND t2.production_year = 2007
  AND lt.id = ml.link_type_id
  AND t1.id = ml.movie_id
  AND t2.id = ml.linked_movie_id
  AND it1.id = mi_idx1.info_type_id
  AND t1.id = mi_idx1.movie_id
  AND kt1.id = t1.kind_id
  AND cn1.id = mc1.company_id
  AND t1.id = mc1.movie_id
  AND ml.movie_id = mi_idx1.movie_id
  AND ml.movie_id = mc1.movie_id
  AND mi_idx1.movie_id = mc1.movie_id
  AND it2.id = mi_idx2.info_type_id
  AND t2.id = mi_idx2.movie_id
  AND kt2.id = t2.kind_id
  AND cn2.id = mc2.company_id
  AND t2.id = mc2.movie_id
  AND ml.linked_movie_id = mi_idx2.movie_id
  AND ml.linked_movie_id = mc2.movie_id
  AND mi_idx2.movie_id = mc2.movie_id;

``

Promoted SQL:

``sql
SELECT MIN(cn1.name) AS first_company,
       MIN(cn2.name) AS second_company,
       MIN(mi_idx1.info) AS first_rating,
       MIN(mi_idx2.info) AS second_rating,
       MIN(t1.title) AS first_movie,
       MIN(t2.title) AS second_movie
FROM company_name cn1
JOIN movie_companies mc1 ON cn1.id = mc1.company_id
JOIN title t1 ON mc1.movie_id = t1.id
JOIN kind_type kt1 ON t1.kind_id = kt1.id
JOIN movie_info_idx mi_idx1 ON t1.id = mi_idx1.movie_id
JOIN info_type it1 ON mi_idx1.info_type_id = it1.id
JOIN movie_link ml ON t1.id = ml.movie_id
JOIN link_type lt ON ml.link_type_id = lt.id
JOIN title t2 ON ml.linked_movie_id = t2.id
JOIN kind_type kt2 ON t2.kind_id = kt2.id
JOIN movie_info_idx mi_idx2 ON t2.id = mi_idx2.movie_id
JOIN info_type it2 ON mi_idx2.info_type_id = it2.id
JOIN movie_companies mc2 ON t2.id = mc2.movie_id
JOIN company_name cn2 ON mc2.company_id = cn2.id
WHERE cn1.country_code = '[nl]'
  AND it1.info = 'rating'
  AND it2.info = 'rating'
  AND kt1.kind IN ('tv series')
  AND kt2.kind IN ('tv series')
  AND lt.link LIKE '%follow%'
  AND mi_idx2.info < '3.0'
  AND t2.production_year = 2007;
``

### job_imdb_33c_fixed_literal

| Field | Value |
|-------|-------|
| Candidate ID | d7d50238-5925-412f-bd0c-21b3f022ee62 |
| Template fingerprint | 8c726e292c71d2b9e90c64cbbff7bcdb5b08685c88c80c2590e005a083b68302 |
| Query file | 33c.sql |
| Source | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 |
| Decision reason | paired_statistical_evidence |

Original SQL:

``sql
SELECT MIN(cn1.name) AS first_company,
       MIN(cn2.name) AS second_company,
       MIN(mi_idx1.info) AS first_rating,
       MIN(mi_idx2.info) AS second_rating,
       MIN(t1.title) AS first_movie,
       MIN(t2.title) AS second_movie
FROM company_name AS cn1,
     company_name AS cn2,
     info_type AS it1,
     info_type AS it2,
     kind_type AS kt1,
     kind_type AS kt2,
     link_type AS lt,
     movie_companies AS mc1,
     movie_companies AS mc2,
     movie_info_idx AS mi_idx1,
     movie_info_idx AS mi_idx2,
     movie_link AS ml,
     title AS t1,
     title AS t2
WHERE cn1.country_code != '[us]'
  AND it1.info = 'rating'
  AND it2.info = 'rating'
  AND kt1.kind IN ('tv series',
                   'episode')
  AND kt2.kind IN ('tv series',
                   'episode')
  AND lt.link IN ('sequel',
                  'follows',
                  'followed by')
  AND mi_idx2.info < '3.5'
  AND t2.production_year BETWEEN 2000 AND 2010
  AND lt.id = ml.link_type_id
  AND t1.id = ml.movie_id
  AND t2.id = ml.linked_movie_id
  AND it1.id = mi_idx1.info_type_id
  AND t1.id = mi_idx1.movie_id
  AND kt1.id = t1.kind_id
  AND cn1.id = mc1.company_id
  AND t1.id = mc1.movie_id
  AND ml.movie_id = mi_idx1.movie_id
  AND ml.movie_id = mc1.movie_id
  AND mi_idx1.movie_id = mc1.movie_id
  AND it2.id = mi_idx2.info_type_id
  AND t2.id = mi_idx2.movie_id
  AND kt2.id = t2.kind_id
  AND cn2.id = mc2.company_id
  AND t2.id = mc2.movie_id
  AND ml.linked_movie_id = mi_idx2.movie_id
  AND ml.linked_movie_id = mc2.movie_id
  AND mi_idx2.movie_id = mc2.movie_id;

``

Promoted SQL:

``sql
SELECT MIN(cn1.name) AS first_company,
       MIN(cn2.name) AS second_company,
       MIN(mi_idx1.info) AS first_rating,
       MIN(mi_idx2.info) AS second_rating,
       MIN(t1.title) AS first_movie,
       MIN(t2.title) AS second_movie
FROM title t1
JOIN movie_link ml ON t1.id = ml.movie_id
JOIN link_type lt ON ml.link_type_id = lt.id AND lt.link IN ('sequel', 'follows', 'followed by')
JOIN title t2 ON ml.linked_movie_id = t2.id AND t2.production_year BETWEEN 2000 AND 2010
JOIN movie_info_idx mi_idx1 ON t1.id = mi_idx1.movie_id
JOIN movie_companies mc1 ON t1.id = mc1.movie_id
JOIN company_name cn1 ON mc1.company_id = cn1.id AND cn1.country_code != '[us]'
JOIN info_type it1 ON mi_idx1.info_type_id = it1.id AND it1.info = 'rating'
JOIN kind_type kt1 ON t1.kind_id = kt1.id AND kt1.kind IN ('tv series', 'episode')
JOIN movie_info_idx mi_idx2 ON t2.id = mi_idx2.movie_id AND mi_idx2.info < '3.5'
JOIN movie_companies mc2 ON t2.id = mc2.movie_id
JOIN company_name cn2 ON mc2.company_id = cn2.id
JOIN info_type it2 ON mi_idx2.info_type_id = it2.id AND it2.info = 'rating'
JOIN kind_type kt2 ON t2.kind_id = kt2.id AND kt2.kind IN ('tv series', 'episode');
``

## H1 Improvement

Attempted templates used for hit-rate denominator: 113

| Workload | Pairs | Held-out improvement % | p-value | 95% bootstrap CI % | Result |
|----------|-------|------------------------|---------|--------------------|--------|
| job_imdb_13a_fixed_literal | 30 | 26.04 | 0.000000 | 25.58 to 26.22 | positive pilot evidence |
| job_imdb_15b_fixed_literal | 30 | 21.52 | 0.000000 | 17.16 to 23.00 | positive pilot evidence |
| job_imdb_15c_fixed_literal | 30 | 9.98 | 0.000000 | 9.62 to 10.78 | positive pilot evidence |
| job_imdb_19a_fixed_literal | 30 | 9.26 | 0.000000 | 8.31 to 9.64 | positive pilot evidence |
| job_imdb_19b_fixed_literal | 30 | 16.77 | 0.000000 | 15.88 to 17.81 | positive pilot evidence |
| job_imdb_21a_fixed_literal | 30 | 18.61 | 0.000000 | 16.23 to 19.47 | positive pilot evidence |
| job_imdb_21b_fixed_literal | 30 | 17.08 | 0.000000 | 14.55 to 18.37 | positive pilot evidence |
| job_imdb_21c_fixed_literal | 30 | 16.51 | 0.000000 | 14.09 to 17.61 | positive pilot evidence |
| job_imdb_22a_fixed_literal | 30 | 7.32 | 0.000000 | 7.15 to 7.49 | positive pilot evidence |
| job_imdb_22c_fixed_literal | 30 | 50.75 | 0.000000 | 50.62 to 50.88 | positive pilot evidence |
| job_imdb_23b_fixed_literal | 30 | 51.18 | 0.000000 | 49.59 to 51.57 | positive pilot evidence |
| job_imdb_23c_fixed_literal | 30 | 8.25 | 0.000000 | 7.80 to 8.59 | positive pilot evidence |
| job_imdb_24b_fixed_literal | 30 | 63.37 | 0.000000 | 59.62 to 65.47 | positive pilot evidence |
| job_imdb_25a_fixed_literal | 30 | 30.30 | 0.000000 | 29.93 to 30.56 | positive pilot evidence |
| job_imdb_25c_fixed_literal | 30 | 5.31 | 0.000000 | 4.96 to 5.67 | positive pilot evidence |
| job_imdb_27b_fixed_literal | 30 | 37.18 | 0.000000 | 36.80 to 37.88 | positive pilot evidence |
| job_imdb_27c_fixed_literal | 30 | 44.53 | 0.000000 | 44.02 to 45.25 | positive pilot evidence |
| job_imdb_30a_fixed_literal | 30 | 92.73 | 0.000000 | 92.69 to 92.75 | positive pilot evidence |
| job_imdb_33a_fixed_literal | 30 | 66.59 | 0.000000 | 66.39 to 66.69 | positive pilot evidence |
| job_imdb_33b_fixed_literal | 30 | 66.97 | 0.000000 | 66.73 to 67.30 | positive pilot evidence |
| job_imdb_33c_fixed_literal | 30 | 69.15 | 0.000000 | 68.93 to 69.33 | positive pilot evidence |

## Equivalence Evidence

| Metric | Value |
|--------|-------|
| Equivalence checks | 238 |
| Passed checks | 226 |
| Failed checks | 12 |

| Method | Passed | Checks | Rows compared total | Rows compared median | Median execution ms |
|--------|--------|--------|---------------------|----------------------|---------------------|
| full_comparison | True | 226 | 678 | 3 | 2591.34 |
| full_comparison | False | 12 | 14 | 1 | 529.64 |

Failed equivalence checks:

| Candidate | Method | Check type | Original rows | Candidate rows | Rows compared | Mismatch detail |
|-----------|--------|------------|---------------|----------------|---------------|-----------------|
| 89b559e8-5b22-4b49-869b-1cd55df41c24 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "missing FROM-clause entry for table \"mc\"\nLINE 5:     JOIN company_type AS ct ON ct.id = mc.company_type_id\n                                               ^", "error_type": "UndefinedTable"} |
| 92f06943-0746-491a-b400-d572844c6902 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "missing FROM-clause entry for table \"mc\"\nLINE 9:     JOIN company_type AS ct ON ct.id = mc.company_type_id\n                                               ^", "error_type": "UndefinedTable"} |
| 204dd5a2-d9c4-418e-b975-b8df5cc882b1 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "missing FROM-clause entry for table \"cn\"\nLINE 1: SELECT MIN(cn.name) AS producing_company,\n                   ^", "error_type": "UndefinedTable"} |
| ed6001a1-c933-49c6-a9af-b49b27ab1bec | full_comparison | initial | 3 | 3 | 3 | {"reason": "row_multiset_mismatch", "only_in_original": [["str:01 Entertainment", "str:1.0", "str:****"]], "only_in_candidate": [["<NULL>", "<NULL>", "<NULL>"]]} |
| 30f5964e-8e5f-424c-bcef-e5e5f3f72bce | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "missing FROM-clause entry for table \"n\"\nLINE 1: SELECT MIN(n.name) AS voicing_actress, MIN(t.title) AS kung_...\n                   ^", "error_type": "UndefinedTable"} |
| 354b0427-136a-4485-bbb8-cbe765454f96 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "missing FROM-clause entry for table \"n\"\nLINE 1: SELECT MIN(n.name) AS voicing_actress,\n                   ^", "error_type": "UndefinedTable"} |
| a4730016-fae0-4e4b-9828-7c3d8a6dd5ed | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "missing FROM-clause entry for table \"mk\"\nLINE 9:   JOIN keyword AS k ON k.id = mk.keyword_id\n                                      ^", "error_type": "UndefinedTable"} |
| 3a407f20-11a6-4de6-948d-01b7ae6843e4 | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "missing FROM-clause entry for table \"mc\"\nLINE 8:     JOIN company_name cn ON cn.id = mc.company_id\n                                            ^", "error_type": "UndefinedTable"} |
| a660e609-1997-4636-848a-393bf2df4c7f | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "missing FROM-clause entry for table \"kt\"\nLINE 1: SELECT MIN(kt.kind) AS movie_kind, MIN(t.title) AS complete_...\n                   ^", "error_type": "UndefinedTable"} |
| 8c715f47-51a8-4059-b165-a92b87f1214d | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "missing FROM-clause entry for table \"chn\"\nLINE 1: SELECT MIN(chn.name) AS character_name,\n                   ^", "error_type": "UndefinedTable"} |
| 35b42583-98ea-405e-be8d-3ed90972563f | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "column mk.keyword does not exist\nLINE 21:   AND mk.keyword IN ('murder', 'murder-in-title', 'blood', '...\n               ^\nHINT:  Perhaps you meant to reference the column \"k.keyword\".", "error_type": "UndefinedColumn"} |
| 5cc8ba04-2ec4-456b-a22e-fdc54bc6181a | full_comparison | initial | 1 | 0 | 1 | {"side": "candidate", "reason": "query_execution_error", "message": "canceling statement due to statement timeout", "error_type": "QueryCanceled"} |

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
| job_imdb_9a_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_9b_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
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
| job_imdb_12b_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_12c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_13a_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_13b_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_13c_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_13d_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_14a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_14b_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_14c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_15a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_15b_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_15c_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_15d_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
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
| job_imdb_19a_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_19b_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_19c_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_19d_fixed_literal | failed / exception | search_benchmark | Exception while reading from stream | 3 | 3 | 3 | 0 |
| job_imdb_20a_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_20b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_20c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_21a_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_21b_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_21c_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_22a_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_22b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_22c_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_22d_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_23a_fixed_literal | completed / candidate_pool |  |  | 3 | 3 | 3 | 30 |
| job_imdb_23b_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_23c_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_24a_fixed_literal | completed / candidate_pool |  |  | 3 | 2 | 2 | 30 |
| job_imdb_24b_fixed_literal | completed / held_out_completed |  |  | 3 | 3 | 3 | 30 |
| job_imdb_25a_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_25b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_25c_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_26a_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_26b_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_26c_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_27a_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_27b_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_27c_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_28a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_28b_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_28c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_29a_fixed_literal | completed / no_candidate |  |  | 1 | 0 | 0 | 0 |
| job_imdb_29b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_29c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_30a_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_30b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_30c_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_31a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_31b_fixed_literal | completed / no_validated_candidate |  |  | 1 | 1 | 1 | 0 |
| job_imdb_31c_fixed_literal | failed / exception | search_benchmark | Exception while reading from stream | 1 | 1 | 1 | 0 |
| job_imdb_32a_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_32b_fixed_literal | completed / candidate_pool |  |  | 1 | 1 | 1 | 30 |
| job_imdb_33a_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_33b_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |
| job_imdb_33c_fixed_literal | completed / held_out_completed |  |  | 1 | 1 | 1 | 30 |

Rejected, failed, demoted, or evicted candidates:

| Candidate | Template | Source | Semantic status | Promotion status | Rejection reason |
|-----------|----------|--------|-----------------|------------------|------------------|
| 89b559e8-5b22-4b49-869b-1cd55df41c24 | 70fa9f0edcb4d61bb053b99f909d0af92b87ae9d7c9757db8338e86b84ff5cde | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 92f06943-0746-491a-b400-d572844c6902 | 137343b59b89deb1231e8104d55f89c39d3e6df568b264f56f2b6fd816b0ab65 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 204dd5a2-d9c4-418e-b975-b8df5cc882b1 | cfeb48148be776b228836098f73a96cffd790401e28ed57d76a6a9fca64908a0 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| ed6001a1-c933-49c6-a9af-b49b27ab1bec | f59b81505760177123b7e7e102003646807e9d1d250e62db6ac602c6361b7c25 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 30f5964e-8e5f-424c-bcef-e5e5f3f72bce | 8d24166918763e4cc83ee1706567c3b0b1d5747612ab2e2d219c95f6a3e60405 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 354b0427-136a-4485-bbb8-cbe765454f96 | c384f595b3737901d5c6c1275eecab552d2f0af78d357df24bd379143abcc404 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| a4730016-fae0-4e4b-9828-7c3d8a6dd5ed | b6b8bcb5e6030aed164ac37b9b18f8c9cf3f2ac6962d177355a176e3d910a5f6 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 3a407f20-11a6-4de6-948d-01b7ae6843e4 | 5b7ac53f0c8f1ec7b919f15ccb26fad88538f9e00242060864e4bd87c0ded3c3 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| a660e609-1997-4636-848a-393bf2df4c7f | 641d3070316715f70424a099e55dfc74e6e7239bb0d897fefa6af0070b127305 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 8c715f47-51a8-4059-b165-a92b87f1214d | d15681d683878fd30508a1b5fbeabfa32bf6f525a42ec1465d712c66b082afb6 | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 35b42583-98ea-405e-be8d-3ed90972563f | d3c86f92a71cd45a0b0b6e4f6ded51e31681aadb20d1f9a75e94a951c7adf9fa | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |
| 5cc8ba04-2ec4-456b-a22e-fdc54bc6181a | 3d9c020cc1436bfc319d720a2b5377ce275909e6de3df3e685847274ba886d8e | llm:llm:ollama:qwen3.6:35b-a3b-q4_K_M:candidate-1 | failed | pool |  |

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
| H5 complementarity | plan_artifacts_available | Complementarity needs EXPLAIN/plan evidence and optional PostgreSQL planner-toggle probes. |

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
