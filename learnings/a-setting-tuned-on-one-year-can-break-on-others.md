---
summary: The best 2023 setting for logistic + land fell to chance in 2018–19; check a tuned setting on every year
type: lesson
tags: [tuning, hyperparameters, w06, rolling-origin, regularisation]
sources: [learnings/tables/w06_models_grid.csv, learnings/tables/w06_models_rolling_origin.csv]
---
# A setting tuned on one year can break on other years

We chose each model's settings by one number: its PR-AUC on 2023. For logistic regression with the land features, the winner was **L1, C = 0.001** (0.383 on 2023). We then trained that same setting on 2015..Y−1 and scored each year Y from 2018 to 2023:

| Year scored | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
|---|---|---|---|---|---|---|
| L1, C = 0.001, + land | 0.074 | 0.056 | 0.165 | 0.096 | 0.296 | 0.383 |
| L2, C = 0.001, weather only | 0.257 | 0.191 | 0.256 | 0.173 | 0.393 | 0.386 |
| chance (flood rate) | 0.074 | 0.056 | 0.056 | 0.060 | 0.091 | 0.109 |

In 2018 and 2019 the L1 model scored **exactly chance**. Why: L1 sets weak coefficients to zero, and C = 0.001 is a very strong push. With only 3–4 training years there were fewer flood weeks, so every coefficient was "weak" and L1 zeroed them all. A model with no features gives every region the same score, which is chance. With 8 training years (for 2023) the signal was strong enough to survive.

Example: a teacher picks a strict marking scheme because it worked on one class of 30 students. On a class of 10, the same scheme fails everyone.

## For the capstone
- Before trusting a tuned setting, run it through `rolling_origin` and look at every year, not just the mean.
- We first searched C from 0.01 up. The best was at the edge (0.01), so we extended the grid to 0.001 and found this. **If the best value is at the edge of the grid, extend the grid.**
- This is why decision 0010 picks the L2 weather-only model, which stayed steady in every year.

## Related
- [Simple models held up better over time](simple-models-held-up-better-over-time.md)
- [Never tune on the test set](never-tune-on-the-test-set.md)
- [Lasso regression](../knowledge/lasso-regression.md)
