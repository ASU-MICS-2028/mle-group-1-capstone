---
id: 0013
date: 2026-12-04
issue: "#7"
owner: Alice
---
# 0013 · Four models on 2023, with and without land features (W06)

## What we did
- `src/models.py` runs four model families through the W05 harness: logistic regression (plain, L1, L2), random forest, LightGBM and an RBF SVM. Each runs on two feature sets: weather + where/when, and the same + the 7 land columns.
- Each family is tuned on its 2023 PR-AUC only (56 settings). The chosen settings are then scored on 2023 without the Akosombo weeks, on each year 2018–2023 trained on earlier years, and with one region left out. The three baselines are in the same table.
- Class imbalance: `class_weight="balanced"` everywhere, no resampling. The SVM is Platt-calibrated, with forward-in-time folds (`TimeSeriesSplit`), so it never calibrates on earlier weeks than it trained on.
- A guard makes every model call fail if a 2024–2025 week reaches it; the script checks the guard works before it starts. The test years were not touched.
- Setup checks: `baselines.py` reproduced the committed baseline tables byte for byte, and Joseph's random-forest example from issue #7 gave PR-AUC 0.284 and recall@3 0.451, as expected.
- The first run searched logistic C from 0.01 up. The best value was at the edge, so the grid was extended to 0.001 and rerun. The saved tables are from the second run.
- Result: logistic regression is best on 2023 (0.386) and on average across 2018–2023 (0.276), but the 95% ranges of all four overlap. Land never helps on 2023; it helps the tree models predict an unseen region (+0.04). Proposed as decisions 0010 and 0011.
- Runtime: about 10 minutes on a laptop, mostly the SVM.
- Install check: the first `uv pip install -r requirements.txt` hung silently twice. A clean install into an empty environment with no cache then finished in 26 s, and every package the code imports is pinned, so `requirements.txt` is unchanged. The README now says what to do if the install stalls.

## Files
- `src/models.py`
- `learnings/tables/w06_models.csv`, `w06_models_grid.csv`, `w06_models_rolling_origin.csv`, `w06_land_gain.csv`, `learnings/figures/w06_models_2023.png`
- `docs/decisions/0010-main-model-logistic-regression.md`, `docs/decisions/0011-land-features-not-in-main-model.md`
- `learnings/a-setting-tuned-on-one-year-can-break-on-others.md`, `learnings/land-features-help-only-unseen-regions.md`
- Indexes: `learnings/results_index.md`, `learnings/README.md`, `docs/decisions/README.md`, `docs/changes/README.md`; `plans/W06-model-comparison.md`, `plans/README.md`, `README.md` (Now box; install tip)

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| `src/models.py` | Claude Code | Wrote the script (features, grids, SVM calibration, test-year guard, figure), ran it on the synthetic table, then on the real one | Alice: rerun `python src/models.py` from a fresh clone and confirm the CSVs match; read `matrices()` and `make()` and explain each model's settings without AI |
| Setup checks | Claude Code | Reran the baselines (no diff) and Joseph's example (0.284) | Alice: check both numbers against issue #7 |
| Grid extension | Claude Code | Spotted that the best C was at the grid edge, probed smaller C, extended the grid and reran | Alice: confirm the 2018–19 collapse of L1 + land in `w06_models_rolling_origin.csv` |
| Decisions 0010, 0011, learning notes, this file | Claude Code | Drafted them from the saved tables; corrected two numbers after rechecking (grid size, Akosombo drop) | Alice: check every number in the tables against the CSVs; accept or change 0010 and 0011 at the clinic |
| Data handling | Claude Code | Only shapes, column names, counts and scores were printed; no data rows | Alice: confirm |
