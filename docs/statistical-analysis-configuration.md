# Statistical Analysis Configuration

This document records the statistical analysis configuration used by the post-hoc
analysis script `scripts/lib/analyze-results.ps1` for all recorded experiment runs.

## Confidence intervals

- Method: percentile bootstrap over paired benchmark medians
  (`Get-BootstrapMedianImprovementInterval` in `scripts/lib/analyze-results.ps1`).
- Statistic: median improvement percentage, computed as
  `(baseline_median - candidate_median) / baseline_median * 100` over resampled pairs.
- Resampling: pairs are drawn with replacement (resample size = original pair count).
- Resample count: B = 2000 (`-BootstrapIterations` default).
- Interval: 95% (2.5th and 97.5th percentiles of the bootstrap distribution, linear
  interpolation between order statistics).
- Seed policy: fixed seed 8675309 (`-Seed` default), single `System.Random` instance
  shared across all interval computations of one analysis invocation, so reported
  intervals are reproducible from the exported CSVs.

## Hypothesis test

- One-sided Wilcoxon signed-rank test on paired medians (exact distribution),
  implemented in the workload runner (`PromotionEvaluator`), alpha = 0.05.

## Activation thresholds

- Minimum practical improvement theta = 2%; minimum valid pairs n_min = 30;
  stability guard: coefficient of variation of paired rewards <= 0.3.

These values are also surfaced in each run's post-hoc Markdown summary
(`controlled_hypothesis_summary.md`, section "Statistical Analysis Configuration").
