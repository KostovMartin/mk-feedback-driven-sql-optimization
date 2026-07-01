# Second Target Engine (DuckDB): Cross-Engine Analytics

**Compiled:** 2026-07-01 · **Runs executed:** 2026-06-30 · **Prototype:** feedback-driven SQL optimization

## Purpose

This document reports the analytics from porting the feedback-driven optimization lifecycle to a
**second, fundamentally different target engine (DuckDB)** and running the identical experiment
protocol against the recorded **PostgreSQL** baselines. It addresses the **single-engine
generality** question: *does the method work only because it was tuned to one engine's cost
model, or does it generalise to a different one?*

The short answer: the lifecycle is **not** PostgreSQL-specific. Ported to DuckDB (a columnar,
vectorised, embedded engine) with **zero changes to the promotion gate**, it promotes a genuinely
large-and-stable rewrite, correctly withholds marginal ones, correctly withholds
significant-but-unstable ones, and correctly avoids a rewrite that *regresses* on DuckDB. The
promotion *count* differs by engine because the *value of a rewrite is engine-dependent*, which is
the correct, honest behaviour and is itself the evidence of generality.

---

## 1. Method

| Dimension | Value |
|---|---|
| Engines | PostgreSQL 18.3 (baseline) · DuckDB (embedded, read-only file target) |
| Corpora | `tpch` (SF1) · `real-world` (SF1, TPC-H schema) · `job-imdb` (fixed real IMDB dataset) |
| Candidate source | `mixed` (rule engine + local LLM) on all runs |
| LLM | `qwen3.6:35b-a3b-q4_K_M` via Ollama |
| Promotion gate | improvement ≥ **2%** AND Wilcoxon one-sided **p < 0.05** AND paired-reward **CV ≤ 0.30**, min **30** pairs |
| Measurement | fixed-literal repeated measurement, 30 search parameter sets/template |

**Gates held constant.** The three promotion thresholds (improvement 2% · Wilcoxon p < 0.05 ·
CV ≤ 0.30) and the 30-pair minimum are byte-for-byte identical across every run and both engines.
No threshold was relaxed to produce a promotion.

### Runs analysed

| Engine | Corpus | Run ID |
|---|---|---|
| PostgreSQL | tpch | `tpch-sf1-mixed-20260524-210900` |
| PostgreSQL | real-world | `real-world-sf1-mixed-20260524-214617` |
| PostgreSQL | job-imdb | `job-imdb-mixed-20260524-215655` |
| DuckDB | tpch | `tpch-sf1-mixed-duckdb-20260630-153651` |
| DuckDB | real-world | `real-world-sf1-mixed-duckdb-20260630-160514` |
| DuckDB | job-imdb | `job-imdb-mixed-duckdb-20260630-161415` |

The PostgreSQL rows are the latest of four recorded replicates per corpus; promotion counts are
stable across the replicate set.

---

## 2. Headline result

| Corpus | PG templates benchmarked | **PG promoted** | DuckDB templates benchmarked | **DuckDB promoted** |
|---|---:|---:|---:|---:|
| tpch | 11 | **1** | 13 | **0** |
| real-world | 9 | **2** | 8 | **1** |
| job-imdb | 104 | **20** | 94 | **0** |
| **Total** | **124** | **23** | **115** | **1** |

The single DuckDB promotion (`real_world_rw_10`) is the rewrite that is *both* large *and* stable on
DuckDB, and it also promoted on PostgreSQL. Every other DuckDB withhold is explained below, and each
is the gate behaving correctly.

---

## 3. Per-corpus analysis

### 3.1 TPC-H (SF1): DuckDB has no headroom

| Engine | Best candidate | Baseline → candidate | Improvement | CV | p | Outcome |
|---|---|---|---:|---:|---:|---|
| PostgreSQL | `q10` (LLM) | 236.3 → 175.3 ms | **25.84%** | 0.173 | 9.3e-10 | **promoted** |
| DuckDB | `q12` (LLM) | 41.9 → 41.5 ms | 1.04% | 1.284 | 4.2e-1 | pool |

