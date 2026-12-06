---
workstream: W14
issue: "#15"
owner: Joseph (from Germain, 6 Dec)
status: Done
needs: W03 (land features) and W06 (best model) — explicit
due: 2026-12-04
---
# W14 · Add-on: does changing land add predictive value beyond rain?

## Goal
This was the team's original idea (F2 in the options report). Add built-up growth and land-cover change to the best model and measure the gain with CIs on the tune set.

## Caution
This shows association, not cause. Places that urbanise also get more news coverage, so a "land effect" could be a reporting effect. Say so plainly. Optional: drop it if the baselines run late.

## Result (6 Dec)
No value beyond rain: adding land change lowered 2023 PR-AUC slightly for the main model (−0.014, range −0.030 to 0.000) and clearly for the random forest (−0.023, range −0.049 to −0.001). See [the learning note](../learnings/land-change-adds-nothing-beyond-rain.md) and [change 0014](../docs/changes/0014-land-change-addon.md).
