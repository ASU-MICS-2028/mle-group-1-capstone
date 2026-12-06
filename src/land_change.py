"""W14: does changing land add predictive value beyond rain?

    python src/land_change.py

Land-change features for week w (all from years before w, decision 0008):
  dw_built_change_1y, dw_trees_change_1y, dw_crops_change_1y  Dynamic World share in year(w)-1 minus year(w)-2
  builtup_growth_5y                                            GHSL built-up share change over the last 5-year epoch (W03)
Dynamic World starts in mid-2015, so a 1-year change first exists for 2017 weeks. Both models (with and without
the change features) are therefore trained and scored on 2017 onwards only, so the comparison is like for like.

Models: the W06 main model (logistic regression, L2, C = 0.001; decision 0010) and W06's best random forest
(trees were the only models land helped in W06). Paired comparison on 2023: same model, same resampled weeks.
Association, not cause: regions that build up also get more news coverage, so a gain may be a reporting effect.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate import rolling_origin, split, without_akosombo  # noqa: E402
from forecast_experiment import paired  # noqa: E402
from models import BASE, make  # noqa: E402

DW = ["built", "trees", "crops"]
CHANGE = [f"dw_{c}_change_1y" for c in DW] + ["builtup_growth_5y"]
START = "2017-01-01"
MODELS = {  # W06 settings (learnings/tables/w06_models.csv)
    "logistic_L2": ("logistic", {"C": 0.001, "l1_ratio": 0.0, "kind": "L2"}),
    "random_forest": ("random_forest", {"min_samples_leaf": 50, "max_features": 0.5}),
}
OUT = ROOT / "learnings" / "tables"


def load() -> pd.DataFrame:
    p = ROOT / "data" / "processed"
    df = pd.read_parquet(p / "table.parquet")
    lc = pd.read_parquet(p / "landcover.parquet").sort_values(["region_id", "year"])
    for c in DW:
        lc[f"dw_{c}_change_1y"] = lc.groupby("region_id")[f"dw_{c}"].diff()
    lc = lc[["region_id", "year", *[f"dw_{c}_change_1y" for c in DW]]]
    # week w gets the change ending in year(w) - 1: never this year's or a later year's land cover
    df = df.assign(year=df.week_start.dt.year - 1).merge(lc, on=["region_id", "year"], how="left", validate="m:1").drop(columns="year")
    df = df[df.week_start >= START].reset_index(drop=True)
    assert df[CHANGE].notna().all().all(), df[CHANGE].isna().sum()
    return df


def check_no_future(df: pd.DataFrame) -> None:
    """The 2017 weeks must carry the 2015 -> 2016 change, which needs no 2017 land cover."""
    lc = pd.read_parquet(ROOT / "data" / "processed" / "landcover.parquet").set_index(["region_id", "year"])
    r = df[df.week_start.dt.year == 2017].iloc[0]
    want = lc.loc[(r.region_id, 2016), "dw_built"] - lc.loc[(r.region_id, 2015), "dw_built"]
    assert np.isclose(r.dw_built_change_1y, want), (r.dw_built_change_1y, want)


def main() -> None:
    df = load()
    check_no_future(df)
    rows, roll = [], []
    for name, (fam, p) in MODELS.items():
        f0, f1 = make(fam, BASE, **p), make(fam, BASE + CHANGE, **p)
        for label, data in [("tune_2023", df), ("tune_2023_without_akosombo", without_akosombo(df))]:
            train, tune, _ = split(data)
            rows.append({"model": name, "eval": label, "train_from": START, **paired(tune.flood, f0(train, tune), f1(train, tune), tune.week_start)})
        for tag, f in [("without", f0), ("with", f1)]:
            r = rolling_origin(f, df, years=range(2019, 2024), n_boot=20)[["year", "pr_auc", "recall_at_3", "base_rate"]]
            roll.append(r.assign(model=name, land_change=tag))
        print(f"  done {name}", flush=True)
    t, r = pd.DataFrame(rows), pd.concat(roll, ignore_index=True)
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "w14_land_change.csv", index=False)
    r.round(4).to_csv(OUT / "w14_land_change_rolling_origin.csv", index=False)
    show = ["model", "eval", "pr_auc_without", "pr_auc_with", "pr_auc_gain", "pr_auc_gain_lo", "pr_auc_gain_hi",
            "recall_at_3_without", "recall_at_3_with", "recall_at_3_gain", "recall_at_3_gain_lo", "recall_at_3_gain_hi"]
    pd.set_option("display.width", 220)
    print(t[show].to_string(index=False))
    print(r.pivot_table(index="year", columns=["model", "land_change"], values="pr_auc").round(3).to_string())
    print(r.groupby(["model", "land_change"]).pr_auc.mean().round(3).to_string())


if __name__ == "__main__":
    main()
