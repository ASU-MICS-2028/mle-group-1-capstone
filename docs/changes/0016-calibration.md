---
id: 0016
date: 2026-12-04
issue: "#7"
owner: Alice
---
# 0016 · Calibration of the main model, and the dashboard's predictions file (W06)

## What we did
- `src/calibrate.py` compares 7 ways of making the main model's probabilities honest: none, an unweighted model, the analytic prior shift, Platt and isotonic, each fitted on all earlier years or on the last year only.
- Every option is a fit_predict that calibrates from the training years alone. The calibrator learns from out-of-sample scores: each year is scored by a model trained on the years before it. Each option is scored on 2020, 2021, 2022 and 2023. The 2024–2025 test years were not touched.
- Result: Brier 0.173 → 0.063. Platt "all years" and "last year" tie (0.0634 vs 0.0631), and we chose "all years" ([decision 0013](../decisions/0013-calibration-platt-on-all-earlier-years.md)). Every option runs low in 2022–23 because reports grow each year ([learning](../../learnings/reporting-drift-makes-calibrated-probabilities-run-low.md)).
- The script first chose automatically by lowest Brier, which picked "last year" by 0.0003. It now uses a fixed choice recorded in decision 0013, and still prints which option had the lowest Brier.
- It writes `data/processed/predictions.parquet` (not committed): 2023, 832 region-weeks, raw and calibrated probability, rank in week, the rain behind it, and the region's normal rain for the month.
- `src/models.py`: `make()` takes `class_weight=None` for the unweighted option. Default behaviour unchanged.

## Files
- `src/calibrate.py`, `src/models.py`
- `learnings/tables/w06_calibration.csv`, `w06_calibration_reliability_2023.csv`, `learnings/figures/w06_calibration.png`
- `docs/decisions/0013-calibration-platt-on-all-earlier-years.md`, `learnings/reporting-drift-makes-calibrated-probabilities-run-low.md`
- `plans/W06-model-comparison.md` (calibration step ticked)

## For Joseph to add after merge (AGENTS.md rule 9)
- `docs/decisions/README.md`: `| [0013](0013-calibration-platt-on-all-earlier-years.md) | Calibration: Platt scaling fitted on every earlier year | Proposed | 2026-12-04 |`
- `docs/changes/README.md`: `| [0016](0016-calibration.md) | Calibration of the main model, and the dashboard's predictions file | #7 | Alice | 2026-12-04 |`
- `learnings/README.md`, under "Results worth remembering" (count goes up by one): `| [Reporting drift makes calibrated probabilities run low](reporting-drift-makes-calibrated-probabilities-run-low.md) | Every calibration option under-predicted 2022–23 (e.g. 8.5% vs 10.9%) because flood reports grow each year |`
- `learnings/results_index.md`: `| [tables/w06_calibration.csv](tables/w06_calibration.csv) · [figures/w06_calibration.png](figures/w06_calibration.png) · [tables/w06_calibration_reliability_2023.csv](tables/w06_calibration_reliability_2023.csv) | 7 calibration options for the main model, scored on 2020–2023 each trained on earlier years. Mean Brier: raw 0.173, Platt (all years) 0.0634, Platt (last year) 0.0631, isotonic 0.064, prior shift 0.066, unweighted 0.067. All run low in 2023 (Platt all: 0.085 vs rate 0.109) | W06 | 2026-12-04 |`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| `src/calibrate.py` | Claude Code | Wrote the options, the out-of-sample calibration and the figure, tested on synthetic data, ran it on the real table | Alice: rerun `python src/calibrate.py` and confirm the CSV matches; explain Platt scaling and why the calibrator only sees earlier years, without AI |
| Choice of option | Claude Code | Saw the top two tie, proposed the tie-break from the Prosit 2 learning, and fixed the choice in code | Alice: accept or change decision 0013 |
| Decision 0013, learning note, this file | Claude Code | Drafted from the saved tables and checked every number against the CSV | Alice: spot-check the tables |
| Data handling | Claude Code | Printed only scores and aggregate rates; no data rows | Alice: confirm |
