# Second Target Engine (DuckDB): Cross-Engine Analytics (Split-Host Replication)

**Compiled:** 2026-07-02 · **Runs executed:** 2026-07-01 / 2026-07-02 · **Prototype:** feedback-driven SQL optimization

> This is the **split-host replication** of the cross-engine study. It re-runs the identical protocol
> with the databases, rewrite-service and workload-runner on a NAS and the LLM served from a separate
> GPU host. The original single-host study is in `second-engine-duckdb-results.md`. The headline
> generality result reproduces (PostgreSQL promotes broadly, DuckDB rarely, with the gate held
> identical); per-template specifics differ because the candidate set is regenerated each run, so
> *which* templates win varies while the engine-level conclusion is stable.

## Purpose

This document reports the analytics from porting the feedback-driven optimization lifecycle to a
**second, fundamentally different target engine (DuckDB)** and running the identical experiment
protocol against **PostgreSQL**. It addresses the **single-engine generality** question: *does the
method work only because it was tuned to one engine's cost model, or does it generalise to a
different one?*

The short answer: the lifecycle is **not** PostgreSQL-specific. Ported to DuckDB (a columnar,
vectorised, embedded engine) with **zero changes to the promotion gate**, it promotes a genuinely
large-and-stable rewrite, correctly withholds marginal ones, correctly withholds
significant-but-unstable ones, and correctly avoids rewrites that *regress* on DuckDB. The promotion
*count* differs by engine because the *value of a rewrite is engine-dependent*, which is the correct,
honest behaviour and is itself the evidence of generality.

---

## 1. Method

| Dimension | Value |
|---|---|
| Engines | PostgreSQL 18.3 (baseline) · DuckDB 1.5.2 (embedded, read-only file target) |
| Corpora | `tpch` (SF1) · `real-world` (SF1, TPC-H schema) · `job-imdb` (fixed real IMDB dataset) |
| Candidate source | `mixed` (rule engine + local LLM) on all runs |
| LLM | `qwen3.6:35b-a3b-q4_K_M` via Ollama |
| Promotion gate | improvement >= **2%** AND Wilcoxon one-sided **p < 0.05** AND paired-reward **CV <= 0.30**, min **30** pairs |
| Measurement | fixed-literal repeated measurement, 30 search parameter sets/template |
| Benchmark iterations | PostgreSQL 1 · DuckDB 5 (DuckDB repeats each parameter set more to stabilise its shorter runtimes) |
| Execution | split-host: databases, rewrite-service and workload-runner on the NAS; the LLM served candidates from a separate GPU host. Model serving does not affect benchmark timing. |

**Gates held constant.** The three promotion thresholds (improvement 2% · Wilcoxon p < 0.05 ·
CV <= 0.30) and the 30-pair minimum are byte-for-byte identical across every run and both engines.
No threshold was relaxed to produce a promotion.

### Runs analysed

| Engine | Corpus | Run ID |
|---|---|---|
| PostgreSQL | tpch | `tpch-sf1-mixed-unraid-20260701-090642` |
| PostgreSQL | real-world | `real-world-sf1-mixed-unraid-20260701-090642` |
| PostgreSQL | job-imdb | `job-imdb-mixed-unraid-20260701-102515` |
| DuckDB | tpch | `tpch-sf1-mixed-duckdb-unraid-20260701-090642` |
| DuckDB | real-world | `real-world-sf1-mixed-duckdb-unraid-20260701-090642` |
| DuckDB | job-imdb | `job-imdb-mixed-duckdb-unraid-20260702-125639` |

---

## 2. Headline result

| Corpus | PG benchmarked | **PG promoted** | DuckDB benchmarked | **DuckDB promoted** |
|---|---:|---:|---:|---:|
| tpch | 11 | **0** | 11 | **0** |
| real-world | 8 | **1** | 8 | **0** |
| job-imdb | 98 | **21** | 97 | **1** |
| **Total** | **117** | **22** | **116** | **1** |

*Benchmarked* counts templates that produced a full 30-pair candidate evaluation on that engine; the
corpora themselves are 22 (tpch), 10 (real-world) and 113 (job-imdb) templates, with the remainder
yielding no candidate or failing equivalence on that engine.

The single DuckDB promotion (`job_imdb_11b`) is the one rewrite that is *both* large *and* stable on
DuckDB. Every other DuckDB withhold is explained below, and each is the gate behaving correctly.

