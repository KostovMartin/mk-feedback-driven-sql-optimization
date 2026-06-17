# Design: PostgreSQL Schema-Aware Adversarial Equivalence Gate (IJOCTA pub-02 extension)

Date: 2026-06-13
Status: approved design, pending implementation plan
Source design spec (author-level): `mk-feedback-driven-sql-optimization-dissertation/publications/02-IJOCTA/schema_aware_formal_equivalence_gate.md`

## 1. Goal and scope

Extend the rewrite lifecycle with a schema-aware *adversarial* equivalence gate implemented
entirely on PostgreSQL (no external prover). It upgrades the current single-fixed-instance
empirical equivalence check into a multi-instance check that:

- soundly detects NON-equivalence by finding a concrete counterexample database instance
  (status `PROVEN_NEQ` with a persisted witness), and
- raises confidence in equivalence by surviving an adversarial instance budget
  (status `EMPIRICAL_EQ`, explicitly NOT a formal proof).

This is a deliberately reduced-scope realisation of the author's formal-gate spec. Because
PostgreSQL executes queries on instances and cannot quantify over all instances, the gate
does NOT and cannot return `PROVEN_EQ`. The full formal backend (SQLSolver/Z3) remains
documented future work.

### Non-goals
- No `PROVEN_EQ` / formal universal-equivalence claim; no new SQL equivalence prover.
- No production-readiness claims; the LLM stays a candidate proposer only.
- Default prototype behavior unchanged: the gate is opt-in (config-gated, default off), so
  all previously reported runs and the standard main runs remain bit-for-bit comparable.
- No commits/tags without explicit user request; no modification of existing recorded runs.

## 2. Decisions log (user-approved)

| Decision | Choice |
|---|---|
| Backend | PostgreSQL itself (no external prover) |
| Claim level | Sound PROVEN_NEQ (witness) + strengthened EMPIRICAL_EQ; no PROVEN_EQ |
| Isolation mechanism | Temp-table shadowing in an isolated transaction in the rewrite-service session (Approach A) |
| Instance generation | Full schema-aware constraint-respecting adversarial generation |
| Deliverable | Implementation + tests + one recorded replay gate run |
| Default policy | Gate opt-in; default off so existing runs are unchanged |

## 3. Architecture

### 3.1 Mechanism: temp-table shadowing

