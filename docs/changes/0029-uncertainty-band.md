---
id: 0029
date: 2026-12-10
issue: "#11"
owner: Joseph (W10 is Alice's; the band was the plan's one open item)
---
# 0029 · Dashboard uncertainty band

Number 0028 is kept for Liza's contribution statement, whose branch used 0027.

## What we did
- **`src/uncertainty.py`:**
  - resamples the 2015–2023 training weeks with replacement (all 16 regions of a week together);
  - refits the frozen model and its Platt calibration 200 times, and predicts 2024–25 again;
  - writes the 5th–95th percentile as `p_lo` and `p_hi`.
  - It runs in about 20 seconds.
  - **Self-check:** a refit without resampling reproduces the frozen predictions exactly.
- **What doesn't change:** the frozen risk, the ranking and the alerts all still come from `predictions_test.parquet`. No 2024–25 labels are used. The script allows predicting test weeks, as `final_test.py` does, but still asserts that training ends before 2024.
- **Dashboard (`app/app.py`):**
  - a thin line on each bar of the ranked list;
  - a shaded band on the region's weekly chart;
  - "Likely range (90%)" in the tooltips, the help text and the table view.
  - A caption says the band shows how sure the number is, not a second forecast.
  - The weekly chart's axis now shows month and year, since the chart spans 2024–25.
  - Without the band file, the dashboard looks as before.
  - Checked headless on the real and synthetic files: no errors.
- **Result:** the median width is 2.7 points and the 90th percentile 11.2. The high-risk regions have the widest bands; for example, Greater Accra in the week of 3 Jun 2024 is 85% (73–89%).

## Files
- `src/uncertainty.py`, `app/app.py`, `README.md`, `plans/W10-dashboard.md`, `learnings/results_index.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Script, dashboard change, this file | Claude Code | Wrote and ran them, ran the app headless and screenshotted it | Joseph: asked for the band, reviews the PR; Alice: owner of the dashboard, please look |

No raw data rows were shown to the AI tool; it saw only predicted probabilities for one example week.
