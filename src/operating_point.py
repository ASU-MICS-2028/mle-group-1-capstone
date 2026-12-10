"""W06: choose the operating point and run the diagnostics, on 2023 only (the tune year). Run before the test.

    python src/operating_point.py

1. Operating point: the calibrated main model (decisions 0010, 0013) under five alert rules: top 3, top 3 + region
   floor (decision 0012), and a probability threshold t* = 1 / (1 + r) for cost ratios r = C_FN / C_FP of 5, 10, 20.
   Each rule gets warnings per week, recall, precision, and its cost per week for each r (in units of one false alarm).
2. Diagnostics: the main model's coefficients, alert recall by month, and the PR curve against the baselines.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from baselines import MODELS as BASELINES  # noqa: E402
from calibrate import MAIN, OPTIONS, CHOSEN, TOP_K, base  # noqa: E402
from evaluate import split  # noqa: E402
from fairness import FLOOR_Q  # noqa: E402
from models import BASE, SEED, matrices  # noqa: E402

RATIOS = (5, 10, 20)
OUT, FIG = ROOT / "learnings" / "tables", ROOT / "learnings" / "figures"


def alerts(d, rule, floor=None):
    """Boolean alert per row of d (needs p, p_raw, week_start, region_id)."""
    top = d.groupby("week_start").p.rank(ascending=False, method="first") <= TOP_K
    if rule == "top 3":
        return top
    if rule == "top 3 + region floor":
        return top | (d.p_raw > d.region_id.map(floor))
    return d.p >= rule  # a probability threshold


def summarise(d, warned, label):
    y, w = d.flood.astype(bool), warned.astype(bool)
    tp, fp, fn = int((y & w).sum()), int((~y & w).sum()), int((y & ~w).sum())
    weeks = d.week_start.nunique()
    row = {"rule": label, "warnings_per_week": w.sum() / weeks, "recall": tp / max(y.sum(), 1),
           "precision": tp / max(w.sum(), 1), "tp": tp, "fp": fp, "fn": fn}
    for r in RATIOS:
        row[f"cost_per_week_r{r}"] = (fp + r * fn) / weeks
    return row


def coefficients(train):
    """The main model refitted on 2015-2022, its standardised coefficients with names."""
    Xt, _ = matrices(train, train.head(1), BASE, True)
    names = [c for c in BASE if c != "month"] + [f"m_{m}" for m in sorted(train.month.unique())] \
        + [f"r_{r}" for r in sorted(train.region_id.unique())]
    assert len(names) == Xt.shape[1]
    m = LogisticRegression(C=MAIN["C"], class_weight="balanced", max_iter=5000, random_state=SEED).fit(Xt, train.flood)
    return pd.DataFrame({"feature": names, "coef": m.coef_[0]}).sort_values("coef", key=abs, ascending=False)


def main():
    df = pd.read_parquet(ROOT / "data" / "processed" / "table.parquet")
    train, tune, _ = split(df)
    d = tune.assign(p=OPTIONS[CHOSEN](train, tune), p_raw=base()(train, tune))
    floor = train.assign(p=base()(train, train)).groupby("region_id").p.quantile(FLOOR_Q)

    # 1. operating point
    rules = {"top 3": "top 3", "top 3 + region floor": "top 3 + region floor"}
    rules.update({f"p >= {1 / (1 + r):.3f} (r = {r})": 1 / (1 + r) for r in RATIOS})
    op = pd.DataFrame([summarise(d, alerts(d, rule, floor), label) for label, rule in rules.items()])
    op.round(4).to_csv(OUT / "w06_operating_point_2023.csv", index=False)

    # 2. diagnostics
    coef = coefficients(train)
    coef.round(4).to_csv(OUT / "w06_coefficients.csv", index=False)
    d["alert"] = alerts(d, "top 3 + region floor", floor)
    by_month = d[d.flood == 1].groupby("month").agg(flood_weeks=("flood", "size"), caught=("alert", "sum"))
    by_month["recall"] = by_month.caught / by_month.flood_weeks
    by_month.reset_index().round(4).to_csv(OUT / "w06_recall_by_month_2023.csv", index=False)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    RED, MAROON, MUTED, GOLD = "#C9482E", "#6E1A30", "#76666B", "#F6BE52"
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
    curves = {"main model (calibrated)": (d.p, RED)}
    for (name, fp), c in zip(BASELINES.items(), (MUTED, GOLD, MAROON)):
        curves[name.replace("_", " ")] = (fp(train, tune), c)
    for name, (p, c) in curves.items():
        pr, rc, _ = precision_recall_curve(d.flood, p)
        ax[0].plot(rc, pr, color=c, lw=1.6 if "main" in name else 1, label=name)
    ax[0].axhline(d.flood.mean(), ls="--", color=MUTED, lw=0.8)
    ax[0].set(xlabel="recall", ylabel="precision", xlim=(0, 1), ylim=(0, 1))
    ax[0].set_title("Precision-recall on 2023", loc="left")
    ax[0].legend(fontsize=6, frameon=False)
    ax[1].bar(by_month.index, by_month.recall, color=RED)
    for m, r in by_month.iterrows():
        ax[1].text(m, r.recall + 0.02, f"{int(r.caught)}/{int(r.flood_weeks)}", ha="center", fontsize=6, color=MUTED)
    ax[1].set(xlabel="month", ylabel="flood weeks caught", ylim=(0, 1.1), xticks=range(1, 13))
    ax[1].set_title("Alerts (top 3 + floor) by month, 2023", loc="left")
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "w06_diagnostics_2023.png", dpi=200)

    pd.set_option("display.width", 200)
    print(op.round(3).to_string(index=False))
    print(coef.head(12).round(3).to_string(index=False))
    print(by_month.round(2).to_string())


if __name__ == "__main__":
    main()
