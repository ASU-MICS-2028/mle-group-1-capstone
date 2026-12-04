---
summary: Land features added nothing on 2023 but lifted tree models by ~0.04 PR-AUC when predicting an unseen region
type: result
tags: [features, land, w06, w03, generalisation]
sources: [learnings/tables/w06_land_gain.csv, learnings/tables/w06_models.csv, learnings/tables/w06_models_rolling_origin.csv]
---
# Land features help only when the region is unseen

We ran four models with and without the seven land columns (elevation, slope, water, rivers, built-up share and growth, population density).

| Test | Logistic | LightGBM | Random forest | SVM |
|---|---|---|---|---|
| 2023, change in PR-AUC (95% range) | −0.002 (−0.075, +0.069) | −0.025 (−0.090, +0.040) | −0.016 (−0.057, +0.030) | −0.011 (−0.028, +0.003) |
| Predict a region left out of training | 0.236 → 0.221 | 0.195 → 0.238 | 0.205 → 0.242 | 0.161 → 0.152 |

On 2023, land never helps. The reason is that every model also gets the region as a one-hot column, and land barely changes from year to year. So "built-up share 11%" is just another way of saying "Greater Accra", which the model already knows.

When a region is left out of training, the model can't use its name. It has to ask "which regions does this one resemble?", and land answers that. Made-up example: to predict region X with no rows from X, the model sees that X is low-lying and 8% built up, finds training regions that look like that, and borrows their flood pattern.

Only the tree models gained. The linear models (logistic, SVM) did not, perhaps because a straight-line effect of, say, elevation doesn't capture "low *and* built up".

## For the capstone
- The main model leaves land out ([decision 0011](../docs/decisions/0011-land-features-not-in-main-model.md)).
- Report the left-out-region gain as evidence that land matters for **transfer**: to Ahafo (no labelled floods), or to a new district.

## Related
- [Where and when beat rain alone](where-and-when-beat-rain-alone.md)
- [Model transfer across places](../knowledge/model-transfer-across-places.md)
