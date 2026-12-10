---
id: 0014
status: Accepted
date: 2026-12-10
owner: Joseph (W06, from Alice, 10 Dec) · team to accept
issue: "#7"
---
# 0014 · Operating point, frozen before the test: top 3 + region floor

## Context
W06 still had to choose an operating point using the cost of errors ([knowledge/flood-cost-of-errors.md](../../knowledge/flood-cost-of-errors.md)) and freeze everything before the single run on 2024–2025 ([0004](0004-temporal-split.md)). NADMO's real costs are unknown, so we compared rules for several cost ratios r = C_FN / C_FP. The Bayes threshold on a calibrated probability is t* = 1 / (1 + r).

## Options (2023, calibrated main model, [`w06_operating_point_2023.csv`](../../learnings/tables/w06_operating_point_2023.csv))
| Rule | Warnings per week | Recall | Precision | Sparser 8 recall | Cost per week, r = 10 |
|---|---|---|---|---|---|
| Top 3 | 3.0 | 45% | 26% | 1 of 28 | 11.8 |
| **Top 3 + region floor (0012)** | 4.7 (3–12) | 68% | 26% | **15 of 28** | 9.0 |
| p ≥ 0.167 (r = 5) | 2.4 | 44% | 32% | — | 11.5 |
| p ≥ 0.091 (r = 10) | 4.5 (0–13) | 72% | 28% | 10 of 28 | 8.1 |
| p ≥ 0.048 (r = 20) | 7.3 | 87% | 21% | — | 8.1 |

## Decision
Freeze for the test:
- **Model:** logistic regression, L2, C = 0.001, on weather + where/when features (0010), trained on 2015–2023.
- **Calibration:** Platt scaling on every earlier year (0013).
- **Alerts:** the top 3 regions each week, plus any region above its own 90th percentile of training scores (0012).

## Why
- **The floor is close to the best cost.** At r = 10 the cost-optimal threshold is about 10% cheaper on 2023 (8.1 against 9.0 per week), with similar warnings and precision.
- **The floor is much fairer.** It catches 15 of 28 sparser-region flood weeks; the threshold catches 10 of 28.
- **The floor is steadier.** It always warns at least 3 regions. The threshold gives some weeks no warning at all.
- **The threshold relies on calibrated values staying right,** and they run low as reporting grows ([learning](../../learnings/reporting-drift-makes-calibrated-probabilities-run-low.md)). The floor uses only each region's own ranking.

## Consequences
- `src/final_test.py` runs this setup once on 2024–2025 and refuses to run again.
- The dashboard shows the calibrated chance and marks floor alerts "unusual for this region".
