# Allocation Rule Verification (Review Item C1)

This document answers review item C1 regarding the slot-allocation mechanism claimed
in the manuscript. It records the code-path citations, the derivation script, the
actual output from run J, and the confirmed allocation rule statement.

## Code-path citations

| Location | Role |
|---|---|
| `src/QueryOptimizer.WorkloadRunner/Workloads/CandidateFlow.cs:20-58` (`SelectCandidateIntake`) | Intake filter; in mixed corpora `expected_candidate_source_detail = candidate-pool`, so all validated candidates enter the pool. |
| `src/QueryOptimizer.WorkloadRunner/Workloads/CandidateFlow.cs:271-379` (`RunBackgroundOptimizerAsync`) | Bandit selects ONE arm per invocation; `BACKGROUND_OPTIMIZER_ROUNDS=1`. When any arm has `TotalPulls == 0`, the `InitialPull` branch fires deterministically (see `BanditPolicy.cs`). |
| `src/QueryOptimizer.WorkloadRunner/Metadata/MetadataRepository.cs:320-366` (`LoadBanditArmsAsync`) | Arms loaded `ORDER BY c.created_at, c.id`; rule candidates are created before LLM candidates within one invocation, so with zero prior pulls they appear first in the arm list. |
| `src/rewrite-service/app/rules/engine.py:44-71` (`_RULES` tuple) | `implicit_to_explicit_join` is at index 7, `implicit_to_explicit_join_alternate_order` at index 8 — this controls candidate generation order, not slot allocation directly. |

Seeded bandit: `BANDIT_RANDOM_SEED=12345` (`CandidateFlow.cs`). When any arm has
`TotalPulls == 0`, `SelectCandidate` takes the `InitialPull` branch before any strategy
dispatch: it filters arms to those with `TotalPulls == 0`, orders them by `CreatedAt`
ascending and then by `CandidateId` (ordinal string comparison) as a tie-breaker, and
returns the `FirstOrDefault()`. This is a deterministic selection — Thompson sampling
(which uses a Normal sampler via Box-Muller, not Beta priors) is only invoked on
subsequent pulls once all arms have been pulled at least once. In the recorded runs
(`BACKGROUND_OPTIMIZER_ROUNDS=1`, all arms unpulled), the slot therefore went to the
first arm in creation order via this `InitialPull` branch.

## Derivation script (run against run J)

```powershell
$run = 'experiment-runs\job-imdb-evaluation\job-imdb-mixed-20260523-101959'
$cands = Import-Csv (Join-Path $run 'candidates.csv')
$byTemplate = $cands | Where-Object { $_.semantic_status -eq 'validated' } | Group-Object template_fingerprint
$overlap = @()
foreach ($g in $byTemplate) {
    $ruleCount = 0; $llmCount = 0
    foreach ($row in $g.Group) {
        if ($row.source_type -eq 'rule') { $ruleCount++ }
        if ($row.source_type -eq 'llm')  { $llmCount++ }
    }
    if ($ruleCount -ge 1 -and $llmCount -ge 1) { $overlap += $g }
}
"validated overlap templates: $($overlap.Count)"
$measured = @()
foreach ($g in $overlap) {
    $measuredRows = @()
    foreach ($row in $g.Group) {
        if ([int]$row.benchmark_runs -gt 0) { $measuredRows += $row }
    }
    $measuredSources = ($measuredRows | Select-Object -ExpandProperty source_type | Sort-Object -Unique) -join '+'
    $measuredDetails = ($measuredRows | Select-Object -ExpandProperty source_detail | Sort-Object -Unique) -join ';'
    $measured += [pscustomobject]@{
        template = $g.Name.Substring(0,12)
        measured_sources = $measuredSources
        measured_details = $measuredDetails
    }
}
$measured | Group-Object measured_sources | Select-Object Name, Count
$measured | Format-Table -AutoSize
```

## Actual output

```
validated overlap templates: 54

Name  Count
----  -----
rule     54

template     measured_sources measured_details
--------     ---------------- ----------------
1949829869bc rule             rule:implicit_to_explicit_join
8bc846a6ce05 rule             rule:implicit_to_explicit_join
dbd3a4248d23 rule             rule:implicit_to_explicit_join
3ae92433dc30 rule             rule:implicit_to_explicit_join
ca5247399d34 rule             rule:implicit_to_explicit_join
... (54 rows total, all measured_sources = rule, all measured_details = rule:implicit_to_explicit_join)
```

## Confirmed allocation rule statement

Review item C1 asked whether "a validated rule candidate takes the slot, explicit-join
preceding its alternate-order variant." The claim is observationally confirmed (54/54
cases) and the corrected mechanism is the deterministic `InitialPull` branch in
`BanditPolicy.SelectCandidate`, not a configured rule-family priority and not Thompson
sampling. In run J (54 templates with both a validated rule candidate and a validated
LLM candidate), the single measurement slot was taken by the rule candidate in all 54
cases. This occurred because all arms had `TotalPulls == 0` at the time of selection
(`BACKGROUND_OPTIMIZER_ROUNDS=1`), so `SelectCandidate` took the `InitialPull` branch:
it sorted the zero-pull arms by `CreatedAt` ascending (then by `CandidateId` as
tie-breaker) and selected the first. Rule candidates are created before LLM candidates
within each invocation, so they have an earlier `CreatedAt` timestamp and appear first
in that ordering. The `implicit_to_explicit_join` rule (index 7 in `_RULES`,
`src/rewrite-service/app/rules/engine.py`) generates candidates before any LLM call,
so its candidate is consistently created first — "explicit-join preceding its
alternate-order variant" follows from the `_RULES` tuple order, which is deterministic.

The corrected allocation rule statement is: "In the recorded run (54 templates with
overlap between validated rule and LLM candidates, `BACKGROUND_OPTIMIZER_ROUNDS=1`,
all arms unpulled), the measurement slot was allocated to the rule candidate in all 54
cases via the deterministic `InitialPull` branch of `BanditPolicy.SelectCandidate`
(`BanditPolicy.cs`): the unpulled arm with the earliest creation timestamp is selected
first, and rule candidates are created before LLM candidates within each invocation
(`MetadataRepository.cs LoadBanditArmsAsync ORDER BY c.created_at, c.id`). The
`implicit_to_explicit_join` rule candidate precedes its alternate-order variant because
of its earlier position in the `_RULES` tuple (`src/rewrite-service/app/rules/engine.py`).
The manuscript's data-derived claim (rule candidate takes the slot) is confirmed
observationally; the mechanism is deterministic initial-pull-by-creation-order, not a
configured rule-family priority. Thompson sampling (which uses a Normal sampler, not
Beta priors) applies only on subsequent pulls once all arms have been pulled at least
once."

**Source run:** `experiment-runs/job-imdb-evaluation/job-imdb-mixed-20260523-101959` (run J).
**Data file:** `candidates.csv` (read-only; no data was modified or regenerated).
