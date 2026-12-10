---
id: 0017
date: 2026-12-04
issue: "#11"
owner: Alice
---
# 0017 · Streamlit dashboard and officer guide (W10)

## What we did
- `app/app.py`: a Streamlit dashboard for a NADMO regional officer. It has:
  - a week picker;
  - the 3 regions to watch;
  - a map of the 16 regions coloured by calibrated risk, on a fixed 0–40% scale so a colour means the same in every week, with the watch regions outlined;
  - a ranked list;
  - "Why this week?": rain over 7 and 30 days against the region's normal for the month, the wettest day, and recent floods;
  - the region's risk each week, with reported floods marked;
  - plain caveats, and a table view.
- It reads `data/processed/predictions.parquet` from `src/calibrate.py`. With `-- --synthetic` (or `DASHBOARD_SYNTHETIC=1`) it uses made-up predictions and says so on screen.
- **Alert rule (added 9 Dec), [decision 0012](../decisions/0012-region-floor-alerts.md):** warn the top 3 each week, plus any region above its own 90th percentile of the raw model's training-year scores. `src/calibrate.py` now writes `above_floor` and `alert` columns, using `FLOOR_Q` from `src/fairness.py` so the rule lives in one place. The app marks the extra regions "unusual for this region": dashed outline on the map, orange bar, and a sentence in "Why this week?". Before this, it showed the top 3 only.
  - Check: on 2023, the dashboard's alerts reproduce W09's floor row exactly: 4.65 warnings a week, 62 of 91 flood weeks caught (68.1%), precision 25.6%; [`w09_fairness_2023.csv`](../../learnings/tables/w09_fairness_2023.csv). The saved calibration tables did not change.
  - Decision 0012 is still Proposed. If the team changes it, change `FLOOR_Q` in `src/fairness.py` or `TOP_K` in `src/calibrate.py`, rerun `src/calibrate.py`, and the dashboard follows.
  - An old `predictions.parquet` without the new columns stops the app with a message to rerun `src/calibrate.py`.
- Two bugs found by looking at it in a browser (with synthetic data only): the map filled the whole world, because GeoJSON outer rings run anticlockwise and d3 wants clockwise; and the bar labels were invisible in dark mode. Fixed with `shapely.orient_polygons` and a light theme in `.streamlit/config.toml`.
- Headless checks (`streamlit.testing`): no exceptions on synthetic or real predictions, including after changing the week and the region.
- `report/explainer.md`: a one-page guide for officers.
- `requirements.txt`: added `streamlit==1.68.0` and `altair==6.3.0`.

## Files
- `app/app.py`, `.streamlit/config.toml`, `report/explainer.md`, `requirements.txt`
- `src/calibrate.py` (the alert columns)
- `plans/W10-dashboard.md` (status In progress)

## How to run it
```sh
.venv/bin/python src/calibrate.py          # calibrates the main model, writes data/processed/predictions.parquet (~20 s)
.venv/bin/streamlit run app/app.py         # opens the dashboard (the first run downloads the region outlines)
```
No data? `.venv/bin/python src/calibrate.py --synthetic`, then `.venv/bin/streamlit run app/app.py -- --synthetic` shows it with made-up numbers. Until the test run, the dashboard shows 2023, predicted by a model trained on 2015–2022.

## For Joseph to add after merge (AGENTS.md rule 9)
- `README.md`: a "Run the dashboard" section with the commands above, and a link to `report/explainer.md` (the officer guide).
- `docs/changes/README.md`: `| [0017](0017-dashboard.md) | Streamlit dashboard and officer guide (W10) | #11 | Alice | 2026-12-04 |`
- `plans/README.md`: W10 status → In progress.

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| `app/app.py` | Claude Code | Designed and wrote the dashboard, tested it headless on both data files, screenshotted it with synthetic data only, fixed the map and theme bugs | Alice: run it on the real predictions, click through several rainy-season weeks, and check that the numbers match the "why" panel |
| Officer guide | Claude Code | Drafted `report/explainer.md` | Alice: check that the caveats match decisions 0010, 0011 and 0013 and read it as a NADMO officer would |
| Alert rule (9 Dec) | Claude Code | Added the decision 0012 rule to `src/calibrate.py` and the app, checked that its 2023 alerts match W09's table, tested the app headless on real and synthetic data, and updated the officer guide | Alice: open the dashboard and find a week with a dashed region; check that the guide's 68% / 54% / 1-in-4 match decision 0012; explain why the floor uses each region's own scores, without AI |
| Data handling | Claude Code | Looked at the dashboard only with made-up predictions; the real run was checked for errors only | Alice: confirm |
