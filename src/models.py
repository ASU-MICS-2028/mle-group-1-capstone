"""W06: four model families, each with and without the land features, through the W05 harness (decision 0004).

    python src/models.py               # real table.parquet
    python src/models.py --synthetic   # fake table, to test the code (never report these numbers)

Steps:
1. Grid: every setting of every family, trained on 2015-2022 and scored on 2023 (the tune year).
2. For each family and feature set, keep the setting with the best 2023 PR-AUC.
3. Score the kept settings again: 2023 without the Akosombo weeks, rolling origin 2018-2023, leave one region out.
4. Land gain: the same model with and without land, on the same bootstrap resamples of 2023.

The 2024-2025 test years are never touched: every call goes through `guard`, which fails if a test week appears.
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from baselines import MODELS as BASELINES  # noqa: E402
from evaluate import TEST_START, evaluate, leave_one_region_out, rolling_origin, split, without_akosombo  # noqa: E402
from forecast_experiment import paired  # noqa: E402

SEED = 553
RAIN = ["rain_1d_mm", "rain_3d_mm", "rain_7d_mm", "rain_14d_mm", "rain_30d_mm", "rain_max1d_7d_mm"]
BASE = RAIN + ["soil_moisture", "month", "floods_prev_4w"]  # plus region one-hot, added in `matrices`
LAND = ["elev_mean_m", "slope_mean_deg", "surface_water_share", "river_density_km_per_km2",
        "builtup_share", "builtup_growth_5y", "pop_density_per_km2"]
SKEWED = set(RAIN) | {"pop_density_per_km2"}  # long right tail: log1p before scaling (linear models only)
NEVER = {"flood", "n_events", "week_start", "region_name", "year"}  # the answer, or encodes the period

# Small grids. Each family is tuned by its 2023 PR-AUC only.
GRID = {
    "logistic": [{"C": 1e4, "l1_ratio": 0.0, "kind": "plain"}]
                + [{"C": c, "l1_ratio": r, "kind": k} for r, k in [(0.0, "L2"), (1.0, "L1")] for c in (0.001, 0.003, 0.01, 0.1, 1.0)],
    "random_forest": [{"min_samples_leaf": l, "max_features": f} for l in (5, 20, 50) for f in ("sqrt", 0.5)],
    "lightgbm": [{"num_leaves": nl, "n_estimators": n, "min_child_samples": mc}
                 for nl in (7, 15) for n in (100, 300) for mc in (20, 50)],
    "svm": [{"C": c} for c in (0.1, 1.0, 10.0)],
}
LINEAR = {"logistic", "svm"}


def matrices(train, pred, cols, linear):
    """Feature matrices. Region is one-hot for every model. Linear models also get month one-hot, log1p on skewed
    columns, and standard scaling fitted on the training rows only."""
    def X(d):
        x = d[cols].astype(float)
        if linear:
            sk = [c for c in x if c in SKEWED]
            x = x.assign(**{c: np.log1p(x[c]) for c in sk})
            x = x.drop(columns="month").join(pd.get_dummies(d.month, prefix="m", dtype=float))
        return x.join(pd.get_dummies(d.region_id, prefix="r", dtype=float))
    a = X(train)
    b = X(pred).reindex(columns=a.columns, fill_value=0.0)  # a region unseen in training gets all zeros
    if linear:
        s = StandardScaler().fit(a)
        return s.transform(a), s.transform(b)
    return a.to_numpy(), b.to_numpy()


def make(family, cols, **p):
    """Return fit_predict(train, pred) -> flood probabilities, in the harness's shape."""
    p = {k: v for k, v in p.items() if k != "kind"}
    cw = p.pop("class_weight", "balanced")  # None = unweighted (used by src/calibrate.py)

    def fp(train, pred):
        guard(train, pred)
        train = train.sort_values("week_start", kind="stable")  # the SVM's calibration folds must run forward in time
        Xt, Xp = matrices(train, pred, cols, family in LINEAR)
        y = train.flood.to_numpy()
        if family == "logistic":
            solver = "liblinear" if p["l1_ratio"] > 0 else "lbfgs"  # liblinear converges on L1 where saga stalls
            m = LogisticRegression(**p, solver=solver, class_weight=cw, max_iter=5000, random_state=SEED)
        elif family == "random_forest":
            m = RandomForestClassifier(n_estimators=300, **p, class_weight=cw, random_state=SEED, n_jobs=-1)
        elif family == "lightgbm":
            m = LGBMClassifier(**p, learning_rate=0.05, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                               class_weight=cw, random_state=SEED, deterministic=True, force_row_wise=True,
                               n_jobs=4, verbose=-1)
        elif family == "svm":
            # An SVM gives a distance, not a probability. Platt scaling (a 1-feature logistic regression on that
            # distance) turns it into one. Each SVM is fitted on earlier weeks and calibrated on the weeks after.
            m = CalibratedClassifierCV(SVC(kernel="rbf", C=p["C"], gamma="scale", class_weight=cw),
                                       method="sigmoid", cv=TimeSeriesSplit(n_splits=3), ensemble=True)
        return m.fit(Xt, y).predict_proba(Xp)[:, 1]
    return fp


