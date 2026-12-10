---
summary: On 2024-2025 the frozen model catches 56% of flood weeks in its top 3 and beats the rain baselines clearly, but beats the seasonal baseline only on recall, not clearly on PR-AUC
type: result
tags: [test, w06, alerts, fairness]
sources: [learnings/tables/w06_test_2024_2025.csv, learnings/tables/w06_test_paired.csv, learnings/tables/w06_test_alerts.csv, learnings/tables/w09_fairness_test.csv]
---
# The test years: better than rain alone, a little better than the calendar

The single test run on 2024–2025 used the setup frozen in [decision 0014](../docs/decisions/0014-operating-point-frozen.md), trained on 2015–2023.

| 2024–2025 | PR-AUC (95% range) | Recall@3 |
|---|---|---|
| Main model, calibrated | **0.327** (0.233–0.444) | **56%** |
| Seasonal rate baseline | 0.281 (0.199–0.375) | 46% |
| Rain rule / logistic on rain | 0.119 / 0.119 | 31% / 27% |
| Chance (flood rate) | 0.066 | |

**Paired, on the same resampled weeks:**
- **Against the seasonal baseline:** PR-AUC +0.046 (−0.010 to +0.107), not clearly better. Recall@3 +9.9 points (+2.8 to +17.4), clearly better.
- **Against either rain baseline:** PR-AUC +0.21 (+0.13 to +0.31).

**Calibration held.** The mean predicted chance was 6.5% against a 5.5% flood rate in 2024, and 7.9% against 7.7% in 2025.

**Alerts with the region floor** caught 68 of 111 flood weeks (61%) at 3.9 warnings a week. Precision was 16%, down from 26% on 2023.

**Fairness held only partly:**

| Group | Top 3 | Top 3 + floor |
|---|---|---|
| Sparser regions | 4 of 17 | 6 of 17 (35%) |
| Denser regions | 62% | 66% |

The floor still helps the sparser regions, but less than on 2023 (54%), and the gap remains.

**The label rule matters little here.** With the intersects + drop > 500 km² labels, PR-AUC is 0.384, so the conclusion doesn't depend on the label rule.

**What it means:** most of the skill is knowing where and when floods are usually reported. Rain adds a clear gain in which regions make the top 3 each week, but only a modest gain in the overall ranking.

## Related
- [Rarely reported regions get almost no alerts](rare-reporting-regions-get-almost-no-alerts.md)
- [Reporting drift makes calibrated probabilities run low](reporting-drift-makes-calibrated-probabilities-run-low.md)
