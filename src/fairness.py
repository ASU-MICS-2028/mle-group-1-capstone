"""W09: fairness by region, proxy test and one mitigation, for the main model (decision 0010).

    python src/fairness.py              # tune year 2023 (the test years wait for the single W06 test run)

Alert rule (W05): each week, warn the 3 highest-scored regions. "Caught" = a flood region-week that was warned.
1. Per region: flood weeks in 2023, caught, recall (Wilson 95% range), weeks warned.
   Groups: the 8 densest vs the 8 sparsest regions by 2022 population density (W03).
2. Proxy test: the region one-hot and floods_prev_4w carry each region's reporting history (news coverage).
   Retrain without both, so the model sees only rain, soil moisture and month, and compare per-region recall.
3. Mitigation, "region floor": also warn a region when its score is above its own 90th percentile of
   training-year scores, so a region with few reports can still be warned after unusual rain.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate import split  # noqa: E402
from models import BASE, make  # noqa: E402

MAIN = {"C": 0.001, "l1_ratio": 0.0, "kind": "L2"}  # decision 0010
NO_HISTORY = [c for c in BASE if c != "floods_prev_4w"]
FLOOR_Q = 0.90
OUT = ROOT / "learnings" / "tables"


def wilson(k, n, z=1.96):
    """95% Wilson interval for k successes in n trials (stays inside 0-1 for small n)."""
    k, n = np.asarray(k, float), np.asarray(n, float)
    c = (k + z * z / 2) / (n + z * z)
    h = z * np.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return c - h, c + h


def no_region(fp):
    """Same model with every region given one id, so the region one-hot carries nothing."""
    return lambda tr, pr: fp(tr.assign(region_id="GH"), pr.assign(region_id="GH"))


def top_k(d: pd.DataFrame, k: int = 3) -> pd.Series:
    return d.groupby("week_start").p.rank(ascending=False, method="first") <= k


def floor_alerts(d: pd.DataFrame, train_scores: pd.DataFrame) -> pd.Series:
    cut = train_scores.groupby("region_id").p.quantile(FLOOR_Q)
    return top_k(d) | (d.p > d.region_id.map(cut))


def per_region(d: pd.DataFrame, warned: pd.Series, groups: pd.Series, label: str) -> pd.DataFrame:
    d = d.assign(warned=warned.values, caught=(warned & (d.flood == 1)).values)
    g = d.groupby("region_id").agg(flood_weeks=("flood", "sum"), caught=("caught", "sum"), weeks_warned=("warned", "sum"))
    rows = [g, g.groupby(groups).sum().rename(index=lambda x: f"[{x}]"), g.sum().to_frame("[all]").T]
    g = pd.concat(rows)
    ok = g.flood_weeks > 0
    g["recall"] = np.where(ok, g.caught / g.flood_weeks.where(ok, 1), np.nan)
    lo, hi = wilson(g.caught, g.flood_weeks.where(ok, 1))
    g["recall_lo"], g["recall_hi"] = np.where(ok, lo, np.nan), np.where(ok, hi, np.nan)
    g["alerts_per_week"] = g.weeks_warned / d.week_start.nunique()
    return g.reset_index(names="region_id").assign(setting=label)


def main() -> None:
    df = pd.read_parquet(ROOT / "data" / "processed" / "table.parquet")
    dens = pd.read_parquet(ROOT / "data" / "processed" / "static.parquet").query("year == 2022").set_index("region_id").pop_density_per_km2
    groups = pd.Series(np.where(dens >= dens.median(), "denser 8", "sparser 8"), index=dens.index)
    train, tune, _ = split(df)
    main_fp = make("logistic", BASE, **MAIN)
    settings = {"main model, top 3": main_fp, "proxy test: no region, no flood history": no_region(make("logistic", NO_HISTORY, **MAIN))}
    out = []
    for label, fp in settings.items():
        d = tune.assign(p=fp(train, tune))
        out.append(per_region(d, top_k(d), groups, label))
    # mitigation: thresholds from the main model's scores on its own training years
    d = tune.assign(p=main_fp(train, tune))
    tr_scores = train.assign(p=main_fp(train, train))
    out.append(per_region(d, floor_alerts(d, tr_scores), groups, f"mitigation: top 3 + region floor (q{int(FLOOR_Q * 100)})"))
    # same alert budget, no fairness rule: top k with k matched to the floor's alerts per week
    k = int(round(out[-1].query("region_id == '[all]'").alerts_per_week.iloc[0]))
    out.append(per_region(d, top_k(d, k), groups, f"same budget: top {k}"))
    t = pd.concat(out, ignore_index=True)
    t.insert(1, "density_group", t.region_id.map(groups))
    OUT.mkdir(parents=True, exist_ok=True)
    t.round(4).to_csv(OUT / "w09_fairness_2023.csv", index=False)
    pd.set_option("display.width", 200)
    show = t[t.region_id.str.startswith("[")][["setting", "region_id", "flood_weeks", "caught", "recall", "recall_lo", "recall_hi", "alerts_per_week"]]
    print(show.round(3).to_string(index=False))
    print(t.pivot_table(index="region_id", columns="setting", values="recall").round(2).to_string())


if __name__ == "__main__":
    main()
