---
summary: Turn each derivation step into a numeric check against scikit-learn before it goes in the report
type: procedure
tags: [derivations, lo3, w07, logistic-regression, trees]
sources: [src/derivation_checks.py, report/derivations.md]
---
# Check each derivation step against the library

A derivation on paper can be right in general and still be wrong about what our code does. For W07 every claim in `report/derivations.md` has a matching line in `src/derivation_checks.py`:

| Claim | Check |
|---|---|
| Gradient is $X^T(p-y)$ | equals a central finite difference of the NLL |
| Fitted model reproduces the base rate | mean $\hat p$ = training flood rate (needs a near-unpenalised fit, `C=1e10`) |
| Log-loss is convex | Hessian $X^TWX$ eigenvalues ≥ 0 |
| Balanced weights add $\log(w_1/w_0)$ to every log-odds | intercept shift vs $\log((1-\pi)/\pi)$ |
| Gini sees rare-positive splits, error rate doesn't | the 1,000-row worked example |
| Our split search = CART | same cut as a scikit-learn depth-1 tree |

**What the checks taught us.** The class-weight result ($\operatorname{logit}p_w=\operatorname{logit}q+\log\frac{w_1}{w_0}$) is exact *per point* for a flexible model. A linear logistic model can't represent "the same curve, shifted" unless it is correctly specified, so on the real table the slope also moved (0.0315 → 0.0357 per mm) and the intercept shifted by 2.67 rather than 2.80. The check uses a 5% tolerance and the report explains the gap.

**The checks also caught a mistake of ours.** We first expected a balanced model's average prediction to be 0.5. On the real table it was 0.43, and the check failed. Redoing Step 5 with weights shows that the *weighted* mean is exactly 0.5, not the plain mean. The derivation was right; our reading of it was wrong.

The default L2 penalty (`C=1`) breaks the base-rate identity slightly, so the identity is checked on an unpenalised fit, while the models themselves keep L2.

## For the capstone
`python src/derivation_checks.py` passes 15 of 15 on the real table (4 Dec 2026). It exits non-zero if any step fails, so a reviewer can run it.

## Related
- [Scorer tests catch what metrics miss](scorer-tests-catch-what-metrics-miss.md)
- [Calibrate before applying a cost cut-off](calibrate-before-applying-a-cost-cutoff.md)
- [Defend every number without AI](defend-every-number-without-ai.md)
