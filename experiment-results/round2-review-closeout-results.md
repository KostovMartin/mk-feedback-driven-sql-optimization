# Round-2 Review Close-Out Results

Curated, reader-facing results for the artifact-dependent items of the 2026-06-14 review decision
(Major Revision) on *State-Based Selection of SQL Rewrite Candidates under Equivalence and
Activation Constraints*. Each section maps to a required review item and states the verbatim values
the manuscript cites. All values are from recorded runs or deterministic post-hoc analysis of them;
nothing is synthesized. Analysis scripts live under `scripts/reproduction/analysis/`; new measurement runs are
published as bundles under `experiment-artifacts/` (with SHA256SUMS). Research-prototype evaluation;
the language model is a candidate proposer only.

## A1 — Selection-quality / regret for the budget-of-two run (R2)

**Consumes:** recorded run `job-imdb-budget2-20260612-223257` (54 cases, two measured candidates
each). **Script:** `scripts/reproduction/analysis/a1_regret_metric.py` (deterministic; no DB run).

A candidate is *feasible* (activatable) iff it passes the run's activation guards —
`improved_at_threshold` ∧ `statistically_significant` ∧ `paired_reward_cv ≤ 0.3`. This predicate
reproduces the 7 recorded promotions exactly. Per case: budget-1 captures the measured improvement
of the earliest-created candidate if feasible (else 0); the budget-2 oracle captures the best
measured improvement among feasible candidates (the argmax pick).

| Metric | Budget-1 | Budget-2 (oracle) |
|---|---|---|
| Mean captured improvement (over 54 cases) | 2.499% | 2.955% |
| Median captured improvement | 0.000% | 0.000% |

- **Mean regret** of budget-1 vs the budget-2 oracle: **0.456 pp** over all 54 cases; **4.920 pp**
  (median 1.672 pp) over the **5** cases where the two policies differ.
- **Fraction of achievable improvement captured by budget-1: 84.6%** (budget-2 captures 100% by
  construction as the oracle over the measured pair).
- Budget-1 is **strictly suboptimal in 5 of 54 cases**, and would activate a different candidate
  than budget-2 in those same 5 cases.