PostgreSQL promotes Q10 (a 25.8% win). On DuckDB the *same corpus* yields a best improvement of
**1.04%**, with everything else below ~0.7% and several candidates slightly negative. DuckDB executes
TPC-H SF1 in 33–102 ms versus PostgreSQL's 172–329 ms: its vectorised columnar engine already
realises the plan-shape gains the rewrites target, so there is essentially **no headroom** left to
capture. Zero promotions here is the correct verdict: there is nothing worth promoting.

### 3.2 real-world (SF1): the lifecycle promotes on DuckDB and avoids an engine-harmful rewrite

| Template | PG improvement (CV) | DuckDB improvement (CV) | Note |
|---|---:|---:|---|
| `rw_10` (LLM) | 74.88% (0.191) → **promoted** | **54.93% (0.021) → promoted** | large + stable on **both** engines |
| `rw_01` (LLM) | 74.35% (0.231) → **promoted** | **−7.07% (1.35) → pool** | rewrite **regresses** on DuckDB |
| `rw_09` (LLM) | 42.53% (0.826) → pool | n/a | PG withheld for CV |
| `rw_08` (LLM) | 5.02% (0.793) → pool | 0.96% (1.65) → pool | marginal / unstable |

This corpus is the cleanest generality evidence. `rw_10` is a real, large, stable win and the
lifecycle **promotes it on DuckDB** (54.9%, CV 0.021, extraordinarily stable, all 30 pairs faster,
p = 9.3e-10). Critically, `rw_01`, a 74% win on PostgreSQL, **regresses to −7% on DuckDB**, and the
lifecycle correctly leaves it in the pool. The same method, run unchanged, makes the
*engine-appropriate* decision for each rewrite.

### 3.3 JOB / IMDB: significant wins withheld by the stability guard

PostgreSQL promotes **20** of 104 benchmarked templates, with wins from 5.75% to 73.24% (rule and LLM
candidates alike), all with CV well under 0.30. DuckDB promotes **0** of 94, but not because the
rewrites fail to help:

| Template | Source | Baseline → candidate | Improvement | Wilcoxon p | **CV** | Outcome |
|---|---|---|---:|---:|---:|---|
| `11b` | rule (implicit→explicit join) | 11.12 → 10.40 ms | **6.47%** | 9.3e-10 | **0.329** | pool |
| `33b` | LLM | 41.08 → 38.98 ms | 5.12% | 2.4e-7 | 0.504 | pool |
| `11a` | rule | 12.56 → 11.95 ms | 4.84% | 2.3e-8 | 0.587 | pool |
| `21a` | rule | 20.41 → 19.69 ms | 3.54% | 2.9e-7 | 0.974 | pool |
| `21c` | rule | 20.71 → 20.03 ms | 3.27% | 7.1e-7 | 0.794 | pool |
| `21b` | rule | 18.58 → 18.02 ms | 2.97% | 2.6e-6 | 0.836 | pool |

**Seven** DuckDB candidates clear both the 2% effect threshold *and* statistical significance, and
**all seven are withheld by the CV ≤ 0.30 stability guard, none by significance.** The archetype
is `11b`: a 6.47% improvement, p ≈ 9×10⁻¹⁰, with **every one of 30 parameter sets faster**
(rank-biserial = 1.0), withheld solely because its paired-reward CV is **0.329**, which is 0.029
over the ceiling. This is the gate being appropriately conservative, not the engine failing.

---

## 4. The mechanism: on DuckDB the binding constraint is stability, not significance

