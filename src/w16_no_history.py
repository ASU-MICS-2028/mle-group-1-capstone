"""W16: what does the live model lose without `floods_prev_4w`?

The news labels (Groundsource) end on 3 Feb 2026, so a model scoring weeks after that cannot know whether a region
flooded in the past 4 weeks. Before choosing the live model (decision 0016), score the main model with and without that
feature on each year 2018-2023, each trained on the years before it. The 2024-2025 test years are not touched.

    python src/w16_no_history.py
Writes learnings/tables/w16_no_history.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from calibrate import MAIN  # noqa: E402
from evaluate import score  # noqa: E402
from fairness import NO_HISTORY  # noqa: E402
from models import BASE, make  # noqa: E402

SETS = {"main (with recent floods)": BASE, "live (no recent floods)": NO_HISTORY}


def main():
    df = pd.read_parquet(ROOT / "data" / "processed" / "table.parquet")
    yr = df.week_start.dt.year
    rows = []
    for Y in range(2018, 2024):
        tr, te = df[yr < Y], df[yr == Y]
        for name, cols in SETS.items():
            s = score(te.flood, make("logistic", cols, **MAIN)(tr, te), te.week_start, n_boot=1000 if Y == 2023 else 200)
            rows.append({"features": name, "year": Y, **s})
            print(f"{Y} {name:28s} PR-AUC {s['pr_auc']:.3f}  recall@3 {s['recall_at_3']:.3f}", flush=True)
    out = pd.DataFrame(rows)
    out.round(4).to_csv(ROOT / "learnings" / "tables" / "w16_no_history.csv", index=False)
    print(out.groupby("features")[["pr_auc", "recall_at_3"]].mean().round(3).to_string())


if __name__ == "__main__":
    main()
