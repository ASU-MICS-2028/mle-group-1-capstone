"""W10: an uncertainty band for the dashboard. How much would each region's risk move if we had trained the frozen
model (decisions 0010, 0013, 0014) on a slightly different sample of the same training years?

    python src/uncertainty.py               # after python src/final_test.py --verify
    python src/uncertainty.py --synthetic   # fake table

Method: resample the 2015-2023 training WEEKS with replacement (all 16 regions of a week move together, as in the
week bootstrap of src/evaluate.py), refit the model and its Platt calibration, and predict 2024-2025 again. The band
is the 5th-95th percentile of those predictions (a 90% range). It shows how sure we are of the number, not the chance
of a flood: it says nothing new about the outcome and uses no 2024-2025 labels.

Nothing decided changes: the dashboard's risk and alerts stay the frozen run's (predictions_test.parquet).
Writes data/processed/predictions_test_band.parquet (region_id, week_start, p_lo, p_hi).
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import models  # noqa: E402


def train_only(train, pred):
    """Like models.guard, but predicting the test weeks is allowed here: training must still end before 2024."""
    assert train.week_start.max() < pd.Timestamp(models.TEST_START)


models.guard = train_only
from calibrate import CHOSEN, OPTIONS  # noqa: E402

B = 200
SEED = 553
SYN = "--synthetic" in sys.argv
TAG = "_synthetic" if SYN else ""
P = ROOT / "data" / "processed"


def main():
    df = pd.read_parquet(P / f"table{TAG}.parquet")
    yr = df.week_start.dt.year
    train, test = df[yr <= 2023], df[yr >= 2024].reset_index(drop=True)
    fp = OPTIONS[CHOSEN]
    p0 = fp(train, test)  # same as the frozen run; checked below

    weeks = train.week_start.unique()
    by_week = {w: g for w, g in train.groupby("week_start")}
    rng = np.random.default_rng(SEED)
    draws, t0 = np.empty((B, len(test))), time.time()
    for b in range(B):
        pick = rng.choice(weeks, size=len(weeks), replace=True)
        draws[b] = fp(pd.concat([by_week[w] for w in pick], ignore_index=True), test)
        if b % 50 == 49:
            print(f"  {b + 1}/{B} refits ({time.time() - t0:.0f} s)", flush=True)
    lo, hi = np.percentile(draws, [5, 95], axis=0)

    frozen = pd.read_parquet(P / f"predictions_test{TAG}.parquet")
    m = test[["region_id", "week_start"]].assign(p0=p0).merge(frozen[["region_id", "week_start", "p"]], validate="1:1")
    assert np.allclose(m.p0, m.p, atol=1e-9), "the refit without resampling must reproduce the frozen predictions"
    band = test[["region_id", "week_start"]].assign(p_lo=np.minimum(lo, p0), p_hi=np.maximum(hi, p0))
    band.to_parquet(P / f"predictions_test_band{TAG}.parquet", index=False)

    w = (band.p_hi - band.p_lo)
    print(f"90% band width: median {w.median():.3f}, 90th percentile {w.quantile(0.9):.3f}; "
          f"share of rows where the frozen value sat outside the bootstrap range: "
          f"{((p0 < lo) | (p0 > hi)).mean():.3f}")


if __name__ == "__main__":
    main()
