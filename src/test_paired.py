"""W06: after the single test run, compare the frozen main model with each baseline on the same resampled test weeks.
Reads the saved test predictions (data/processed/predictions_test.parquet); refits only the baselines, on 2015-2023.

    python src/test_paired.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from baselines import MODELS as BASELINES  # noqa: E402
from forecast_experiment import paired  # noqa: E402

df = pd.read_parquet(ROOT / "data" / "processed" / "table.parquet")
train, test = df[df.week_start.dt.year <= 2023], df[df.week_start.dt.year >= 2024]
pred = pd.read_parquet(ROOT / "data" / "processed" / "predictions_test.parquet")
test = test.merge(pred[["region_id", "week_start", "p"]], on=["region_id", "week_start"], validate="1:1")
rows = [{"baseline": name, **paired(test.flood, fp(train, test[df.columns]), test.p, test.week_start)}
        for name, fp in BASELINES.items()]
out = pd.DataFrame(rows)
out.to_csv(ROOT / "learnings" / "tables" / "w06_test_paired.csv", index=False)
cal = test.assign(year=test.week_start.dt.year).groupby("year").agg(mean_p=("p", "mean"), flood_rate=("flood", "mean"))
print(out[["baseline", "pr_auc_without", "pr_auc_with", "pr_auc_gain", "pr_auc_gain_lo", "pr_auc_gain_hi",
           "recall_at_3_gain", "recall_at_3_gain_lo", "recall_at_3_gain_hi"]].to_string(index=False))
print(cal.round(3).to_string())
