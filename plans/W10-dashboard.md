---
workstream: W10
issue: "#11"
owner: Alice (@thealiceiris)
status: Done
needs: none to build (uses the synthetic table); W06's saved model for the real scores
due: 2026-12-11
---
# W10 · Streamlit dashboard (the usable artefact, rubric F)

## Goal
For a NADMO regional officer: a map or list of the 16 regions with this week's risk, the rainfall behind it, and the alert threshold. It also says plainly that the label means *reported* floods and that a low score is not "safe".

## Outputs
- `app/app.py`, run with `streamlit run app/app.py`. It reads `table.parquet` and a saved model or a predictions file.
- A one-page plain-language explainer for the officer, `report/explainer.md`.

## Steps
- [x] Build against synthetic data: `streamlit run app/app.py -- --synthetic` (4 Dec).
- [x] Region map: geoBoundaries polygons, coloured by calibrated risk on a fixed 0–40% scale; the 3 watch regions outlined. (Uncertainty band not done yet.)
- [x] "Why this week": rain over 7 and 30 days against the region's normal for the month, wettest day, recent floods, and the region's risk each week with reported floods marked.
- [x] Real model: reads `data/processed/predictions.parquet` from `src/calibrate.py` (2023 for now). Run steps in [change 0017](../docs/changes/0017-dashboard.md); Joseph adds them to the README after merge.
- [x] Officer guide: [`report/explainer.md`](../report/explainer.md).
- [x] Alert rule from [decision 0012](../docs/decisions/0012-region-floor-alerts.md): top 3 plus the region floor, marked "unusual for this region" (9 Dec).
- [x] After the test run: show the latest weeks (2024–25 predictions, Joseph, #46).
- [x] Bar chart sorted highest first again; it had fallen back to A–Z ([change 0025](../docs/changes/0025-dashboard-bar-sort.md), 10 Dec).
- [x] Uncertainty band on the list and the region's weekly chart: a 90% range from 200 week-bootstrap refits of the frozen model on 2015–2023 (`src/uncertainty.py`, [change 0029](../docs/changes/0029-uncertainty-band.md), 10 Dec). Not on the map: one colour per region can't show a range.
- [x] Live at https://ghana-flood-warning-miink3gwpq-bq.a.run.app (Cloud Run, [decision 0015](../docs/decisions/0015-publish-dashboard-predictions.md), [change 0030](../docs/changes/0030-live-dashboard.md), 10 Dec).
