# SPDX-License-Identifier: GPL-3.0-or-later
"""A3 — CUSUM average-run-length characterization (review item R4).

Read the drift export and identify the tracked candidates from the run manifest.
No database run. Randomness is confined to the confirmatory Monte-Carlo and is seeded.

The one-sided downward CUSUM (manuscript §2.7) is
    S_0 = 0,  S_i = max(0, S_{i-1} + (mu_ref - x_i - k)),  signal when S_i > h,
with k = 1.0, h = 4.0 (percentage-point units), x_i the per-batch median signed improvement.

We estimate the in-control noise sigma from the pre-drift batches, then characterize:
  ARL0 = mean batches to a false alarm in control (x_i ~ N(mu_ref, sigma^2)),
  ARL1 = mean detection delay under a theta = 2 pp downward shift (x_i ~ N(mu_ref - 2, sigma^2)).

Both are reported via Siegmund's analytic CUSUM-ARL approximation and corroborated by Monte-Carlo.

Usage: python a3_cusum_arl.py [RUN_DIR]
"""

from __future__ import annotations

import json
import math
import random

from recorded_run import PROFILE, RunPath, open_run, read_rows

PARAMS = PROFILE["analysis"]
SEED = PARAMS["cusum_seed"]
ARL1_REPS = PARAMS["arl1_reps"]
ARL0_REPS = PARAMS["arl0_reps"]
ARL0_MAXLEN = PARAMS["arl0_max_length"]


def _rms_around(vals: list[float], mu: float) -> float:
    return math.sqrt(sum((v - mu) ** 2 for v in vals) / len(vals))


def _siegmund_arl(mu_delta: float, sigma: float, h: float) -> float:
    """Siegmund's approximation for the one-sided CUSUM ARL, increment ~ N(mu_delta, sigma^2)."""
    delta = mu_delta / sigma
    b = h / sigma + 1.166  # continuity correction
    if abs(delta) < 1e-9:
        return b * b
    return (math.exp(-2 * delta * b) + 2 * delta * b - 1) / (2 * delta * delta)


def _mc_arl(
    sigma: float,
    mean_shift: float,
    reps: int,
    maxlen: int,
    seed: int,
    k: float,
    h: float,
) -> tuple[float, int]:
    """Monte-Carlo ARL. mean_shift = downward shift in improvement (0 in control, theta under change).
    Increment per batch ~ N(mean_shift - K, sigma^2). Returns (mean run length, #non-crossings)."""
    rng = random.Random(seed)
    total = 0
    crossings = 0
    for _ in range(reps):
        s = 0.0
        for i in range(1, maxlen + 1):
            s = max(0.0, s + (rng.gauss(mean_shift, sigma) - k))
            if s > h:
                total += i
                crossings += 1
                break
        else:
            total += maxlen  # censored
    mean_rl = total / reps
    return mean_rl, reps - crossings


def main(run_dir: RunPath) -> None:
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8-sig"))
    k = float(manifest["monitoring_k_pct"])
    h = float(manifest["monitoring_h_pct"])
    theta = 2 * k
    cutoff = int(manifest["drift_after_batch"])
    rows = read_rows(run_dir, "remeasurement_batches.csv")
    cases = read_rows(run_dir, "workload_case_results.csv")

    def series(query: str, bmax: int | None = None) -> tuple[list[float], float]:
        ids = {
            r["candidate_id"]
            for r in cases
            if r["query_file"] == query and r["candidate_id"]
        }
        if len(ids) != 1:
            raise ValueError(f"Expected a single monitored candidate for {query}")
        rs = [
            r
            for r in rows
            if r["candidate_id"] in ids
            and (bmax is None or int(r["batch_index"]) <= bmax)
        ]
        if not rs:
            raise ValueError(f"No monitoring batches for {query}")
        mu = float(rs[0]["mu_ref_pct"])
        return [float(r["batch_median_improvement_pct"]) for r in rs], mu

    drift_pre, mu_drift = series(manifest["drift_query_file"], cutoff)
    neg_all, mu_neg = series(manifest["negative_control_query_file"])
    sigma_pre = _rms_around(drift_pre, mu_drift)
    pooled = [(v - mu_drift) for v in drift_pre] + [(v - mu_neg) for v in neg_all]
    sigma_pooled = math.sqrt(sum(d * d for d in pooled) / len(pooled))

    print(f"run: {run_dir.name.removesuffix('-raw-run-data.zip')}")
    print(
        f"in-control sigma (drift batches 1-{cutoff}, around mu_ref={mu_drift:.3f}): {sigma_pre:.4f} pp"
    )
    print(
        f"in-control sigma (pooled n={len(pooled)} in-control batches): {sigma_pooled:.4f} pp"
    )
    print(f"detector: k={k}, h={h} pp; change size theta={theta} pp\n")

    for label, sigma in ((f"batches 1-{cutoff}", sigma_pre), ("pooled", sigma_pooled)):
        arl0_an = _siegmund_arl(-k, sigma, h)
        arl1_an = _siegmund_arl(theta - k, sigma, h)
        print(f"[sigma={sigma:.4f} pp, {label}]")
        print(f"  ARL0 (Siegmund): {arl0_an:.3e} batches")
        print(f"  ARL1 (Siegmund), theta={theta} pp shift: {arl1_an:.2f} batches")

    print(
        f"\nMonte-Carlo (seed={SEED}, sigma={sigma_pre:.4f} pp from batches 1-{cutoff}):"
    )
    arl1_mc, _ = _mc_arl(
        sigma_pre, theta, ARL1_REPS, PARAMS["arl1_max_length"], SEED, k, h
    )
    print(f"  ARL1 MC ({ARL1_REPS} reps): {arl1_mc:.2f} batches")
    arl0_mc, noncross = _mc_arl(sigma_pre, 0.0, ARL0_REPS, ARL0_MAXLEN, SEED + 1, k, h)
    print(
        f"  ARL0 MC ({ARL0_REPS} reps x {ARL0_MAXLEN} batches): "
        f"{noncross}/{ARL0_REPS} reps reached the {ARL0_MAXLEN}-batch horizon with no false alarm "
        + (
            f"(>= {ARL0_REPS * ARL0_MAXLEN:.0e} batch-steps, 0 false alarms)"
            if noncross == ARL0_REPS
            else f"({ARL0_REPS - noncross} false alarms)"
        )
    )


if __name__ == "__main__":
    with open_run("drift") as run:
        main(run)
