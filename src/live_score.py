"""Score region-weeks with the exported live model (app/data/live_model.json, written by `python src/live.py --fit`).

numpy and pandas only, so the weekly job and the dashboard run without scikit-learn. Each model member is the
logistic regression with its standard scaler folded in (w, b) plus its Platt calibration (a, c):
    p_raw = sigmoid(X·w + b),   p = sigmoid(a·logit(p_raw) + c)
Member 0 is the model fitted on all labelled weeks; members 1..B are week-bootstrap refits for the 90% range.
`src/live.py --fit` checks that member 0 reproduces the scikit-learn pipeline to 1e-9.
"""
import json

import numpy as np
import pandas as pd

SKEWED = {"rain_1d_mm", "rain_3d_mm", "rain_7d_mm", "rain_14d_mm", "rain_30d_mm", "rain_max1d_7d_mm"}
EPS = 1e-6


def design(d: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """The same columns as models.matrices for a linear model: log1p on rain, month and region one-hot."""
    x = d[cols].astype(float)
    x = x.assign(**{c: np.log1p(x[c]) for c in x if c in SKEWED})
    x = x.drop(columns="month").join(pd.get_dummies(d.month, prefix="m", dtype=float))
    return x.join(pd.get_dummies(d.region_id, prefix="r", dtype=float))


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def logit(p):
    p = np.clip(p, EPS, 1 - EPS)
    return np.log(p / (1 - p))


def load(path) -> dict:
    return json.loads(open(path).read())


def score(d: pd.DataFrame, m: dict) -> pd.DataFrame:
    """p_raw, p (calibrated), p_lo/p_hi (90% range over the bootstrap members), above_floor, for each row of d."""
    X = design(d, m["cols"]).reindex(columns=m["columns"], fill_value=0.0).to_numpy()
    W = np.array([k["w"] for k in m["members"]])
    b = np.array([k["b"] for k in m["members"]])
    a = np.array([k["a"] for k in m["members"]])
    c = np.array([k["c"] for k in m["members"]])
    raw = sigmoid(X @ W.T + b)  # rows x members
    cal = sigmoid(a * logit(raw) + c)
    out = pd.DataFrame(index=d.index)
    out["p_raw"], out["p"] = raw[:, 0], cal[:, 0]
    lo, hi = np.percentile(cal[:, 1:], [5, 95], axis=1) if cal.shape[1] > 1 else (cal[:, 0], cal[:, 0])
    out["p_lo"], out["p_hi"] = np.minimum(lo, out.p), np.maximum(hi, out.p)
    out["above_floor"] = out.p_raw > d.region_id.map(m["floor"]).to_numpy()
    return out
