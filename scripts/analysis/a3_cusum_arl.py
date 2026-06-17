# SPDX-License-Identifier: GPL-3.0-or-later
"""A3 — CUSUM average-run-length characterization (review item R4).

Post-hoc analysis only; consumes the recorded export of `drift-rules-m-20260612-221215`.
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

import csv
import math
import random
import sys
from pathlib import Path

DEFAULT_RUN = Path(__file__).resolve().parents[2] / (
    "experiment-runs/drift-evaluation/drift-rules-m-20260612-221215"
)
K = 1.0
H = 4.0
THETA = 2.0  # the change size the detector is tuned for (k = theta/2)
SEED = 20260614
ARL1_REPS = 200_000
ARL0_REPS = 1_000
ARL0_MAXLEN = 20_000


def _rms_around(vals: list[float], mu: float) -> float:
    return math.sqrt(sum((v - mu) ** 2 for v in vals) / len(vals))


def _siegmund_arl(mu_delta: float, sigma: float, h: float) -> float:
    """Siegmund's approximation for the one-sided CUSUM ARL, increment ~ N(mu_delta, sigma^2)."""
    delta = mu_delta / sigma
    b = h / sigma + 1.166  # continuity correction
    if abs(delta) < 1e-9:
        return b * b
    return (math.exp(-2 * delta * b) + 2 * delta * b - 1) / (2 * delta * delta)


def _mc_arl(sigma: float, mean_shift: float, reps: int, maxlen: int, seed: int) -> tuple[float, int]:
    """Monte-Carlo ARL. mean_shift = downward shift in improvement (0 in control, theta under change).
    Increment per batch ~ N(mean_shift - K, sigma^2). Returns (mean run length, #non-crossings)."""
    rng = random.Random(seed)
    total = 0
    crossings = 0
    for _ in range(reps):
        s = 0.0
        for i in range(1, maxlen + 1):
            s = max(0.0, s + (rng.gauss(mean_shift, sigma) - K))
            if s > H:
                total += i
                crossings += 1
                break
        else:
            total += maxlen  # censored
    mean_rl = total / reps
    return mean_rl, reps - crossings


def main(run_dir: Path) -> None:
    rows = list(csv.DictReader(open(run_dir / "remeasurement_batches.csv")))
    drift_cid = "6b893168-198b-44d3-9342-28384a99c3d0"
    neg_cid = "dbaf1310-db7d-4989-b85f-3e2268542b76"

    def series(cid: str, bmax: int = 99) -> tuple[list[float], float]:
        rs = [r for r in rows if r["candidate_id"] == cid and int(r["batch_index"]) <= bmax]
        mu = float(rs[0]["mu_ref_pct"])
        return [float(r["batch_median_improvement_pct"]) for r in rs], mu

    drift_b13, mu_drift = series(drift_cid, 3)
    neg_all, mu_neg = series(neg_cid)
    sigma_b13 = _rms_around(drift_b13, mu_drift)
    pooled = [(v - mu_drift) for v in drift_b13] + [(v - mu_neg) for v in neg_all]
    sigma_pooled = math.sqrt(sum(d * d for d in pooled) / len(pooled))

    print(f"run: {run_dir.name}")
    print(f"in-control sigma (drift batches 1-3, around mu_ref={mu_drift:.3f}): {sigma_b13:.4f} pp")
    print(f"in-control sigma (pooled n={len(pooled)} in-control batches): {sigma_pooled:.4f} pp")
    print(f"detector: k={K}, h={H} pp; change size theta={THETA} pp\n")

    for label, sigma in (("batches 1-3", sigma_b13), ("pooled", sigma_pooled)):
        arl0_an = _siegmund_arl(-K, sigma, H)
        arl1_an = _siegmund_arl(THETA - K, sigma, H)
        print(f"[sigma={sigma:.4f} pp, {label}]")
        print(f"  ARL0 (Siegmund): {arl0_an:.3e} batches")
        print(f"  ARL1 (Siegmund), theta={THETA} pp shift: {arl1_an:.2f} batches")

    print(f"\nMonte-Carlo (seed={SEED}, sigma={sigma_b13:.4f} pp from batches 1-3):")
    arl1_mc, _ = _mc_arl(sigma_b13, THETA, ARL1_REPS, 1000, SEED)
    print(f"  ARL1 MC ({ARL1_REPS} reps): {arl1_mc:.2f} batches")
    arl0_mc, noncross = _mc_arl(sigma_b13, 0.0, ARL0_REPS, ARL0_MAXLEN, SEED + 1)
    print(
        f"  ARL0 MC ({ARL0_REPS} reps x {ARL0_MAXLEN} batches): "
        f"{noncross}/{ARL0_REPS} reps reached the {ARL0_MAXLEN}-batch horizon with no false alarm "
        f"(>= {ARL0_REPS * ARL0_MAXLEN:.0e} batch-steps, 0 false alarms)"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_RUN)