For a candidate pair (original q, candidate q') and a generated instance, the rewrite-service
opens an isolated transaction on its existing target-DB connection and creates TEMP tables
named exactly like the referenced base tables (orders, lineitem, ...). Because the pg_temp
schema precedes public in search_path, the queries' unqualified table references resolve to
the temp (synthetic) instance. Both queries run against that instance with the parameter
bindings; result bags are compared. The transaction is rolled back, so the benchmark data and
catalog are untouched.

Constraints/limits (each maps to a non-equivalence-safe status, never a false EQ):
- Only unqualified base-table references are shadowable; a schema-qualified reference
  (e.g. public.orders) or a table missing from schema_context -> UNSUPPORTED_FRAGMENT.
- Tables whose constraints/types cannot be generated (unsupported type, unmodellable check)
  -> UNSUPPORTED_FRAGMENT / UNKNOWN.
- Very large referenced-table counts where instance generation is impractical -> UNKNOWN
  (the gate is most useful for the few-table rule-rewrite cases).

### 3.2 Components (each one responsibility, independently testable)

Python (rewrite-service):
1. app/validation/formal_fragment.py - classify_fragment(original_sql, candidate_sql,
   schema_context) -> FragmentDecision. Pure. Detects unsupported constructs (volatile funcs
   random()/now()/clock_timestamp()/sequences, window funcs, recursive CTEs, LIMIT/OFFSET
   without fully-preserved order, qualified-name shadow conflicts, references absent from
   schema_context, ungeneratable types). Returns supported flag + structured reasons.
2. app/validation/instance_generator.py - generate_instances(schema_slice, seed, budget) ->
   list[Instance]. Pure/deterministic. Per referenced table emits adversarial rows honouring
   PK/UNIQUE/NOT NULL/FK (parents before children), covering: empty, single-row,
   duplicate-inducing, NULL-in-nullable, and boundary-value instances. An Instance is a
   mapping table -> rows.
3. app/validation/adversarial_equivalence.py - run_adversarial_gate(conn, q, q', params,
   schema_slice, config) -> GateDecision. Orchestrates temp-table DDL + populate +
   execute-both + bag-compare per instance, inside one rolled-back transaction; first mismatch
   -> PROVEN_NEQ + witness; all pass -> EMPIRICAL_EQ.
4. app/validation/schema_slice.py - extract the referenced-table slice (relations, columns,
   types, PK/UNIQUE/FK/NOT NULL) from the schema_context payload + a conservative temp-DDL renderer.

API/models (rewrite-service app/api/models.py):
5. Extend EquivalenceConfig with an adversarial block (enabled default False, instance_budget
   default e.g. 12, seed, per_instance_timeout_ms). Extend EquivalenceResponse with an
   adversarial_result (status, instances_tried, valid_instances, witness summary, elapsed_ms).
   The existing live-instance empirical check is retained and used as the fallback when the
   gate is off or returns UNSUPPORTED/UNKNOWN.

.NET runner + metadata:
6. Runner wiring (CandidateFlow.cs equivalence call): pass schema_context and the adversarial
   config to validate-equivalence; when the gate returns PROVEN_NEQ the candidate is marked
   failed and never benchmarked; otherwise the existing path continues. Gated by a new option
   ADVERSARIAL_GATE_ENABLED (default false).
7. Metadata: new table formal_equivalence_checks (see section 5) + persistence + CSV export in
   scripts/export-tpch-results.sh; bundle the CSV.
8. Post-hoc analysis (scripts/lib/analyze-results.ps1): an "Adversarial Equivalence Gate"
   section counting PROVEN_NEQ (with witness examples), EMPIRICAL_EQ, UNSUPPORTED, UNKNOWN by source.

Run entry point:
9. scripts/run-formal-gate-experiment.ps1 - replays the recorded rule+LLM candidate SQL from
   an existing run through the gate (no new generation), persists results, exports, summarises,
   bundles. A new RUNNER_MODE = gate-recorded (or a focused harness) drives it.

Tests:
10. src/rewrite-service/tests/test_formal_fragment.py, test_instance_generator.py,
    test_adversarial_equivalence.py (the last using the compose target-db / ephemeral
    Postgres), plus the regression corpus fixtures (section 6).

## 4. Data flow

```text
candidate generation
  -> structural validation
  -> [ADVERSARIAL GATE if enabled]:
        classify_fragment
          unsupported -> fall back to existing single-instance empirical check
          supported   -> generate_instances -> per instance: temp-shadow + run both + bag-compare
                           mismatch -> PROVEN_NEQ (+witness) -> REJECT candidate
                           all pass -> EMPIRICAL_EQ -> continue
  -> AB/BA paired measurement
  -> guarded activation
```

Default (gate disabled) reproduces today's flow exactly: structural validation ->
single-instance empirical equivalence -> measurement -> activation.

## 5. Status model and persistence

Reduced status set (no PROVEN_EQ): OUTPUT_SCHEMA_MISMATCH, UNSUPPORTED_FRAGMENT, PROVEN_NEQ,
EMPIRICAL_EQ, UNKNOWN, ERROR. Activation may proceed only on EMPIRICAL_EQ (plus the existing
downstream gates); PROVEN_NEQ rejects.

New metadata table (idempotent migration in sql/metadata-schema.sql):

```sql
CREATE TABLE IF NOT EXISTS formal_equivalence_checks (
    id                   bigserial PRIMARY KEY,
    experiment_run_id    text NOT NULL,
    candidate_id         uuid REFERENCES candidates(id),
    template_fingerprint text,
    method               text NOT NULL DEFAULT 'postgres_adversarial',
    status               text NOT NULL,
    supported_fragment   boolean NOT NULL,
    instances_tried      integer NOT NULL DEFAULT 0,
    valid_instances      integer NOT NULL DEFAULT 0,
    witness              jsonb,
    diagnostics          jsonb NOT NULL DEFAULT '{}'::jsonb,
    elapsed_ms           double precision,
    checked_at           timestamptz NOT NULL DEFAULT now()
);
```

Witness JSON records the instance (per-table rows), parameter binding, and the differing rows
(bounded/truncated). Never stores production data; instances are synthetic.

## 6. Regression corpus (test fixtures, spec section 13.4)

Under src/rewrite-service/tests/fixtures/formal-equivalence/ (or inline), each case =
{original_sql, candidate_sql, schema_sql, expected_status, reason}:
- projection-alias-equivalent -> EMPIRICAL_EQ (survives all instances)
- predicate-reordering-equivalent -> EMPIRICAL_EQ
- redundant-subquery-wrapper-equivalent -> EMPIRICAL_EQ
- not-in-nullable-subquery -> PROVEN_NEQ (NULL-in-nullable instance is the witness)
- distinct-removal -> PROVEN_NEQ (duplicate-inducing instance is the witness)
- limit-without-order -> UNSUPPORTED_FRAGMENT
- volatile-function (now()) -> UNSUPPORTED_FRAGMENT
- output-shape-change -> OUTPUT_SCHEMA_MISMATCH

These double as the soundness demonstration: the NULL/duplicate witnesses are exactly the
cases the single-fixed-instance check can miss.

## 7. Recorded gate run (deliverable)

scripts/run-formal-gate-experiment.ps1 replays the recorded validated candidates (rule + LLM)
from a chosen prior run through the gate over the loaded schema, with the gate enabled, and
reports per source: counts of PROVEN_NEQ (with witnesses), EMPIRICAL_EQ, UNSUPPORTED_FRAGMENT,
UNKNOWN. Source run to replay: chosen at run time (default: the real-world corpus run, smallest
and self-contained; JOB optional). Output: standard export + post-hoc summary section + raw
bundle + SHA256SUMS under a new run ID. Any outcome is reportable (including "the adversarial
gate found no additional non-equivalences", which still strengthens the empirical-equivalence
confidence claim).

## 8. Error handling and integrity
- Temp-table setup/exec errors on an instance -> that instance recorded as errored; the gate
  continues other instances; if no instance could be evaluated -> UNKNOWN (never EQ).
- Per-instance timeout -> instance skipped; recorded; does not count toward the EMPIRICAL_EQ budget.
- Transaction always rolled back (no benchmark-data mutation); the gate uses a dedicated
  connection/transaction, never the benchmarking connection mid-measurement.
- No synthesized equivalence: only an actually-passed instance budget yields EMPIRICAL_EQ;
  only an actual witness yields PROVEN_NEQ.

## 9. Testing and verification
- Python unit tests: fragment classifier (each unsupported construct), instance generator
  (constraint-respecting; adversarial coverage; determinism by seed), schema-slice/temp-DDL.
- Integration tests (compose/ephemeral Postgres): the regression corpus -> expected statuses;
  witness content for the NEQ cases.
- ruff + mypy + pytest green; dotnet build + runner tests green; run-fast-check.ps1 green (with
  the new script registered in its syntax-check list and the guard test in
  test_tpc_h_evaluation_workflow.py updated for the new public script).
- Default-off regression check: with the gate disabled, an existing smoke/controlled path
  produces the same equivalence outcomes as before.

## 10. Risks
| Risk | Handling |
|---|---|
| Temp shadowing fails on qualified names / many-table queries | classify -> UNSUPPORTED/UNKNOWN; gate is opt-in and falls back to existing empirical check |
| Constraint-aware generation hard for wide joins | budget + per-table caps; UNKNOWN when infeasible (reduced scope acceptable) |
| Gate changes existing run outcomes | default off; recorded run is a new run ID; default-off regression test |
| JOB run hang in post-processing (seen before) | reuse the salvage recipe (exporter against intact DB) and prefer the smaller real-world corpus for the recorded run |

## 11. Order of work (for the plan)
1. Fragment classifier + tests. 2. Schema-slice + temp-DDL + tests. 3. Instance generator +
tests. 4. Adversarial orchestrator + integration tests (regression corpus). 5. API/model
extension. 6. Metadata table + exporter + analysis section. 7. Runner wiring (opt-in) +
default-off regression check. 8. Run entry point. 9. Recorded gate run + bundle. 10. Handback/
results doc updates.