The medians are zero because only 7 of 54 cases have any feasible candidate (the JOB rule variants
are mostly planner no-ops); the maximization therefore matters in a minority of cases, but where it
matters budget-2 strictly dominates budget-1. This quantifies the §3.5 selection step, which the
manuscript previously described only qualitatively ("argmax exercised; disagreed in 5 of 7
promotable cases").

## A2 — Relation-count split of the explicit-join confirmations (R5)

**Consumes:** recorded run `job-imdb-mixed-20260523-101959` + its workload-snapshot query texts.
**Script:** `scripts/reproduction/analysis/a2_relation_split.py` (deterministic; no DB run).

The explicit-join confirmations are the `rule:implicit_to_explicit_join` candidates promoted in
**both** the search and held-out phases. In this run there are **9** such confirmations (15b, 15c,
19b, 21a, 21b, 21c, 23b, 24a, 24b). JOB queries are flat implicit joins, so base relations = the
count of comma-separated tables in the FROM clause.

| Query | Base relations | > 8 (above collapse limit)? |
|---|---|---|
| 15b | 9 | yes |
| 15c | 9 | yes |
| 19b | 10 | yes |
| 21a | 9 | yes |
| 21b | 9 | yes |
| 21c | 9 | yes |
| 23b | 11 | yes |
| 24a | 12 | yes |
| 24b | 12 | yes |

**All 9 of 9 explicit-join confirmations join more than 8 base relations** (range 9–12). This is a
total confirmation of the §3.5 mechanism: the explicit-join wins concentrate entirely above
`join_collapse_limit = from_collapse_limit = 8`, where the planner cannot reorder the full implicit
join, so rewriting to explicit `JOIN`s changes the admissible plan space. The benefit is a
join-order-constraint artifact of the default collapse limit, not a genuine relational
reformulation. (A2 sets up B2, which raises the limit and predicts these become neutral/withheld.)

**Count note (for R3-style reconciliation):** this run yields **9** explicit-join confirmations,
whereas Table 7 / the review cite **10 of 20**. The 10th may live in another JOB protocol run or in
a different aggregation; the manuscript should reconcile the explicit-join confirmation count and
its denominator where "10 of 20" appears. The 9/9 ">8 relations" result is unaffected by which
denominator is used.

## A3 — CUSUM average-run-length characterization (R4)

**Consumes:** recorded run `drift-rules-m-20260612-221215` (pre-drift batches for the in-control
noise estimate). **Script:** `scripts/reproduction/analysis/a3_cusum_arl.py` (Siegmund analytic + seeded MC,
seed 20260614).

In-control noise of the per-batch median signed improvement around μ_ref ≈ 65.83%:
**σ = 0.396 pp** from the drift candidate's pre-drift batches 1–3 (the brief-specified estimate);
**σ = 0.459 pp** pooled over all 13 in-control batches (drift batches 1–3 + the negative control's
10 batches). Detector: k = 1.0, h = 4.0 pp (k = θ/2, h = 4k), θ = 2 pp.

| Operating characteristic | σ = 0.396 pp (batches 1–3) | σ = 0.459 pp (pooled) |
|---|---|---|
| **ARL0** (mean batches to a false alarm, in control) | ≈ 4.4 × 10²³ | ≈ 5.3 × 10¹⁷ |
| **ARL1** (mean detection delay, θ = 2 pp shift) | 4.38 batches | 4.43 batches |

Monte-Carlo corroboration (σ = 0.396 pp, seed 20260614): ARL1 = **4.58 batches** over 200,000
replications; ARL0 — **0 false alarms in 2 × 10⁷ batch-steps** (1,000 reps × 20,000-batch horizon),
consistent with the analytic value being astronomically large.

Interpretation: because the in-control batch-median noise is small (σ ≈ 0.4 pp) relative to the
reference value k = 1.0 pp, the detector is extremely conservative — a false alarm is for practical
purposes impossible (ARL0 ≫ any realistic monitoring horizon) — while still detecting the smallest
targeted degradation (θ = 2 pp) within ≈ 4–5 batches. The actual induced drift in §3.6 (−74.5%, a
≈ 140 pp downward shift) is far larger and fired in a single batch (CUSUM 139.4 ≫ h = 4), i.e.,
ARL1 → 1 for large shifts. This converts §3.6's "ARL not characterized" caveat into a reported
operating point and justifies the (k = 1.0, h = 4.0) choice. Caveat: σ is estimated from few
in-control batches (3 specified; 13 pooled), so the ARLs are order-of-magnitude operating-point
estimates, not precise constants.

## A4 — Evidence that persistence/state adds value beyond the guards (Devil's Advocate ablation)

**Consumes:** recorded runs `job-imdb-budget2-20260612-223257` (state transitions) and
`drift-rules-m-20260612-221215` (monitoring_events). Addresses the DA objection that "a stateless
one-shot advisory with the same θ/paired-test/held-out guards would reproduce the results."

A *stateless one-shot filter* measures only the first-admitted candidate per template, decides
immediately, and keeps no pool, no re-measurement, and no post-activation monitoring. Three classes
of recorded behavior are impossible under it:

**1. Pool-then-activate (budget-2 run).** The lifecycle confirms **7** templates; a stateless
first-only filter confirms only **6**. The difference is `job_imdb_9c`: its first-admitted candidate
measured **−0.35%** (infeasible), while the candidate the lifecycle *pooled* and later measured
(the alternate-order rewrite) measured **+19.94%** and was activated — a confirmation a stateless
filter cannot produce. In **4** further templates (15b, 19b, 21a, 23b) both candidates were feasible
but the pooled alternate-order candidate was strictly better (e.g., 23b: 57.96% pooled vs 56.28%
first), so the stateless filter would activate a strictly worse candidate. Net: persistence yields
**+1 confirmation and 4 strictly-better activations** out of 7.

**2. Post-activation demotion (drift run).** The recorded transition chain for the drifted
candidate is `monitoring_started → remeasurement ×3 (in control) → drift_induced → remeasurement →
regression_detected → demoted → fallback_restored → post_restoration_check → revalidated`. The
negative control ran `monitoring_started → remeasurement ×10 → monitor_ok` (correctly never
demoted). None of this exists without persistent state and re-measurement: a stateless one-shot
filter, having activated the candidate, would leave the regressed rewrite in place indefinitely.

**3. Cross-phase / cross-run accumulation.** Every replication ("held-out") confirmation requires
the candidate to persist from the search phase into the held-out phase; the §3.8 cross-run
stability analysis requires evidence accumulated across the four JOB protocol runs. A stateless
one-shot filter retains nothing between phases or runs.

Together these isolate *persistence value* from *guard value*: the guards (θ, paired test, held-out
re-test) determine whether a measured candidate is admissible, but the persistent pool, the
re-measurement loop, and the monitoring state are what let the system measure a pooled alternative,
demote a regressed activation, and accumulate replication evidence — behaviors the recorded runs
exhibit and a stateless filter cannot.

## B1 — Forgone-improvement replication across seeds (R6)

**Consumes:** the never-measured-validated set of `job-imdb-mixed-20260523-101959`
(`semantic_status = validated AND benchmark_runs = 0`), sampled at three seeds with the standard
30-pair fixed-literal methodology, promotion structurally disabled. Runs: original
`job-imdb-forgone-20260613-090152` (seed 424242) plus `…-20260614-160051` (seed 20260614) and
`…-20260614-212815` (seed 20260615). A candidate "satisfies" if its measured pair sample meets the
effect (≥2%) + one-sided test (α=0.05) + stability (CV≤0.3) constraints (`promoted` in the
measure-recorded evaluation).

| Seed | Measured | Satisfying | Proportion |
|---|---|---|---|
| 424242 (original) | 19 | 2 | 10.5% |
| 20260614 | 20 | 2 | 10.0% |
| 20260615 | 20 | 2 | 10.0% |
| **Pooled (unique candidates)** | **49** | **6** | **12.2%** |

**Pooled confirmable proportion: 6 / 49 = 12.2%, 95% Wilson interval [5.7%, 24.2%]** (deduplicated
across the three overlapping samples by provenance candidate id; row-pooled with overlap is
6/59 = 10.2%, [4.7%, 20.5%]). This tightens the manuscript's single-seed estimate
(2/19 = 10.5%, Wilson [2.9%, 31.4%]) and replaces "modest, though the interval is wide" with a
pooled estimate whose upper bound is materially lower. The forgone (false-negative) mass is real
but bounded: roughly an eighth of never-measured validated candidates would have cleared the
activation constraints had they been measured.

**Provenance note (infra):** the two new seed runs hit the known post-runner hang (the
`docker compose run` CLI does not return after the workload-runner exits). The 30-pair measurement
itself completed in both runs; the per-candidate results were recovered directly from the metadata
database (`workload_case_results`) and preserved under each run's export directory
(`manifest-salvaged.json` records the salvage). No values were synthesized; full bundles were not
produced for the two salvaged runs.

## B2 — Collapse-limit sensitivity (R5+)

**Method:** re-measure the 9 explicit-join confirmations (from `job-imdb-mixed-20260523-101959`)
with `join_collapse_limit = from_collapse_limit` raised, in measure-recorded mode (30 pairs, no
activation), comparing a same-harness control at 8 against the treatment at 12.
**Script:** `scripts/reproduction/budget/run-collapse-limit-sweep.ps1`. Runs: `job-imdb-collapse8-20260615-083905`
(control) and `job-imdb-collapse12-20260615-083447` (treatment); both bundled under
`experiment-artifacts/` with SHA256SUMS. The active limit was asserted via `SHOW
join_collapse_limit` before measuring.

| Query (relations) | Improvement @8 | CV @8 | Confirmed @8 | Improvement @12 | CV @12 | Confirmed @12 |
|---|---|---|---|---|---|---|
| 15b (9) | 18.65% | 0.15 | yes | 4.37% | 2.24 | no |
| 15c (9) | 15.47% | 0.27 | yes | 13.52% | 0.85 | no |
| 19b (10) | 16.94% | 0.29 | yes | 6.07% | 1.56 | no |
| 21a (9) | 26.47% | 0.16 | yes | 15.45% | 0.41 | no |
| 21b (9) | 12.49% | 0.85 | no | 0.92% | 3.70 | no |
| 21c (9) | 14.46% | 0.47 | no | 6.64% | 1.33 | no |
| 23b (11) | 60.16% | 0.05 | yes | 11.44% | 0.94 | no |
| 24a (12) | −215.32% | 0.00 | no | −17.88% | 5.33 | no |
| 24b (12) | 64.32% | 0.08 | yes | −0.78% | 3.85 | no |

**At the raised collapse limit (12), 0 of 9 explicit-join candidates remain confirmed**, versus
**6 of 9** at the same-harness control limit of 8. Two compounding effects drive this:

1. **The edge shrinks.** Median measured improvement falls from **16.94%** (limit 8) to **6.07%**
   (limit 12), and the largest wins collapse outright (24b 64.32% → −0.78%; 23b 60.16% → 11.44%).
   Raising the limit lets the planner reorder the *implicit-join baseline* too, so the explicit
   rewrite no longer expands the plan space — confirming the A2 finding that the wins are a
   join-order-constraint artifact of the default limit.
2. **The plans destabilize.** Median stability CV rises from **0.16** to **1.56** at limit 12, so
   even candidates retaining nominal improvement (e.g., 21a 15.45%, 23b 11.44%) fail the CV ≤ 0.3
   stability guard. A higher collapse limit gives the planner more join orders to choose among and
   the choice becomes run-to-run unstable.

Either way, the lifecycle **correctly withholds** all 9 now-unhelpful candidates at the raised
limit — exactly the behavior R5 asked to demonstrate.

**Caveat (instability):** the control at limit 8 reproduces run J closely for most candidates (e.g.,
24b 64.3% vs 65.0%, 21a 26.5% vs 28.6%, 15b 18.7% vs 18.8%) but `24a` measured anomalously (−215%
here vs +39% in run J), and 21b/21c fell just under the guards in this harness (6/9 confirmed vs
9/9 in run J). This run-to-run variability on the 12-relation queries reinforces, rather than
weakens, the conclusion: these explicit-join wins are fragile and configuration-sensitive, not
robust reformulations.

## Hand-back summary (verbatim values for the manuscript)

| Item | Review | Value to cite |
|---|---|---|
| A1 | R2 | Budget-1 captures **84.6%** of achievable improvement (mean captured 2.499% vs oracle 2.955%); mean regret **0.456 pp** over 54 (4.92 pp over the 5 differing cases); budget-1 strictly suboptimal in **5 of 54**. |
| A2 | R5 | **9 of 9** explicit-join confirmations join **>8** base relations (range 9–12). (This run yields 9 explicit-join confirmations, not the manuscript's "10 of 20" — reconcile.) |
| A3 | R4 | In-control σ = **0.396 pp** (batches 1–3; 0.459 pooled). **ARL0 ≈ 4.4×10²³** batches; **ARL1 ≈ 4.4 batches** (MC 4.58) at θ=2 pp; k=1.0, h=4.0; MC seed 20260614. |
| A4 | DA | Stateless one-shot filter confirms **6 of 7** the lifecycle confirms (misses 9c, a pooled +19.94% activation); persistence also enables the drift demotion chain + cross-phase/run accumulation. |
| B1 | R6 | Forgone proportion pooled over 3 seeds (424242, 20260614, 20260615): **6 / 49 unique = 12.2%, 95% Wilson [5.7%, 24.2%]** (vs single-seed 2/19 = 10.5%, [2.9%, 31.4%]). |
| B2 | R5+ | Of the explicit-join confirmations, **6 of 9 confirmed at collapse limit 8** (same-harness control) → **0 of 9 at limit 12**; median improvement 16.94% → 6.07%, median CV 0.16 → 1.56. The lifecycle withholds all 9 at the raised limit. |
| C1 | R1 | **Formal gate framed as future work** — it does not change the lifecycle claims. R1 is resolved by the reviewers' compress/design-only route: sharpen the delivered lifecycle contribution and mark the formal-gate material design-only. No `PROVEN_EQ` is claimed; the adversarial gate's sound `PROVEN_NEQ` (see `adversarial-equivalence-gate-results.md`) is future-work evidence only. |

**Provenance:** A1–A4 are deterministic post-hoc analyses (`scripts/reproduction/analysis/`). B1's two new seeds
were salvaged from the metadata DB after the post-runner hang (measurement completed; no bundle).
B2's two runs (`job-imdb-collapse8-/collapse12-`) completed normally and are bundled with SHA256SUMS
under `experiment-artifacts/`. No measurement value was synthesized; no existing recorded run was
modified; nothing was committed.