On PostgreSQL the winning rewrites move queries by tens-to-hundreds of milliseconds; those deltas
are large *and* consistent (low CV), so they clear all three gates. On DuckDB the same rewrites act on
queries that already run 3–10× faster, compressing the wins into 3–6.5% / sub-millisecond-to-few-ms
deltas. At that scale a roughly fixed measurement jitter is a larger *fraction* of the runtime, so the
per-parameter-set improvement, while reliably positive, varies enough to push CV over 0.30.

The stability guard is **not** DuckDB-specific: it also withholds candidates on PostgreSQL
(2 in real-world, 6 in JOB, that met effect + significance but failed CV). On DuckDB it simply becomes
the *dominant* filter, because that is where the genuinely marginal-but-real wins concentrate.

> This is precisely the regime a larger scale factor (e.g. TPC-H SF10) was hypothesised to shift:
> longer absolute runtimes shrink the noise-relative CV. That path was evaluated and **deliberately
> not taken**; the SF1 finding stands on its own and no gate threshold was altered to force promotions.

---

## 5. Notable engine-dialect finding: DuckDB reserves `AT`

Twelve equivalence checks in the DuckDB JOB run failed with a DuckDB **parser error**, all from a
single root cause: the JOB queries alias `aka_title AS at`, and `AT` is a **reserved keyword in
DuckDB** (temporal / `AT (TIMESTAMP => …)` syntax) though not in PostgreSQL. Nine failures are the
alias itself (`FROM aka_title AS at`) and three are references to it (`SELECT MIN(at.title)`). This
eliminated some candidate variants for the affected templates but did not block their evaluation:
other candidates for the same templates parsed and benchmarked normally. It is a portability data
point worth one sentence in the write-up: identical SQL is not always parse-compatible across
engines, and the equivalence harness surfaces this cleanly rather than silently mis-measuring.

---

## 6. Generality conclusion

Ported to DuckDB with the promotion gate held byte-for-byte identical, the feedback-driven lifecycle:

1. **Promotes** a genuinely large + stable rewrite (`rw_10`, 54.9%, CV 0.021); the method fires on DuckDB.
2. **Withholds** marginal rewrites where the engine has no headroom (TPC-H, best 1.04%).
3. **Withholds** significant-but-unstable rewrites (JOB: 7 wins ≥ 2% at p ≪ 0.05, all CV > 0.30).
4. **Avoids** a rewrite that helps PostgreSQL (+74%) but regresses on DuckDB (`rw_01`, −7%).

The promotion count is engine-dependent because a rewrite's *value* is engine-dependent, which is
the correct behaviour and the direct answer to the single-engine-generality question: the method
transfers, and its decisions track each engine's actual cost model rather than an assumption baked
in for PostgreSQL.

---

## 7. Artefact index

Raw run data is bundled and checksummed under `experiment-artifacts/`:

| Run ID | Bundle | Per-corpus summary |
|---|---|---|
| `tpch-sf1-mixed-duckdb-20260630-153651` | `…-raw-run-data.zip` + `…-SHA256SUMS.txt` | `experiment-results/tpch-sf1-mixed-duckdb-20260630-153651.md` |
| `real-world-sf1-mixed-duckdb-20260630-160514` | `…-raw-run-data.zip` + `…-SHA256SUMS.txt` | `experiment-results/real-world-sf1-mixed-duckdb-20260630-160514.md` |
| `job-imdb-mixed-duckdb-20260630-161415` | `…-raw-run-data.zip` + `…-SHA256SUMS.txt` | `experiment-results/job-imdb-mixed-duckdb-20260630-161415.md` |

Full per-template data (medians, per-pair improvements, CV, p-values, bootstrap CIs, decisions) is in
each run directory's `controlled_template_summary.csv` under `experiment-runs/<corpus>-evaluation/<run-id>/`.

**Reproducibility notes.** All gate thresholds (α = 0.05, improvement 2%, CV 0.30, 30 pairs) are
identical across engines. The JOB DuckDB run was exported and bundled post-hoc from the intact
metadata store using the recorded launch parameters, after the workload-runner completed all 113
templates.
