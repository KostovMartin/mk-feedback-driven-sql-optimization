# Reproducing the published experiments

Use the [main commands](../../README.md) for a new evaluation. The optional commands
below reproduce specific historical analyses. Paths in the table are relative to
this directory. Run the examples from the repository root.

| Task | Command or directory | Default input |
| --- | --- | --- |
| Budget of two | [budget/run-budget2-experiment.ps1](budget/run-budget2-experiment.ps1) | JOB mixed export and an explicit `-Model` |
| Unmeasured candidates | [budget/run-forgone-sample.ps1](budget/run-forgone-sample.ps1) | JOB mixed export |
| Join collapse limit | [budget/run-collapse-limit-sweep.ps1](budget/run-collapse-limit-sweep.ps1) | JOB mixed export and `-CollapseLimit` |
| Adversarial checks | [formal-gate/run-formal-gate-experiment.ps1](formal-gate/run-formal-gate-experiment.ps1) | Real-world mixed SF1 export |
| Drift monitoring | [drift/run-drift-experiment.ps1](drift/run-drift-experiment.ps1) | Controlled drift workload |
| DuckDB smoke check | [duckdb/run-duckdb-smoke.ps1](duckdb/run-duckdb-smoke.ps1) | TPC-H and optional [seeded fixtures](duckdb/fixtures/README.md) |
| Post-hoc analyses | [analysis/](analysis/) | Published ZIPs |

## Offline analyses

Python 3.11 or newer reads the ZIPs directly after verifying each SHA-256 digest.
The [versioned profile](../../config/reproduction.json) selects the archived runs,
the [promotion thresholds](../../docs/statistical-analysis-configuration.md) and
the simulation settings. To analyze a different extracted export, pass its
directory as the only argument. That mode uses local data without a digest check.

```powershell
python scripts/reproduction/analysis/a1_regret_metric.py
python scripts/reproduction/analysis/a2_relation_split.py
python scripts/reproduction/analysis/a3_cusum_arl.py
```

A1 compares the first admitted candidate with the best feasible measured candidate.
A2 counts relations for explicit joins confirmed in both phases. If the JOB snapshot
omits the SQL files, it reads the matching template from `query_templates.csv`.
A3 identifies the drift and control candidates from the run metadata and uses the
recorded detector settings and change point.

## Historical case counts

Seven archived `real-world-sf1-mixed` runs report `workload_entries = 8` in
`manifest.json`. Each has ten distinct queries in `workload_case_results.csv`.
Use the CSV for case counts. The historical archives and their digests are
unchanged. New TPC-H and controlled runs count the exported case records,
including unsuccessful cases and cases with no candidate.

## Running new measurements

The PowerShell commands start services and may reset project database volumes.
Use a dedicated Compose project with disposable volumes. Follow the
[setup instructions](../../README.md) for the corresponding corpus. JOB data
and the external SQL corpus must be staged locally.

For experiments requiring an export, verify the recorded ZIP against its
`-SHA256SUMS.txt` file, then extract the contents directly under the applicable path.

- `experiment-runs/job-imdb-evaluation/<run-id>/` for the budget experiments
- `experiment-runs/real-world-evaluation/<run-id>/` for the adversarial checks

The profile supplies the default run IDs. Use `-SourceRunId` to select another
compatible export. Recorded JOB replays prefer the saved SQL files and can recover
the baseline SQL by template fingerprint from the same export. These commands
write fresh run IDs. Retain the published archives for historical comparisons.