def guard(train, pred):
    """Fail loudly if a test week or a forbidden column could reach a model."""
    assert train.week_start.max() < pd.Timestamp(TEST_START) and pred.week_start.max() < pd.Timestamp(TEST_START)


def feature_sets(df):
    land = [c for c in LAND if c in df]
    if len(land) < len(LAND):
        print(f"warning: land columns missing from the table: {sorted(set(LAND) - set(land))}")
    sets = {"weather": BASE, "weather+land": BASE + land}
    for cols in sets.values():
        assert not NEVER & set(cols)
    return sets


def mean_p(fp, df):
    train, tune, _ = split(df)
    return float(np.mean(fp(train, tune)))


def run(df, tag):
    sets = feature_sets(df)
    t0 = time.time()

    # 1. Grid on 2023
    grid = []
    for fam, settings in GRID.items():
        for fs, cols in sets.items():
            for p in settings:
                r = evaluate(make(fam, cols, **p), df)
                grid.append({"model": fam, "features": fs, "params": str(p), **r})
                print(f"  {time.time() - t0:5.0f}s {fam:13s} {fs:12s} {p}  PR-AUC {r['pr_auc']:.3f}", flush=True)
    grid = pd.DataFrame(grid)

    # 2. Keep the best setting per family and feature set
    best = grid.loc[grid.groupby(["model", "features"]).pr_auc.idxmax()]

    # 3. Score the kept settings more ways, next to the three baselines
    rows, roll = [], []
    for name, fp in BASELINES.items():
        rows.append({"model": name, "features": "baseline", "params": "", "eval": "tune_2023", **evaluate(fp, df)})
        rows.append({"model": name, "features": "baseline", "params": "", "eval": "tune_2023_without_akosombo",
                     **evaluate(fp, without_akosombo(df))})
        rows.append({"model": name, "features": "baseline", "params": "", "eval": "leave_one_region_out_2015_2023",
                     **leave_one_region_out(fp, df, n_boot=200)})
    for _, b in best.iterrows():
        p = eval(b.params)  # noqa: S307 (our own dict literal, written above)
        fp = make(b.model, sets[b.features], **p)
        key = {"model": b.model, "features": b.features, "params": b.params}
        rows.append({**key, "eval": "tune_2023", **b.drop(["model", "features", "params"]).to_dict(),
                     "mean_p": mean_p(fp, df)})
        rows.append({**key, "eval": "tune_2023_without_akosombo", **evaluate(fp, without_akosombo(df))})
        rows.append({**key, "eval": "leave_one_region_out_2015_2023", **leave_one_region_out(fp, df, n_boot=200)})
        roll.append(rolling_origin(fp, df).assign(**key))
        print(f"  {time.time() - t0:5.0f}s scored {b.model} {b.features} more ways", flush=True)
    models, roll = pd.DataFrame(rows), pd.concat(roll, ignore_index=True)

    # 4. Land gain on 2023: same model, same resampled weeks, with minus without
    train, tune, _ = split(df)
    gain = []
    for fam in GRID:
        f0 = make(fam, sets["weather"], **eval(best.query("model == @fam and features == 'weather'").params.iloc[0]))
        f1 = make(fam, sets["weather+land"], **eval(best.query("model == @fam and features == 'weather+land'").params.iloc[0]))
        gain.append({"model": fam, "eval": "tune_2023", **paired(tune.flood, f0(train, tune), f1(train, tune), tune.week_start)})
    gain = pd.DataFrame(gain).rename(columns=lambda c: c.replace("_without", "_weather").replace("_with", "_weather_land"))

    out = ROOT / "learnings" / "tables"
    out.mkdir(parents=True, exist_ok=True)
    grid.round(4).to_csv(out / f"w06_models_grid{tag}.csv", index=False)
    models.round(4).to_csv(out / f"w06_models{tag}.csv", index=False)
    roll.round(4).to_csv(out / f"w06_models_rolling_origin{tag}.csv", index=False)
    gain.round(4).to_csv(out / f"w06_land_gain{tag}.csv", index=False)
    figure(models, roll, tag)
    return grid, models, roll, gain


