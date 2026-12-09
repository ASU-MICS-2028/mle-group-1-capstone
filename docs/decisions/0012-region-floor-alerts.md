---
id: 0012
status: Proposed
date: 2026-12-09
owner: Joseph (W09) · team to accept
issue: "#10"
---
# 0012 · Alerts: top 3 plus a per-region floor

## Context
The W05 alert rule warns the 3 highest-scoring regions each week. On 2023, the main model ([0010](0010-main-model-logistic-regression.md)) caught 40 of 63 flood weeks (64%) in the 8 denser regions but 1 of 28 (4%) in the 8 sparser ones. The proxy test shows why: the region columns and recent flood reports carry each region's news coverage, so rarely reported regions almost never reach the top 3 ([ethics pack](../../report/ethics_pack.md)).

## Options we tested (2023, [`w09_fairness_2023.csv`](../../learnings/tables/w09_fairness_2023.csv))
| Rule | Sparser 8 recall | All recall | Warnings per week | Share of warnings that were floods |
|---|---|---|---|---|
| Top 3 | 4% (1 of 28) | 45% | 3.0 | 26% |
| **Top 3 + region floor (90th percentile of the region's own training scores)** | **54% (15 of 28)** | **68%** | 4.7 | 26% |
| Top 5 | 21% (6 of 28) | 64% | 5.0 | 22% |

## Decision
Warn the top 3 regions, **and** any region whose score is above its own 90th percentile of training-year scores.

## Why
- It lifts the sparser regions from 4% to 54% recall without lowering the share of warnings that are real floods.
- Spending the same budget on a plain top 5 reaches only 21% there: more warnings alone don't fix the bias.
- The 90% level was fixed before scoring 2023, not tuned on it.

## Consequences
- About 1.7 more warnings a week; the dashboard (W10) shows them marked "unusual for this region".
- Check on the test years after the single W06 run, and report per region. If the floor's precision drops well below top 3's there, revisit.
