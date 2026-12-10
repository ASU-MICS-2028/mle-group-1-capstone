---
workstream: W06
issue: "#7"
owner: Alice; finished by Joseph (from 10 Dec)
status: Done
needs: W05 harness (explicit). W01 + W02 real data for final numbers; can start tuning code on the synthetic table now.
due: 2026-11-27
---
# W06 · Compare at least 4 models

## Goal
Compare logistic regression (plain, and with L1/L2), random forest, LightGBM and SVM against the baselines. Use the W05 harness, tune on 2023, and calibrate. The brief needs at least 4 models by Week 12.

## Steps
- [x] One script for all four families, through `src/evaluate.py`: [`src/models.py`](../src/models.py) (4 Dec, change [0013](../docs/changes/0013-model-comparison.md)).
- [x] Class weights, no resampling. Calibration so far: the SVM is Platt-calibrated; the others report Brier and mean probability (logistic means 0.40 against a 0.11 flood rate, so it needs calibrating).
- [x] All results in one table with CIs ([`w06_models.csv`](../learnings/tables/w06_models.csv)), with and without land. Winner proposed: [decision 0010](../docs/decisions/0010-main-model-logistic-regression.md); land: [decision 0011](../docs/decisions/0011-land-features-not-in-main-model.md). Team to accept at the clinic, Fri 4 Dec.
- [x] Calibrate the chosen model on held-out years, and check the reliability curve: Platt on every earlier year ([decision 0013](../docs/decisions/0013-calibration-platt-on-all-earlier-years.md), [`src/calibrate.py`](../src/calibrate.py)). Brier 0.173 → 0.063; still a little low in the latest years (drift).
- [x] (10 Dec, Joseph: [decision 0014](../docs/decisions/0014-operating-point-frozen.md), top 3 + region floor) Choose the alert budget and threshold with the cost of errors ([knowledge/flood-cost-of-errors.md](../knowledge/flood-cost-of-errors.md)), and record that as a decision.
- [x] (10 Dec, Joseph: [result](../learnings/test-years-beat-rain-baselines-not-clearly-seasonal.md)) Run the test on 2024–2025 **once**, at the end (Sat 5 Dec), and save it. Also rerun with the intersects + drop > 500 km² labels ([decision 0007](../docs/decisions/0007-label-rule.md)).
- [x] Diagnostics (10 Dec, Joseph): calibration curve (0013), PR curve and recall by month ([figure](../learnings/figures/w06_diagnostics_2023.png)), coefficients, errors by region (W09).

## Read first
The supervised-learning notes in [knowledge/README.md](../knowledge/README.md).
