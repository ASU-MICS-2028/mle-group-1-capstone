---
id: 0013
status: Accepted
date: 2026-12-04
owner: Alice (W06) · team to accept
issue: "#7"
---
# 0013 · Calibration: Platt scaling fitted on every earlier year

## Context
The main model ([0010](0010-main-model-logistic-regression.md)) uses `class_weight="balanced"`. That adds the same constant to every log-odds ([derivation](../../knowledge/class-weights-calibration-derivation.md)): the ranking is fine, but on 2023 the mean predicted probability is 0.40 while the flood rate is 0.11. The dashboard shows percentages to NADMO officers, who will read them literally.

**Calibration** rescales the scores so that "10%" means "about 1 in 10 of these region-weeks had a reported flood". Ranking is unchanged.

Each option calibrates using the training years only. The calibrator learns from **out-of-sample** scores: for each year Y, a model trained on the years before Y scores Y. Each option is then scored on 2020, 2021, 2022 and 2023, each time trained only on earlier years. Script: [`src/calibrate.py`](../../src/calibrate.py).

## Options we tested
Brier score = mean of (probability − outcome)², lower is better. Table: [`w06_calibration.csv`](../../learnings/tables/w06_calibration.csv); figure: [`w06_calibration.png`](../../learnings/figures/w06_calibration.png).

| Option | Brier 2020 | 2021 | 2022 | 2023 (95% range) | Mean | Mean p on 2023 (rate 0.109) |
|---|---|---|---|---|---|---|
| None (balanced, raw) | 0.162 | 0.174 | 0.170 | 0.185 (0.155–0.215) | 0.173 | 0.400 |
| Unweighted model | 0.050 | 0.054 | 0.076 | 0.090 (0.064–0.116) | 0.067 | 0.065 |
| Prior shift (subtract log w₁/w₀) | 0.048 | 0.054 | 0.073 | 0.088 (0.062–0.113) | 0.066 | 0.060 |
| **Platt, all earlier years** | **0.048** | **0.055** | **0.069** | **0.083 (0.060–0.106)** | **0.0634** | **0.085** |
| Platt, last year only | 0.047 | 0.054 | 0.069 | 0.082 (0.060–0.104) | 0.0631 | 0.097 |
| Isotonic, all earlier years | 0.047 | 0.054 | 0.070 | 0.083 | 0.0636 | 0.083 |
| Isotonic, last year only | 0.048 | 0.055 | 0.071 | 0.083 | 0.0642 | 0.099 |

PR-AUC is 0.386 on 2023 for "none", the prior shift and both Platt options, because they never change the order: each is an order-keeping (monotone) map of the same scores. Isotonic merges scores into steps and loses some ranking (0.33–0.35).

## Decision
Use **Platt scaling fitted on the out-of-sample scores of every earlier year from 2018**. The dashboard shows the calibrated probability; the raw one is kept alongside it in the predictions file.

## Why
- **Calibration matters a lot:** Brier falls from 0.173 to 0.063, and the mean probability from 0.40 to about the real rate.
- **Platt "all" and Platt "last" tie.** The gap is 0.0003, they swap places from year to year, and the 2023 ranges overlap almost completely. So the numbers can't choose between them.
- **The tie-break is our Prosit 2 lesson:** a calibrator fitted on one period broke when that period was unusual ([learning](../../learnings/calibration-data-must-span-all-periods.md)). For the test run, "last year" would mean 2023 alone, the year with the Akosombo spill.
- Platt keeps the ranking intact, which isotonic doesn't.

## Consequences
- **Every option runs low in the latest years.** On 2023, Platt "all" says 0.085 on average against a reported rate of 0.109; on 2022, 0.076 against 0.091. Reports grow each year ([reporting drift](../../knowledge/reporting-drift.md)), so a calibrator learned from the past under-states the present. The dashboard must say the percentages are likely a little low ([learning](../../learnings/reporting-drift-makes-calibrated-probabilities-run-low.md)).
- The test run (Saturday) uses `calibrated("platt", "all")` from `src/calibrate.py` as the fit_predict, unchanged.
- Next: the alert threshold, chosen from these calibrated probabilities and the cost of errors.
- What would change our mind: if the test years show a much larger under-prediction, consider "last year" or a drift correction, in a new decision.
