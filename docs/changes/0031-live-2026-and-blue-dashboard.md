---
id: 0031
date: 2026-12-10
issue: "#58"
owner: Joseph
---
# 0031 · Predictions up to this week (2026), a weekly update, and the dashboard in blue

## What we did
- **Measured the cost of the live model's missing feature** (`src/w16_no_history.py`): without recent floods, mean PR-AUC over 2018–2023 falls from 0.276 to 0.258; on 2023 from 0.386 to 0.273 ([decision 0016](../decisions/0016-live-model-for-2026.md)).
- **`src/live.py`** fits the live model on 2015–2025 and exports it to `app/data/live_model.json` (201 members: the main fit and 200 bootstrap refits). It then fetches 2026 rain and soil moisture from Earth Engine and scores every week from 5 Jan 2026 to this week.
  - Self-checks: the exported model reproduces the project's scikit-learn pipeline (`calibrate.calibrated`) to 1e-9, and the file scores the same as the model in memory.
  - `src/live_score.py` does the scoring with numpy only, so the job and the dashboard need no scikit-learn.
- **IMERG for the newest weeks:** rescaled per region and month to CHIRPS (`w16_imerg_scaling.csv`; factors near 1 in the rainy season). Checked against CHIRPS on 43 weeks of 2026 (`src/w16_imerg_check.py`): risk differs by 2 points on average, warnings agree 91% of the time.
- **June 2026 check** (`src/w16_june_check.py`): all 6 documented flood region-weeks were warned. Greater Accra ranked 1 in the week of the 29 June floods, Central 2 in mid-June, and Volta 2 in July. Western was warned through the floor in a week when 10 regions were warned.
- **Small generalisations, no change to results:** `weather.weekly` takes the weeks to compute, and `calibrate.base`, `out_of_sample` and `calibrated` take the feature list. `python src/final_test.py --verify` still matches the saved test run, and `predictions_test.parquet` is byte-identical.
- **Dashboard:** a "2026 (live)" view, the default, next to the 2024–25 test view. It has a provisional badge for IMERG weeks, the date of the last update, and soil wetness in place of the recent-floods count. The theme is now blue (`#1D5FAE` top 3, amber `#E8913A` unusual for the region); the pair passes the colour-blindness check (ΔE 30).
- **Weekly job:** the same image runs `python src/live.py --out gs://…`. `deploy/weekly_job.sh` sets up the service account, Earth Engine access, a private bucket, the Cloud Run job and a Monday 06:00 schedule, and points the dashboard at the bucket.

## Files
- New: `src/live.py`, `src/live_score.py`, `src/w16_no_history.py`, `src/w16_imerg_check.py`, `src/w16_june_check.py`, `deploy/weekly_job.sh`, `app/data/live_model.json`, `app/data/predictions_live.parquet`, `learnings/tables/w16_*.csv`, decision 0016, plan W16, a learning note.
- Changed: `app/app.py`, `.streamlit/config.toml`, `app/requirements.txt`, `Dockerfile`, `.gcloudignore`, `src/weather.py`, `src/calibrate.py`, `README.md`, `data/README.md`.

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Live model, checks and job | Claude Code | Wrote the scripts and self-checks, ran them on Earth Engine, wrote decision 0016 | Joseph: chose the extension (up to this week, updated weekly) and approved the plan; reads the decision |
| June 2026 sources | Claude Code, web search | Found and read the NADMO figures in Citi Newsroom and Graphic Online | Joseph: the slide quotes each figure with its source |
| Dashboard | Claude Code | Added the live view and the blue theme, screenshotted the week of 22 June 2026 | Joseph: open the live link |

Only aggregates and the model's own outputs were shown to the AI; no data rows.
