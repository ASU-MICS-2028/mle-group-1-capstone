"""W06: make the main model's probabilities honest (calibration), then write the dashboard's predictions file.

    python src/calibrate.py               # real table.parquet
    python src/calibrate.py --synthetic   # fake table, to test the code

Why: the main model (decision 0010) uses class_weight="balanced", which adds the same constant to every log-odds
(knowledge/class-weights-calibration-derivation.md). The ranking is fine, but on 2023 its mean probability is 0.40
while the flood rate is 0.11. NADMO will read the dashboard's percentages literally, so they must mean what they say.

Every option is a fit_predict(train, pred) that calibrates using the training years only, so it goes through the
same harness and can run unchanged on the test years later. Options:
    none          balanced weights, raw probabilities
    unweighted    no class weights at all (plain log-loss is honest by construction)
    prior_shift   balanced, then subtract log(w1/w0) from every log-odds (the derivation's analytic fix)
    platt_*       balanced, then a 1-feature logistic regression on the log-odds
    isotonic_*    balanced, then a step-shaped monotone map
The calibrator learns from out-of-sample scores: for each year Y, a model trained on the years before Y scores Y.
`_all` uses every such year from 2018; `_last` uses only the last training year (closest to now, but one year).

Each option is scored on 2020, 2021, 2022 and 2023, each with a model trained only on earlier years.
The 2024-2025 test years are never touched.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit, logit
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate import score  # noqa: E402
from fairness import FLOOR_Q  # noqa: E402  (decision 0012's floor level, 0.90)
from models import BASE, make  # noqa: E402

MAIN = {"C": 0.001, "l1_ratio": 0.0}  # decision 0010: logistic regression, L2, weather + where/when
FIRST_CAL_YEAR = 2018  # the first year with 3 training years before it
EVAL_YEARS = (2020, 2021, 2022, 2023)
EPS = 1e-6
# Decision 0013: Platt on all earlier years. It ties with platt_last on Brier (mean 0.0634 vs 0.0631, 2023 range
# 0.060-0.105), and one-year calibration broke in Prosit 2 (learnings/calibration-data-must-span-all-periods.md).
CHOSEN = "platt_all"
TOP_K = 3  # decision 0012: the top 3 each week, plus the region floor


def year(d):
    return d.week_start.dt.year


def base(weights="balanced", cols=BASE):
    return make("logistic", cols, **MAIN, class_weight=weights)


def out_of_sample(train, years, weights="balanced", cols=BASE):
    """Scores for each year in `years`, each from a model trained on the training years before it."""
    s, y = [], []
    for Y in years:
        before, this = train[year(train) < Y], train[year(train) == Y]
        s.append(base(weights, cols)(before, this))
        y.append(this.flood.to_numpy())
    return np.concatenate(s), np.concatenate(y)


def calibrated(method, window="all", cols=BASE):
    """fit_predict for one calibration option. Uses only the rows in `train`."""
    def fp(train, pred):
        if method == "unweighted":
            return base(None, cols)(train, pred)
        s = base(cols=cols)(train, pred)
        if method == "none":
            return s
        if method == "prior_shift":
            pi = train.flood.mean()
            return expit(logit(np.clip(s, EPS, 1 - EPS)) - np.log((1 - pi) / pi))
        yrs = sorted(set(year(train)))
        cal_years = [Y for Y in yrs if Y >= FIRST_CAL_YEAR] if window == "all" else [yrs[-1]]
        cs, cy = out_of_sample(train, cal_years, cols=cols)
        if method == "platt":
            z = lambda v: logit(np.clip(v, EPS, 1 - EPS)).reshape(-1, 1)  # noqa: E731
            m = LogisticRegression(C=1e6, max_iter=1000).fit(z(cs), cy)
            return m.predict_proba(z(s))[:, 1]
        if method == "isotonic":
            m = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(cs, cy)
            return np.clip(m.predict(s), EPS, 1 - EPS)
        raise ValueError(method)
    return fp


OPTIONS = {
    "none": calibrated("none"),
    "unweighted": calibrated("unweighted"),
    "prior_shift": calibrated("prior_shift"),
    "platt_all": calibrated("platt", "all"),
    "platt_last": calibrated("platt", "last"),
    "isotonic_all": calibrated("isotonic", "all"),
    "isotonic_last": calibrated("isotonic", "last"),
}


def reliability(y, p, bins=8):
    """Equal-count bins of predicted probability: mean predicted vs observed flood rate."""
    d = pd.DataFrame({"y": y, "p": p})
    d["bin"] = pd.qcut(d.p.rank(method="first"), bins, labels=False)
    return d.groupby("bin").agg(mean_p=("p", "mean"), observed=("y", "mean"), n=("y", "size")).reset_index()


def compare(df):
    rows, rel = [], []
    for E in EVAL_YEARS:
        tr, te = df[year(df) < E], df[year(df) == E]
        for name, fp in OPTIONS.items():
            p = fp(tr, te)
            s = score(te.flood, p, te.week_start, n_boot=1000 if E == 2023 else 200)
            rows.append({"option": name, "year": E, "log_loss": log_loss(te.flood, np.clip(p, EPS, 1 - EPS)),
                         "mean_p": p.mean(), **s})
            if E == 2023:
                rel.append(reliability(te.flood.to_numpy(), p).assign(option=name))
            print(f"  {E} {name:14s} brier {s['brier']:.4f}  mean p {p.mean():.3f}  (rate {s['base_rate']:.3f})", flush=True)
    return pd.DataFrame(rows), pd.concat(rel, ignore_index=True)


def predictions(df, option, E=2023):
    """The dashboard's file: every region-week of year E, from a model trained on the years before E.
    Holds the raw and calibrated probability, the alert (decision 0012), the rain behind it, and the region's
    normal rain for that month."""
    tr, te = df[year(df) < E], df[year(df) == E].copy()
    te["p_raw"] = base()(tr, te)
    te["p"] = OPTIONS[option](tr, te)
    te["rank_in_week"] = te.groupby("week_start").p.rank(ascending=False, method="first").astype(int)
    # Alert rule, decision 0012: warn the top 3, plus any region above its own 90th percentile of the raw model's
    # scores on its training years (same rule and scores as src/fairness.py). Platt keeps the order of scores,
    # so comparing raw scores here gives the same alerts as comparing calibrated ones.
    floor = tr.assign(p=base()(tr, tr)).groupby("region_id").p.quantile(FLOOR_Q)
    te["above_floor"] = te.p_raw > te.region_id.map(floor)
    te["alert"] = (te.rank_in_week <= TOP_K) | te.above_floor
    normal =tr.groupby(["region_id", "month"])[["rain_7d_mm", "rain_30d_mm"]].mean().add_suffix("_normal")
    te = te.join(normal, on=["region_id", "month"])
    te["model"], te["calibration"], te["trained_on"] = "logistic L2 C=0.001 (decision 0010)", option, f"2015-{E - 1}"
    keep = ["region_id", "region_name", "week_start", "month", "p", "p_raw", "rank_in_week", "flood",
            "rain_1d_mm", "rain_7d_mm", "rain_30d_mm", "rain_max1d_7d_mm", "soil_moisture", "floods_prev_4w",
            "rain_7d_mm_normal", "rain_30d_mm_normal", "above_floor", "alert", "model", "calibration", "trained_on"]
    return te[keep]


def figure(comp, rel, chosen, tag):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    RED, MAROON, MUTED, GOLD = "#C9482E", "#6E1A30", "#76666B", "#F6BE52"
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
    show = {"none": (MUTED, "balanced, raw"), "unweighted": (GOLD, "unweighted"), "platt_last": (MAROON, "platt_last"),
            chosen: (RED, f"{chosen} (chosen)")}
    top = max(rel.mean_p.max(), rel.observed.max()) * 1.05
    ax[0].plot([0, top], [0, top], ls="--", color=MUTED, lw=0.8)
    for o, (c, lab) in show.items():
        r = rel[rel.option == o]
        ax[0].plot(r.mean_p, r.observed, marker="o", ms=3, color=c, label=lab)
    ax[0].set(xlabel="predicted flood probability (bin mean)", ylabel="observed flood rate", xlim=(0, top), ylim=(0, top))
    ax[0].set_title("Reliability on 2023 (on the dashed line = honest)", loc="left")
    ax[0].legend(fontsize=6, frameon=False)
    m = comp.groupby("option").brier.mean().sort_values()
    ax[1].barh(m.index, m.values, color=[RED if o == chosen else MUTED for o in m.index])
    ax[1].invert_yaxis()
    ax[1].set_xlabel("Brier, mean of 2020-23 (lower = better)")
    ax[1].set_title("Calibration options", loc="left")
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "learnings" / "figures" / f"w06_calibration{tag}.png", dpi=200)


if __name__ == "__main__":
    syn = "--synthetic" in sys.argv
    P = ROOT / "data" / "processed"
    df = pd.read_parquet(P / ("table_synthetic.parquet" if syn else "table.parquet"))
    tag = "_synthetic" if syn else ""
    # self-check: the prior shift moves every log-odds by exactly log(w1/w0)
    s = np.array([0.2, 0.5, 0.8])
    assert np.allclose(logit(s) - logit(expit(logit(s) - np.log(14.6))), np.log(14.6))

    comp, rel = compare(df)
    mean = comp.groupby("option").agg(brier=("brier", "mean"), log_loss=("log_loss", "mean"),
                                      pr_auc=("pr_auc", "mean"), mean_p=("mean_p", "mean"), rate=("base_rate", "mean"))
    chosen = CHOSEN
    out = ROOT / "learnings" / "tables"
    comp.round(4).to_csv(out / f"w06_calibration{tag}.csv", index=False)
    rel.round(4).to_csv(out / f"w06_calibration_reliability_2023{tag}.csv", index=False)
    figure(comp, rel, chosen, tag)
    pred = predictions(df, chosen)
    assert pred.week_start.dt.year.eq(2023).all() and len(pred) == 16 * pred.week_start.nunique()
    pred.to_parquet(P / f"predictions{tag}.parquet", index=False)

    pd.set_option("display.width", 200)
    print(mean.sort_values("brier").round(4).to_string())
    print(comp.pivot(index="option", columns="year", values="mean_p").round(3).to_string())
    print("flood rate by year:", comp.groupby("year").base_rate.first().round(3).to_dict())
    print(f"chosen (decision 0013): {chosen}; lowest mean Brier: {mean.brier.idxmin()}; predictions: {len(pred)} rows -> data/processed/predictions{tag}.parquet")
