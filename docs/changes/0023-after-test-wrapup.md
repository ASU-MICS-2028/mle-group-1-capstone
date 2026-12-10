---
id: 0023
date: 2026-12-10
issue: "#7"
owner: Joseph
---
# 0023 · After the test: decisions accepted, dashboard on 2024–25, missed-flood analysis, next steps

## What we did
- **Decisions:** the team accepted all 14 decisions on 10 Dec, so 0001, 0003 and 0007–0014 are now marked Accepted, here and in the decisions README.
- **Dashboard (`app/app.py`):** reads `predictions_test.parquet` (2024–25, the frozen model), with the 2023 file as a fallback. Its notes now give the test numbers: 61% of flood weeks caught at about 4 regions a week, 6 of 17 in the sparser regions, about 1 warning in 6 followed by a flood, and calibration of 7% predicted vs 6.6% observed. The README run step now uses `final_test.py --verify`.
- **`src/test_misses.py`:** analysis of the 43 missed test flood weeks, after the test. It only counts and changes no model, rule or reported number.
- **`report/next_steps.md`:** what to build next, including which flood records are online and which need NADMO.

## Files
- `docs/decisions/*.md`, `docs/decisions/README.md`
- `app/app.py`, `README.md`
- `src/test_misses.py`, `learnings/tables/w06_test_misses.csv`, `learnings/missed-floods-came-without-local-rain.md`
- `report/next_steps.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Dashboard switch, miss script | Claude Code | Wrote the changes, ran the script, screenshotted the dashboard | Joseph: asked for both, reviews the PR |
| Note, next steps, this file | Claude Code | Drafted them from the saved tables; searched the web for which flood records are public | Joseph: checks the numbers and the sources |

No raw data rows were shown to the AI tool; it saw only counts and medians.
