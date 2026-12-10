---
id: 0022
date: 2026-12-10
issue: "#7"
owner: Joseph (took over W06 from Alice, 10 Dec)
---
# 0022 · Operating point, diagnostics and the single test run (W06)

## What we did
- **`src/operating_point.py`** (2023 only):
  - five alert rules with their cost for cost ratios 5, 10 and 20;
  - coefficients, recall by month, and the precision-recall curve.
- **Decision 0014:** froze the model, calibration and alert rule, committed before the test.
- **`src/final_test.py`:** dry-run on the synthetic table, then run once on 2024–2025.
  - It lifts the test guard in this one script only, and refuses to run again once its result file exists.
  - The label-robustness rebuild was checked first: it reproduces the main table exactly.
- **`src/test_paired.py`:** compares the frozen model with each baseline on the same resampled test weeks, from the saved predictions.

## Files
- `src/operating_point.py`, `src/final_test.py`, `src/test_paired.py`
- `docs/decisions/0014-operating-point-frozen.md`
- `learnings/tables/`:
  - `w06_operating_point_2023.csv`
  - `w06_coefficients.csv`
  - `w06_recall_by_month_2023.csv`
  - `w06_test_2024_2025.csv`
  - `w06_test_alerts.csv`
  - `w06_test_paired.csv`
  - `w09_fairness_test.csv`
- `learnings/figures/w06_diagnostics_2023.png`
- `learnings/test-years-beat-rain-baselines-not-clearly-seasonal.md`
- `data/processed/predictions_test.parquet` (not committed): the dashboard's file for 2024–2025.

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Scripts | Claude Code | Wrote the three scripts, dry-ran the test on synthetic data, checked the label rebuild, then ran the test once | Joseph: chose the floor over the cost threshold; approved running the test |
| Decision, note, this file | Claude Code | Drafted them from the saved tables | Joseph: checked the numbers against the CSVs |

No raw data rows were shown to the AI tool; it saw only scores and counts.
