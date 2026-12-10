---
id: 0010
status: Accepted
date: 2026-12-04
owner: Alice (W06) · team to accept at the clinic
issue: "#7"
---
# 0010 · Main model: logistic regression, L2, C = 0.001, weather + where/when features

## Context
W06 compares four model families against the W05 baselines. Every model went through `src/evaluate.py`: trained on 2015–2022, scored on 2023. The 2024–2025 test years were not touched. Each family's settings were chosen by their 2023 PR-AUC only (grid in [`w06_models_grid.csv`](../../learnings/tables/w06_models_grid.csv), 56 settings).

Features ("weather"): rain over 1, 3, 7, 14 and 30 days, the wettest day in the last 7, soil moisture, month, floods in the previous 4 weeks, and the region (one-hot). The land columns are a separate decision ([0011](0011-land-features-not-in-main-model.md)).

Chance level on 2023: PR-AUC 0.109 (the flood rate) and recall@3 0.19 (3 of 16 regions).

## Options we tested
Each family at its best 2023 setting. PR-AUC with its 95% week-bootstrap range. "Each year" is the mean PR-AUC over 2018–2023, each year scored by a model trained only on the years before it. "New region" trains on 15 regions and predicts the 16th.

| Model (setting) | 2023 PR-AUC (95% range) | 2023 recall@3 | 2023 without Akosombo | Each year 2018–23 | New region |
|---|---|---|---|---|---|
| **Logistic regression (L2, C = 0.001)** | **0.386 (0.271–0.502)** | **0.451** | **0.225** | **0.276** | **0.236** |
| LightGBM (15 leaves, 300 trees) | 0.300 (0.212–0.400) | 0.407 | 0.235 | 0.248 | 0.195 |
| Random forest (leaf ≥ 50) | 0.280 (0.221–0.357) | 0.396 | 0.226 | 0.257 | 0.205 |
| SVM (RBF, C = 1, Platt-calibrated) | 0.277 (0.191–0.389) | 0.341 | 0.184 | 0.220 | 0.161 |
| Baseline: seasonal rate | 0.251 (0.164–0.374) | 0.297 | 0.186 | — | 0.043 |
| Baseline: rain rule | 0.184 (0.141–0.248) | 0.209 | 0.161 | — | 0.168 |

Source: [`w06_models.csv`](../../learnings/tables/w06_models.csv), [`w06_models_rolling_origin.csv`](../../learnings/tables/w06_models_rolling_origin.csv), figure [`w06_models_2023.png`](../../learnings/figures/w06_models_2023.png).

## Decision
Use **logistic regression with L2 regularisation, C = 0.001, on the weather + where/when features** as the main model, for the single test run and the dashboard.

## Why
- **Best on 2023:** 0.386, against 0.28–0.30 for the other three and 0.25 for the best baseline.
- **Best on average across years:** 0.276 over 2018–2023, so the 2023 win is not a one-year fluke. LightGBM and random forest are close (0.25–0.26).
- **The ranges overlap.** The 95% ranges of all four models overlap, so we cannot say logistic regression is *clearly* better. When scores tie, prefer the simpler model ([note](../../knowledge/prefer-the-simpler-model-when-scores-tie.md)): it is the easiest to explain to NADMO and to defend without AI, and each coefficient reads as "odds × k per unit".
- **Stable:** the L2 setting kept its score in every year. The L1 version with land, at the same C, collapsed to chance in 2018–2019 ([learning](../../learnings/a-setting-tuned-on-one-year-can-break-on-others.md)).

## Consequences
- **The probabilities must be calibrated before the dashboard shows them.** With `class_weight="balanced"`, the mean predicted probability on 2023 is 0.40, while the real flood rate is 0.11 ([why](../../knowledge/class-weights-calibration-derivation.md)). Ranking is fine; the percentages are not. Next W06 step: calibrate on held-out years, then choose the alert threshold from the cost of errors.
- 2023 picked the setting **and** scored it, so its 0.386 is slightly optimistic. The "each year" column is the fairer estimate, and the test run on 2024–2025 is the real one.
- Without the Akosombo spill weeks, the four models drop by 0.05–0.16. Logistic regression drops the most (0.386 → 0.225) and falls into a tie with LightGBM and random forest (0.23). The win relies partly on the spill weeks. Say so in the report.
- What would change our mind: if the team values predicting regions with no flood history (Ahafo), random forest + land is better there (0.242 against 0.236, but within noise).
