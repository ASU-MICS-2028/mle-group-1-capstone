"""After the single test run: which 2024-25 flood weeks did the frozen alert rule (decision 0014) miss, and why?
Analysis of errors only. Nothing here changes the model, the rule or a reported test number.

    python src/test_misses.py      # reads data/processed/predictions_test.parquet (rebuild: python src/final_test.py --verify)
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "learnings" / "tables" / "w06_test_misses.csv"


def kind(r) -> str:
    """Why a flood week was missed, from what the model could see."""
    if r.rain_7d_mm <= r.rain_7d_mm_normal:
        return "dry for the month: rain no higher than normal"
    if r.rank_in_week <= 6:
        return "wet, ranked 4th-6th: just outside the top 3"
    return "wet, ranked 7th or lower"


def main() -> None:
    d = pd.read_parquet(ROOT / "data" / "processed" / "predictions_test.parquet")
    dens = pd.read_parquet(ROOT / "data" / "processed" / "static.parquet").query("year == 2022").set_index("region_id").pop_density_per_km2
    d["density_group"] = d.region_id.map(pd.Series(np.where(dens >= dens.median(), "denser 8", "sparser 8"), index=dens.index))
    f = d[d.flood == 1].copy()
    f["outcome"] = np.where(f.alert, "caught", "missed")
    f["miss_kind"] = np.where(f.alert, "", f.apply(kind, axis=1))
    f["rain_7d_vs_normal_mm"] = f.rain_7d_mm - f.rain_7d_mm_normal

    rows = []
    for cut, key in [("region", "region_name"), ("density group", "density_group"), ("month", "month"),
                     ("year", f.week_start.dt.year), ("why missed", "miss_kind")]:
        g = f[f.outcome == "missed"] if cut == "why missed" else f
        t = g.groupby(key).agg(flood_weeks=("flood", "size"), missed=("outcome", lambda s: (s == "missed").sum()))
        rows.append(t.reset_index(names="group").assign(cut=cut))
    out = pd.concat(rows)[["cut", "group", "flood_weeks", "missed"]]
    out["share_missed"] = (out.missed / out.flood_weeks).round(3)
    # caught vs missed: what the model saw
    seen = f.groupby("outcome").agg(n=("flood", "size"), median_p=("p", "median"), median_rank=("rank_in_week", "median"),
                                    median_rain_7d_vs_normal_mm=("rain_7d_vs_normal_mm", "median"),
                                    share_flood_in_last_4w=("floods_prev_4w", lambda s: (s > 0).mean())).round(3)
    out = pd.concat([out, seen.reset_index(names="group").assign(cut="caught vs missed")], ignore_index=True)
    out.to_csv(OUT, index=False)

    assert (f.outcome == "missed").sum() == 111 - 68, "should match the 68/111 caught in w09_fairness_test.csv"
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
