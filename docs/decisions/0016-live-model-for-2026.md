---
id: 0016
status: Accepted
date: 2026-12-10
owner: Joseph (PM), for the team
issue: "#58"
---
# 0016 · A live model for 2026: refit on 2015–2025 without recent floods, updated every Monday

## Context
After the rehearsal, the team asked for predictions people can use now. The dashboard stopped at December 2025 because the table did: the labels and the test years ended there. Two facts set the limits:
- **The news labels (Groundsource) end on 3 Feb 2026.** A 2026 week cannot know whether its region flooded in the past 4 weeks, which is one of the model's features (`floods_prev_4w`).
- **CHIRPS rain, the source the model learned from, arrives about 5 weeks late** (31 Oct 2026 on 10 Dec). NASA IMERG arrives a day late, and ERA5-Land soil moisture about a week late.

## Options we tested
| Option | What it means | Verdict |
|---|---|---|
| The frozen model, recent floods set to 0 | No refit | Not chosen: "no floods" is a false value, not a missing one ([learning](../../learnings/missing-is-not-zero.md)) |
| **Same specification without `floods_prev_4w`, refit on 2015–2025** | One feature fewer, every labelled week used | **Chosen** |
| Wait for a live label feed | Keep the feature | Not chosen: none exists for Ghana |

What dropping the feature costs, each year 2018–2023 trained on the years before it ([`w16_no_history.csv`](../../learnings/tables/w16_no_history.csv)):

| | Mean PR-AUC | Mean recall@3 | 2023 PR-AUC | 2023 recall@3 |
|---|---|---|---|---|
| With recent floods (frozen spec) | 0.276 | 46.0% | 0.386 | 45.1% |
| Without (live) | 0.258 | 45.2% | 0.273 | 30.8% |

Small on average; large in 2023, when the Akosombo spill flooded Volta for weeks in a row and "it flooded last week" was the best clue.

## Decision
- **Model:** logistic regression, L2, C = 0.001, balanced weights, rain + soil moisture + month + region ([0010](0010-main-model-logistic-regression.md)), Platt on every earlier year from 2018 ([0013](0013-calibration-platt-on-all-earlier-years.md)), alerts = top 3 + region floor at the 90th percentile ([0012](0012-region-floor-alerts.md)). Only `floods_prev_4w` is removed.
- **Trained on 2015–2025.** The 2024–25 test was run once and its results stand ([0014](0014-operating-point-frozen.md)); those weeks are now training data. No 2026 week is used for fitting.
- **Rain:** CHIRPS where it exists. After CHIRPS's last day, IMERG, rescaled to CHIRPS by region and calendar month from their 2015–2025 monthly totals ([`w16_imerg_scaling.csv`](../../learnings/tables/w16_imerg_scaling.csv)). Those weeks are marked provisional and rescored with CHIRPS once it arrives. Soil moisture carries its last value forward for at most 14 days.
- **Uncertainty:** 200 week-bootstrap refits, as in [change 0029](../changes/0029-uncertainty-band.md).
- **Weekly update:** a Cloud Run job reruns `src/live.py` every Monday at 06:00 Accra time and writes to a private bucket the dashboard reads ([`deploy/weekly_job.sh`](../../deploy/weekly_job.sh)).
- **Published:** `app/data/live_model.json` (the fitted weights, Platt terms, region floors and monthly rain normals; no data rows) and `app/data/predictions_live.parquet` (the 2026 predictions), under the same terms as [0015](0015-publish-dashboard-predictions.md).

## Why
- The specification was chosen and tested before 2026; only the feature that 2026 cannot supply is dropped.
- **IMERG is a fair stand-in for the newest weeks:** on the 43 weeks of 2026 that both cover, scoring with IMERG instead of CHIRPS moved the risk by 2 points on average, kept 82% of the top-3 places and gave the same warning 91% of the time ([`w16_imerg_check.csv`](../../learnings/tables/w16_imerg_check.csv)).
- **A first look at unseen floods:** in June–July 2026 the live model warned all 6 region-weeks with a documented flood (Greater Accra rank 1, Central and Volta rank 2, Western through the floor) ([`w16_june_2026_check.csv`](../../learnings/tables/w16_june_2026_check.csv)). That is a case check, not a score: there are no labels to count false alarms.

## Consequences
- 2026 scores have no "recent floods" input, so after a run of floods (a dam spill) the live model will rank that region lower than the frozen one would have.
- In very wet weeks the region floor warns many regions (8–10 in mid-June 2026). The list is then less selective.
- When a new Groundsource release adds 2026 labels, score 2026 properly and consider restoring `floods_prev_4w`.
