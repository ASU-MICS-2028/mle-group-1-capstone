"""W06: the single test run on 2024-2025 (decision 0004). Frozen before running (decision 0014):
model = logistic L2 C=0.001 on weather + where/when (0010), Platt on every earlier year (0013),
alerts = top 3 + region floor at the 90th percentile (0012). Trained on 2015-2023, never refitted on test weeks.

    python src/final_test.py
    python src/final_test.py --synthetic   # dry run on the fake table first
    python src/final_test.py --verify      # after the run: rebuild the same results and predictions, fail if anything differs

It refuses a fresh run if its result file already exists: the test set is used once. --verify reruns the identical
frozen setup to rebuild the dashboard's file and confirm the saved numbers; it changes nothing that was decided. Writes
- learnings/tables/w06_test_2024_2025.csv       main model and baselines, PR-AUC / recall@3 / Brier with 95% ranges
- learnings/tables/w06_test_alerts.csv          the frozen alert rule (and top 3) on the test years, overall and by year
- learnings/tables/w09_fairness_test.csv        per-region and denser/sparser recall on the test years
- data/processed/predictions_test.parquet       the dashboard's file for 2024-2025
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import models  # noqa: E402

# The one place the test guard is lifted. Every other script keeps it.
models.guard = lambda train, pred: None

from baselines import MODELS as BASELINES  # noqa: E402
from calibrate import CHOSEN, OPTIONS, TOP_K, base  # noqa: E402
from evaluate import score  # noqa: E402
from fairness import FLOOR_Q, per_region, top_k  # noqa: E402

VERIFY = "--verify" in sys.argv
SYN = "--synthetic" in sys.argv  # dry run on the fake table; writes *_synthetic files, never reported
TAG = "_synthetic" if SYN else ""
OUT = ROOT / "learnings" / "tables"
RESULT = OUT / f"w06_test_2024_2025{TAG}.csv"
ALT_RULE = dict(assign="intersects", dates="start", max_area=500)  # decision 0007's robustness check


def year(d):
    return d.week_start.dt.year


def with_labels(df, lab):
    """The table with another label rule: swap flood and recompute floods_prev_4w the way build_table.py does."""
    d = df.drop(columns=["flood", "n_events", "floods_prev_4w"], errors="ignore").merge(
        lab[["region_id", "week_start", "flood", "n_events"]], on=["region_id", "week_start"], how="left")
    d = d.sort_values(["region_id", "week_start"])
    d["floods_prev_4w"] = d.groupby("region_id").flood.transform(lambda s: s.shift(1).rolling(4, min_periods=1).sum()).fillna(0)
    return d.reset_index(drop=True)


def alert_summary(d, warned, label):
    y, w = d.flood.astype(bool).to_numpy(), np.asarray(warned, bool)
    return {"rule": label, "flood_weeks": int(y.sum()), "caught": int((y & w).sum()), "recall": (y & w).sum() / max(y.sum(), 1),
            "warnings_per_week": w.sum() / d.week_start.nunique(), "precision": (y & w).sum() / max(w.sum(), 1)}


def main():
    if RESULT.exists() and not VERIFY:
        raise SystemExit(f"{RESULT.name} exists: the test set has been used. Read the saved results instead.")
    df = pd.read_parquet(ROOT / "data" / "processed" / f"table{TAG}.parquet")
    train, test = df[year(df) <= 2023], df[year(df) >= 2024].copy()
    assert set(year(test)) == {2024, 2025} and year(train).max() == 2023

    # main model, calibrated, and its raw scores for the floor
    test["p"] = OPTIONS[CHOSEN](train, test)
    test["p_raw"] = base()(train, test)
    floor = train.assign(p=base()(train, train)).groupby("region_id").p.quantile(FLOOR_Q)
    test["rank_in_week"] = test.groupby("week_start").p.rank(ascending=False, method="first").astype(int)
    test["above_floor"] = test.p_raw > test.region_id.map(floor)
    test["alert"] = (test.rank_in_week <= TOP_K) | test.above_floor

    # 1. scores: main model and baselines, both years together and each year
    rows = []
    preds = {"main model (calibrated)": test.p.to_numpy()}
    preds.update({name: np.asarray(fp(train, test[df.columns])) for name, fp in BASELINES.items()})
    for name, p in preds.items():
        for label, m in [("2024-2025", np.ones(len(test), bool)), ("2024", year(test).eq(2024).to_numpy()),
                         ("2025", year(test).eq(2025).to_numpy())]:
            t = test[m]
            rows.append({"model": name, "labels": "centroid, start week (0007)", "years": label,
                         **score(t.flood, p[m], t.week_start)})
    # robustness: the same frozen setup on the intersects + drop > 500 km2 labels
    if not SYN:
        from labels import ghana_events, labels
        alt = with_labels(df, labels(ghana_events(), **ALT_RULE))
        atr, ate = alt[year(alt) <= 2023], alt[year(alt) >= 2024]
        rows.append({"model": "main model (calibrated)", "labels": "intersects, drop > 500 km2", "years": "2024-2025",
                     **score(ate.flood, OPTIONS[CHOSEN](atr, ate), ate.week_start)})
    res = pd.DataFrame(rows)

    # 2. the frozen alert rule
    al = []
    for label, m in [("2024-2025", slice(None)), ("2024", year(test) == 2024), ("2025", year(test) == 2025)]:
        t = test[m]
        al.append({"years": label, **alert_summary(t, t.alert, "top 3 + region floor (0012)")})
        al.append({"years": label, **alert_summary(t, top_k(t, TOP_K), "top 3")})
    al = pd.DataFrame(al)

    # 3. fairness on the test years (same groups as W09)
    dens = pd.read_parquet(ROOT / "data" / "processed" / "static.parquet").query("year == 2022").set_index("region_id").pop_density_per_km2
    groups = pd.Series(np.where(dens >= dens.median(), "denser 8", "sparser 8"), index=dens.index)
    fair = pd.concat([per_region(test, top_k(test, TOP_K), groups, "main model, top 3"),
                      per_region(test, test.alert, groups, "top 3 + region floor (0012)")], ignore_index=True)
    fair.insert(1, "density_group", fair.region_id.map(groups))

    # 4. the dashboard's file
    normal = train.groupby(["region_id", "month"])[["rain_7d_mm", "rain_30d_mm"]].mean().add_suffix("_normal")
    pred = test.join(normal, on=["region_id", "month"]).assign(
        model="logistic L2 C=0.001 (decision 0010)", calibration=CHOSEN, trained_on="2015-2023")
    keep = ["region_id", "region_name", "week_start", "month", "p", "p_raw", "rank_in_week", "flood",
            "rain_1d_mm", "rain_7d_mm", "rain_30d_mm", "rain_max1d_7d_mm", "soil_moisture", "floods_prev_4w",
            "rain_7d_mm_normal", "rain_30d_mm_normal", "above_floor", "alert", "model", "calibration", "trained_on"]
    pred[keep].to_parquet(ROOT / "data" / "processed" / f"predictions_test{TAG}.parquet", index=False)

    if VERIFY:
        saved = pd.read_csv(RESULT)
        same = np.allclose(saved.select_dtypes("number"), res.round(4).select_dtypes("number"), equal_nan=True, atol=1e-4)
        print("verify:", "results match the saved test run" if same else "MISMATCH with the saved test run")
        if not same:
            raise SystemExit(1)
        return
    al.round(4).to_csv(OUT / f"w06_test_alerts{TAG}.csv", index=False)
    fair.round(4).to_csv(OUT / f"w09_fairness_test{TAG}.csv", index=False)
    res.round(4).to_csv(RESULT, index=False)  # written last: its existence marks the test as used

    pd.set_option("display.width", 220)
    cols = ["model", "labels", "years", "pr_auc", "pr_auc_lo", "pr_auc_hi", "recall_at_3", "brier", "base_rate", "positives"]
    print(res[[c for c in cols if c in res]].round(3).to_string(index=False))
    print(al.round(3).to_string(index=False))
    print(fair[fair.region_id.str.startswith("[")].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
