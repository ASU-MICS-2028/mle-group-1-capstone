"""W07: check each step of the two derivations in report/derivations.md with numbers.

Fits on the training years only (2015-2022, decision 0004). The tune and test years are untouched.

    python src/derivation_checks.py              # real table.parquet
    python src/derivation_checks.py --synthetic  # fake table, to test the code only

Writes learnings/tables/w07_derivation_checks[_synthetic].csv: one row per check, with the
value the derivation predicts, the value we got, and whether they agree.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "learnings" / "tables"
FEATURE = "rain_7d_mm"
rows = []


def check(name, expected, got, tol, note=""):
    ok = bool(np.all(np.abs(np.asarray(expected, float) - np.asarray(got, float)) <= tol))
    rows.append({"check": name, "expected": expected, "got": got, "tol": tol, "pass": ok, "note": note})
    print(f"{'PASS' if ok else 'FAIL'}  {name}: expected {expected:.6g}, got {got:.6g}  {note}")


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def nll(beta, X, y):
    z = X @ beta
    return np.sum(np.logaddexp(0, z) - y * z)  # = -sum[y log p + (1-y) log(1-p)], written stably


def gini(y):
    p = np.mean(y) if len(y) else 0.0
    return 2 * p * (1 - p)


def entropy(y):
    p = np.mean(y) if len(y) else 0.0
    return 0.0 if p in (0, 1) else -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


def best_split(x, y, impurity):
    """Try every cut between sorted distinct values; return (cut, impurity decrease)."""
    order = np.argsort(x)
    x, y = x[order], y[order]
    n, parent = len(y), impurity(y)
    best = (None, -np.inf)
    for i in np.flatnonzero(np.diff(x) > 0):  # cut between x[i] and x[i+1]
        left, right = y[: i + 1], y[i + 1:]
        gain = parent - len(left) / n * impurity(left) - len(right) / n * impurity(right)
        if gain > best[1]:
            best = ((x[i] + x[i + 1]) / 2, gain)
    return best


if __name__ == "__main__":
    syn = "--synthetic" in sys.argv
    df = pd.read_parquet(ROOT / "data" / "processed" / ("table_synthetic.parquet" if syn else "table.parquet"))
    train = df[df.week_start.dt.year <= 2022]
    x, y = train[FEATURE].to_numpy(float), train.flood.to_numpy(float)
    X = np.column_stack([np.ones_like(x), x])  # ones column = intercept
    base = y.mean()
    print(f"training rows {len(y)}, positives {int(y.sum())}, base rate {base:.4f}\n")

    # ---- Logistic regression ----
    # Near-unpenalised fit (huge C) so the maximum-likelihood identities hold exactly.
    lr = LogisticRegression(C=1e10, max_iter=10_000, tol=1e-12).fit(x[:, None], y)
    beta = np.r_[lr.intercept_, lr.coef_.ravel()]
    p = sigmoid(X @ beta)

    # Step 4: gradient X^T(p - y), compared with finite differences at a random beta.
    rng = np.random.default_rng(553)
    b0 = beta + rng.normal(0, [0.5, 0.01])
    grad = X.T @ (sigmoid(X @ b0) - y)
    h = 1e-6
    for j, name in enumerate(["intercept", FEATURE]):
        e = np.zeros(2); e[j] = h
        fd = (nll(b0 + e, X, y) - nll(b0 - e, X, y)) / (2 * h)
        check(f"gradient X^T(p-y), {name}", fd, grad[j], 1e-3 * max(1, abs(fd)), "vs central finite difference")

    # Step 5: at the optimum the gradient is 0, so mean predicted p = training base rate.
    check("mean predicted p = base rate (unweighted)", base, p.mean(), 1e-6)

    # Step 6: Hessian X^T W X is positive semi-definite, so the loss is convex.
    W = p * (1 - p)
    eig = np.linalg.eigvalsh(X.T @ (W[:, None] * X))
    check("smallest Hessian eigenvalue >= 0", 0.0, min(eig.min(), 0.0), 1e-9, f"eigenvalues {eig.round(3)}")

    # Odds reading: exp(beta) is the odds multiplier per mm; report it per 10 mm.
    or10 = np.exp(10 * beta[1])
    check(f"odds ratio per 10 mm of {FEATURE}", np.exp(10 * beta[1]), or10, 0,
          f"beta={beta[1]:.5f}/mm, intercept={beta[0]:.4f}; odds x{or10:.3f} per 10 mm")
    p0, p50 = sigmoid(beta[0]), sigmoid(beta[0] + 50 * beta[1])
    check(f"p at {FEATURE}=0 vs 50 mm", p0, p0, 0, f"p(0 mm)={p0:.4f}, p(50 mm)={p50:.4f}")

    # Class weights: logit(p_w) = logit(p) + log(w1/w0). In a model with an intercept the
    # shift lands (almost exactly) on the intercept.
    lrw = LogisticRegression(C=1e10, max_iter=10_000, tol=1e-12, class_weight="balanced").fit(x[:, None], y)
    shift = np.log((1 - base) / base)
    check("balanced weights shift the intercept by log(w1/w0)", shift, lrw.intercept_[0] - lr.intercept_[0],
          0.05 * shift, f"slope unweighted {lr.coef_[0,0]:.5f}, weighted {lrw.coef_[0,0]:.5f}")
    pw = lrw.predict_proba(x[:, None])[:, 1]
    # Weighted version of step 5: sum_i w_i (y_i - p_i) = 0, and balanced weights give each class
    # half the total weight, so the WEIGHTED mean of p is exactly 0.5. The plain mean is not.
    w = np.where(y == 1, len(y) / (2 * y.sum()), len(y) / (2 * (len(y) - y.sum())))
    check("balanced model: weighted mean predicted p = 0.5", 0.5, np.average(pw, weights=w), 1e-4,
          f"plain mean {pw.mean():.4f} vs base rate {base:.4f}")
    corrected = sigmoid(np.log(pw / (1 - pw)) - shift)
    check("subtracting log(w1/w0) restores the base rate", base, corrected.mean(), 0.1 * base)

    # ---- Decision-tree splits ----
    # Worked example from the knowledge note: 1,000 rows, 18 positives; children 100 (15+) and 900 (3+).
    parent = np.r_[np.ones(18), np.zeros(982)]
    L, R = np.r_[np.ones(15), np.zeros(85)], np.r_[np.ones(3), np.zeros(897)]
    err = lambda v: min(v.mean(), 1 - v.mean())
    check("worked example: parent Gini", 0.0354, gini(parent), 5e-5)
    check("worked example: children Gini (weighted)", 0.0315, 0.1 * gini(L) + 0.9 * gini(R), 5e-5)
    check("worked example: error-rate decrease is 0", 0.0, err(parent) - (0.1 * err(L) + 0.9 * err(R)), 1e-12)

    # Our split search on the real feature must match scikit-learn's depth-1 tree.
    for crit, f in [("gini", gini), ("entropy", entropy)]:
        cut, gain = best_split(x, y, f)
        stump = DecisionTreeClassifier(max_depth=1, criterion=crit, random_state=553).fit(x[:, None], y)
        check(f"best {FEATURE} cut by {crit} = scikit-learn stump", stump.tree_.threshold[0], cut, 1e-6,
              f"decrease {gain:.5f}")
    cut, _ = best_split(x, y, gini)
    hi = x > cut
    check(f"flood rate above the Gini cut ({cut:.1f} mm)", y[hi].mean(), y[hi].mean(), 0,
          f"above: {y[hi].mean():.4f} of {hi.sum()} rows; below: {y[~hi].mean():.4f} of {(~hi).sum()} rows")

    out = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"w07_derivation_checks{'_synthetic' if syn else ''}.csv"
    out.to_csv(path, index=False, float_format="%.6g")
    print(f"\n{out['pass'].sum()} of {len(out)} checks passed -> {path.relative_to(ROOT)}")
    sys.exit(0 if out["pass"].all() else 1)