---

## 3. Per-corpus analysis

### 3.1 TPC-H (SF1): DuckDB has no headroom, and neither engine finds a promotable rewrite

| Engine | Best candidate | Improvement | CV | Outcome |
|---|---|---:|---:|---|
| PostgreSQL | `q21` | 0.34% | 1.18 | pool |
| DuckDB | `q20` | 2.07% | 0.53 | pool |

Neither engine promotes on TPC-H SF1 in this run. DuckDB executes the corpus in **39-162 ms** versus
PostgreSQL's **45-2864 ms**: its vectorised columnar engine already realises much of the plan-shape
gain the rewrites target, so there is little headroom to capture, and the best DuckDB candidate
(2.07%) is withheld for instability (CV 0.53). On PostgreSQL the candidates found this run were all
marginal (best 0.34%). Zero promotions is the correct verdict: there is nothing worth promoting.

### 3.2 real-world (SF1): the lifecycle avoids engine-harmful rewrites

| Template | PG improvement (CV) | DuckDB improvement (CV) | Note |
|---|---:|---:|---|
| `rw_01` (LLM) | **65.15% (0.24) -> promoted** | **-18.53% (unstable) -> pool** | helps PG, **regresses** on DuckDB |
| `rw_02` (LLM) | 20.28% (1.36) -> pool | -352.66% -> pool | severe DuckDB regression, withheld |
| `rw_10` (LLM) | -9.62% (1.27) -> pool | -50.90% -> pool | unhelpful on both, withheld |
| `rw_03` / `rw_05` / `rw_07` / `rw_08` | <= 1.1% (high CV) -> pool | <= 1.0% (high CV) -> pool | marginal on both |

This corpus is the clearest engine-appropriateness evidence. `rw_01` is a 65% win on PostgreSQL and
the lifecycle **promotes it there** (CV 0.24, p = 9.3e-10). The *same rewrite* **regresses to -18.5%
on DuckDB**, and the lifecycle correctly leaves it in the pool. Several other candidates regress
sharply on DuckDB (`rw_02` -353%, `rw_10` -51%) and are all correctly withheld. DuckDB promotes zero
here because no real-world rewrite is *both* positive and stable on that engine, which is the right
answer.

### 3.3 JOB / IMDB: significant wins withheld by the stability guard

PostgreSQL promotes **21** templates, with wins from **5.26%** (`25c`) to **92.70%** (`30a`, an
8.7 s -> 635 ms rewrite), split across rule candidates (implicit-to-explicit join, 10 templates) and
LLM candidates (11 templates), all with CV well under 0.30. DuckDB promotes **1** (`11b`), but the
other real wins are not lost to noise, they are withheld by the stability guard:

| Template | Source | Improvement | Wilcoxon p | **CV** | Outcome |
|---|---|---:|---:|---:|---|
| `11b` | rule (implicit->explicit join) | **10.77%** | 9.3e-10 | **0.231** | **promoted** |
| `33a` | LLM | 7.02% | 9.3e-10 | 0.588 | pool |
| `11a` | rule | 6.87% | 9.3e-10 | 0.415 | pool |
| `21b` | rule | 6.00% | 4.7e-9 | 0.551 | pool |
| `21a` | rule | 5.56% | 9.3e-10 | 0.390 | pool |
| `21c` | rule | 5.23% | 9.3e-10 | 0.408 | pool |
| `33b` | LLM | 4.72% | 9.3e-10 | 0.371 | pool |
| `23b` | rule | 3.40% | 1.4e-6 | 0.784 | pool |
| `33c` | LLM | 2.85% | 1.7e-4 | 0.963 | pool |

`11b` promotes because it is large enough (10.77%) *and* stable enough (CV 0.231, rank-biserial 1.0,
every one of 30 parameter sets faster). **Eight** further DuckDB candidates clear both the 2% effect
threshold *and* statistical significance, and **all eight are withheld by the CV <= 0.30 stability
guard, none by significance.** This is the gate being appropriately conservative, not the engine
failing.

---

## 4. The mechanism: on DuckDB the binding constraint is stability, not significance

