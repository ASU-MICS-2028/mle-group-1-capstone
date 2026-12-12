---
id: 0015
status: Accepted
date: 2026-12-10
owner: Joseph (PM), for the team
issue: "#11"
---
# 0015 · Publish the dashboard's two prediction files, so the dashboard can run live

## Context
The dashboard (W10) ran only on a laptop with the data built. For the presentation we want a live link anyone can open. Its host builds from the repo, and the dashboard needs two files from `data/processed/`. [Decision 0005](0005-public-repo-and-data-handling.md) keeps `data/` out of the public repo.

## Options we tested
| Option | What it means | Verdict |
|---|---|---|
| Publish only the two prediction files in `app/data/` | 158 KB of model outputs. `data/` stays ignored | **Chosen** |
| A separate private repo for the live app | 0005 untouched, but the app's code would live in two places | Not chosen: more to keep in step |
| Keep it local only | No live demo | Not chosen |

## Decision
Commit exactly two files to `app/data/`. Everything else in 0005 stands: `data/` stays ignored, and no raw data, source files or personal data are committed.

| File | Size | What it holds |
|---|---|---|
| `predictions_test.parquet` | 123 KB | 1,680 rows: the frozen model's calibrated risk per region and week for 2024–25, the raw score, the rank, the alert, the rain and soil-moisture features behind it, the region's normal rain, and the reported-flood flag |
| `predictions_test_band.parquet` | 35 KB | The 90% uncertainty band per row ([change 0029](../changes/0029-uncertainty-band.md)) |

Both are rebuilt by `python src/final_test.py --verify` and `python src/uncertainty.py`, then copied into `app/data/`.

The live app runs on Google Cloud Run. The project ID is not written in the repo; it lives only in the deploy command.

## Why
- **The files are derived outputs, not source data**, and they hold no personal information: the rows are regions and weeks.
- **The licences allow it with credit.** The reported-flood flag comes from Groundsource (CC BY 4.0). Rain is from CHIRPS (public domain) and soil moisture from ERA5-Land (Copernicus licence, attribution). The credits stay in `data/README.md` and in the dashboard.
- **Marking:** the dashboard is rubric F, and a working link is easier to assess than a screenshot.

## Consequences
- If the test predictions are ever rebuilt, copy them into `app/data/` again and redeploy.
- **The 0005 rule still holds for everything else.**
