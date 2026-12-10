---
id: 0011
status: Accepted
date: 2026-12-04
owner: Alice (W06) · team to accept at the clinic
issue: "#7"
---
# 0011 · Land features: leave them out of the main model, report them as a "new region" result

## Context
W03 added seven land and terrain columns: elevation, slope, surface-water share, river density, built-up share, built-up growth over 5 years, and population density. They are built by the previous year, with no look-ahead ([decision 0008](0008-land-features-hold-forward.md)). W06 ran each of the four models twice, without and with them, with each version tuned separately on 2023.

Most of these values never change, and the rest change only every 5 years. The model already knows the region through a one-hot column. Example: once the model knows a row is Greater Accra, "built-up share 11%" tells it nothing new.

## Options we tested
Change in PR-AUC from adding land (with minus without). For 2023, the change and its 95% range come from the same resampled weeks for both versions ([`w06_land_gain.csv`](../../learnings/tables/w06_land_gain.csv)).

| Model | 2023 change (95% range) | Each year 2018–23, mean | New region (train on 15, predict 1) |
|---|---|---|---|
| Logistic regression | −0.002 (−0.075 to +0.069) | 0.276 → 0.178 | 0.236 → 0.221 |
| LightGBM | −0.025 (−0.090 to +0.040) | 0.248 → 0.279 | 0.195 → 0.238 |
| Random forest | −0.016 (−0.057 to +0.030) | 0.257 → 0.273 | 0.205 → 0.242 |
| SVM | −0.011 (−0.028 to +0.003) | 0.220 → 0.228 | 0.161 → 0.152 |

## Decision
Leave the land features **out of the main model**. Report the "new region" gain for the tree models as a separate finding.

## Why
- **On 2023, land never helps.** All four changes are negative and every range includes zero.
- **Across 2018–2023, it helps the trees a little** (+0.02 to +0.03). With logistic regression it hurts a lot, because the setting tuned on 2023 (L1, C = 0.001) drops almost every feature when trained on fewer years.
- **For an unseen region, it helps the trees clearly** (+0.04 for both). There the model cannot use the region's name, so it needs to know what the place is like. That is the case where land information should matter, and it does.
- The main model ([0010](0010-main-model-logistic-regression.md)) predicts the same 16 regions it was trained on, so the "new region" benefit does not apply to it.

## Consequences
- The dashboard can still **show** built-up share and population as context, without using them in the prediction.
- W14 (land change) should compare against the weather-only model.
- What would change our mind: a test-year gain, or a decision to forecast a region the model never saw (for example a newly created district).