def figure(models, roll, tag):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    RED, MAROON, MUTED, GOLD = "#C9482E", "#6E1A30", "#76666B", "#F6BE52"
    t = models[models["eval"] == "tune_2023"].copy()
    t["label"] = t.model + np.where(t.features == "baseline", " (baseline)", np.where(t.features == "weather", "", " + land"))
    t = t.sort_values("pr_auc")
    colour = t.features.map({"baseline": MUTED, "weather": GOLD, "weather+land": RED})
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.6), gridspec_kw={"width_ratios": [1.1, 1]})
    y = np.arange(len(t))
    ax[0].barh(y, t.pr_auc, color=colour)
    ax[0].errorbar(t.pr_auc, y, xerr=[t.pr_auc - t.pr_auc_lo, t.pr_auc_hi - t.pr_auc], fmt="none", ecolor=MAROON, lw=0.8)
    ax[0].axvline(t.base_rate.iloc[0], ls="--", color=MUTED, lw=0.8)
    ax[0].text(t.base_rate.iloc[0], len(t) - 0.4, " chance", color=MUTED, fontsize=7)
    ax[0].set_yticks(y, t.label, fontsize=7)
    ax[0].set_xlabel("PR-AUC on 2023, 95% week-bootstrap range")
    ax[0].set_title("Tune year 2023 (gold: weather, red: + land)", loc="left")
    hue = {"logistic": RED, "lightgbm": GOLD, "random_forest": MAROON, "svm": "#4F7CAC"}
    for (m, fs), g in roll.groupby(["model", "features"]):
        ax[1].plot(g.year, g.pr_auc, color=hue[m], marker="o", ms=2.5, lw=1.2 if fs == "weather" else 0.8,
                   ls="-" if fs == "weather" else ":", label=m + ("" if fs == "weather" else " + land"))
    base = roll.groupby("year").base_rate.first()
    ax[1].plot(base.index, base, ls="--", color=MUTED, lw=0.8, label="chance")
    ax[1].set_title("Each year, trained on earlier years", loc="left")
    ax[1].set_xlabel("year scored")
    ax[1].set_ylabel("PR-AUC")
    ax[1].legend(fontsize=5.5, frameon=False, ncol=2, loc="upper left")
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    f = ROOT / "learnings" / "figures" / f"w06_models_2023{tag}.png"
    f.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(f, dpi=200)


if __name__ == "__main__":
    syn = "--synthetic" in sys.argv
    df = pd.read_parquet(ROOT / "data" / "processed" / ("table_synthetic.parquet" if syn else "table.parquet"))
    tag = "_synthetic" if syn else ""
    # self-check: the guard must stop a test week from reaching a model
    try:
        make("logistic", BASE, **GRID["logistic"][0])(df, df)
        raise SystemExit("guard failed: test weeks reached a model")
    except AssertionError:
        pass
    grid, models, roll, gain = run(df, tag)
    show = ["model", "features", "eval", "pr_auc", "pr_auc_lo", "pr_auc_hi", "roc_auc", "recall_at_3", "brier", "mean_p"]
    pd.set_option("display.width", 200)
    print(models[models["eval"] == "tune_2023"].reindex(columns=show).round(3).to_string(index=False))
    print(models[models["eval"] != "tune_2023"].reindex(columns=show[:8]).round(3).to_string(index=False))
    print(roll.pivot_table(index="year", columns=["model", "features"], values="pr_auc").round(3).to_string())
    print(gain.filter(regex="model|pr_auc|recall").round(3).to_string(index=False))
