---
summary: Adding one-year land-cover change and five-year built-up growth to the main model did not help on 2023, and it hurt the random forest
type: result
tags: [features, land, w14, w06]
sources: [learnings/tables/w14_land_change.csv, learnings/tables/w14_land_change_rolling_origin.csv]
---
# Land change adds nothing beyond rain

W14 asked whether a region that is changing (building up, losing trees or crops) floods more than its rain predicts. We added four change features to the W06 models: the one-year change in Dynamic World built, tree and crop shares, and GHSL built-up growth over 5 years. Each week uses only changes that ended the year before. Dynamic World starts in 2015, so both versions train and score on 2017 onwards.

| 2023, same resampled weeks | Without | With | Change (95% range) |
|---|---|---|---|
| Logistic regression, L2 (main model) | 0.395 | 0.381 | −0.014 (−0.030 to 0.000) |
| Random forest | 0.273 | 0.251 | −0.023 (−0.049 to −0.001) |

Recall@3 fell too: by 2 points for logistic regression and 9 points for the random forest (95% range −15 to −2). Without the Akosombo weeks, logistic regression is unchanged (+0.000). Across 2019–2023, the mean PR-AUC moves by +0.002 (logistic) and +0.008 (forest): noise.

**So land change stays out of the main model.** This matches [decision 0011](../docs/decisions/0011-land-features-not-in-main-model.md): the model already knows the region, and one year of land-cover change is small and noisy at regional scale.

**Caution.** Even a gain would only show association. Regions that build up also get more news coverage, so a "land effect" could be a reporting effect.

## Related
- [Land features help only when the region is unseen](land-features-help-only-unseen-regions.md)
- [W14 plan](../plans/W14-land-change-addon.md)
