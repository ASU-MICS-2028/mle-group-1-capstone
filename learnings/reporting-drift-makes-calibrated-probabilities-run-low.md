---
summary: Every calibration option under-predicted 2022–23 (e.g. 8.5% vs 10.9%) because flood reports grow each year
type: result
tags: [calibration, drift, w06, labels]
sources: [learnings/tables/w06_calibration.csv]
---
# Reporting drift makes calibrated probabilities run low

We calibrated the main model seven ways, each learning only from earlier years. Every one of them predicted fewer floods than were reported in the latest years:

| Year | Reported flood rate | Platt, all years | Platt, last year | Unweighted model |
|---|---|---|---|---|
| 2020 | 0.056 | 0.064 | 0.054 | 0.050 |
| 2021 | 0.060 | 0.063 | 0.058 | 0.052 |
| 2022 | 0.091 | 0.076 | 0.072 | 0.057 |
| 2023 | 0.109 | 0.085 | 0.097 | 0.065 |

The reason is that the label counts **news reports**, and those grow each year ([reporting drift](../knowledge/reporting-drift.md)). A calibrator learns "how often does a score of 0.3 end in a report?" from the past, and in the past that happened less often.

Made-up example: a shop learns from last year that 1 in 10 visitors buys something. This year a new road brings more buyers, so "1 in 10" is now too low, even though the shop itself didn't change.

The "last year only" calibrator tracks the rise better (0.097 in 2023) but rests on one year. We kept "all years" ([decision 0013](../docs/decisions/0013-calibration-platt-on-all-earlier-years.md)) and say plainly that the numbers are probably a little low.

## For the capstone
- The dashboard says: "the percentages are probably a little low, because flood reporting grows every year".
- Check this again on the test years and report it in Limitations.
- The ranking (which region to watch first) is not affected.

## Related
- [Calibration data must span all periods](calibration-data-must-span-all-periods.md)
- [Calibrate before applying a cost cut-off](calibrate-before-applying-a-cost-cutoff.md)
- [Probability calibration](../knowledge/probability-calibration.md)
