---
id: 0014
date: 2026-12-06
issue: "#15"
owner: Joseph (took over W14 from Germain, 6 Dec)
---
# 0014 · Land-change add-on (W14): no value beyond rain

## What we did
- `src/land_change.py` adds four land-change features (one-year Dynamic World built, tree and crop change; five-year GHSL built-up growth) to the W06 main model and the W06 random forest, and compares with and without on the same resampled 2023 weeks, on 2023 without the Akosombo weeks, and rolling origin 2019–2023.
- Both versions train from 2017, the first year a one-year Dynamic World change exists. Every feature uses years before the week (self-check in the script).
- Result: no gain. Logistic regression −0.014 PR-AUC (−0.030 to 0.000); random forest −0.023 (−0.049 to −0.001). Land change stays out of the main model.

## Files
- `src/land_change.py`
- `learnings/tables/w14_land_change.csv`: paired 2023 comparison, with and without the Akosombo weeks
- `learnings/tables/w14_land_change_rolling_origin.csv`: PR-AUC per year 2019–2023, with and without land change
- `learnings/land-change-adds-nothing-beyond-rain.md`
- `plans/W14-land-change-addon.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Analysis script | Claude Code | Wrote `land_change.py` on top of the W06 models and the W05 harness, and ran it | Joseph: read the feature construction and the result table |
| Write-up | Claude Code | Drafted the learning note, plan update and this file | Joseph: checked the numbers against the CSV |

No raw data rows were shown to the AI tool; it saw only shapes and scores.

## Decisions / learnings this produced
- learnings/land-change-adds-nothing-beyond-rain.md (confirms decision 0011)