On PostgreSQL the winning rewrites move queries by tens-to-thousands of milliseconds; those deltas
are large *and* consistent (low CV), so they clear all three gates. On DuckDB the same class of
rewrite acts on queries that already run several times faster, compressing the wins into roughly
3-11% deltas on short (tens-of-ms) runtimes. At that scale the per-parameter-set improvement, while
reliably positive (every pair faster, rank-biserial 1.0), varies enough across the 30 parameter sets
to push CV over 0.30. `11b` (CV 0.231) clears the bar; `11a` (CV 0.415) and the other seven do not.

The stability guard is **not** DuckDB-specific: it also withholds candidates on PostgreSQL
(6 JOB templates met the effect and significance thresholds this run but failed CV). On DuckDB it
simply becomes the *dominant* filter, because that is where the genuinely marginal-but-real wins
concentrate.

> This is precisely the regime a larger scale factor (e.g. TPC-H SF10) was hypothesised to shift:
> longer absolute runtimes shrink the noise-relative CV. That path was evaluated and **deliberately
> not taken**; the SF1 finding stands on its own and no gate threshold was altered to force promotions.

---

## 5. Notable engine-dialect finding: DuckDB reserves `AT`

Roughly a dozen equivalence checks in the DuckDB JOB run failed with a DuckDB **parser error**, from
a single root cause: the JOB queries alias `aka_title AS at`, and `AT` is a **reserved keyword in
DuckDB** (temporal `AT (TIMESTAMP => ...)` syntax) though not in PostgreSQL. The failures are the
alias itself (`FROM aka_title AS at`) and references to it (`SELECT MIN(at.title)`). The harness also
caught an LLM candidate that referenced a non-existent column (`Binder Error: ... does not have a
column named "keyword"`). Neither blocked the affected templates, other candidates parsed and
benchmarked normally, and both were rejected cleanly rather than silently mis-measured. It is a
portability data point worth one sentence in the write-up: identical SQL is not always
parse-compatible across engines, and the equivalence harness surfaces this rather than mis-measuring.

---

## 6. Generality conclusion

Ported to DuckDB with the promotion gate held byte-for-byte identical, the feedback-driven lifecycle:

1. **Promotes** a genuinely large + stable rewrite (`11b`, 10.77%, CV 0.231); the method fires on DuckDB.
2. **Withholds** marginal rewrites where the engine has little headroom (TPC-H, best 2.07%).
3. **Withholds** significant-but-unstable rewrites (JOB: 8 wins >= 2% at p << 0.05, all CV > 0.30).
4. **Avoids** rewrites that help PostgreSQL but regress on DuckDB (`rw_01`, +65% PG / -18.5% DuckDB).

The promotion count is engine-dependent because a rewrite's *value* is engine-dependent, which is the
correct behaviour and the direct answer to the single-engine-generality question: the method
transfers, and its decisions track each engine's actual cost model rather than an assumption baked in
for PostgreSQL.

---

## 7. Artefact index

Each run below has its raw data bundled at `experiment-artifacts/<run-id>-raw-run-data.zip`, with the
SHA-256 in the matching `experiment-artifacts/<run-id>-SHA256SUMS.txt`, and its per-corpus analysis at
`experiment-results/<run-id>.md`:

| Engine | Corpus | Run ID |
|---|---|---|
| PostgreSQL | tpch | `tpch-sf1-mixed-unraid-20260701-090642` |
| DuckDB | tpch | `tpch-sf1-mixed-duckdb-unraid-20260701-090642` |
| PostgreSQL | real-world | `real-world-sf1-mixed-unraid-20260701-090642` |
| DuckDB | real-world | `real-world-sf1-mixed-duckdb-unraid-20260701-090642` |
| PostgreSQL | job-imdb | `job-imdb-mixed-unraid-20260701-102515` |
| DuckDB | job-imdb | `job-imdb-mixed-duckdb-unraid-20260702-125639` |

Full per-template data (medians, per-pair improvements, CV, p-values, bootstrap CIs, decisions) is in
each run directory's `controlled_template_summary.csv` under `experiment-runs/<corpus>-evaluation/<run-id>/`.

**Reproducibility notes.** All gate thresholds (alpha = 0.05, improvement 2%, CV 0.30, 30 pairs) are
identical across engines. The DuckDB JOB run was executed in batches of 16 templates (fresh
rewrite-service per batch) to bound the embedded engine's in-process memory; per-template semantics
are unchanged from a single-pass run, and the final analysis is computed post-hoc over the exported
per-template records.
