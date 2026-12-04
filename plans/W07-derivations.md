---
workstream: W07
issue: "#8"
owner: Liza (@lnaikins)
status: In progress
needs: none
due: 2026-12-04
---
# W07 · Derive two methods we use (LO3)

## Goal
Report-ready derivations of **logistic regression** (from maximum likelihood to the gradient, and how class weights change it) and **decision-tree splits** (Gini/entropy, then how random forests and boosting build on them). Write them in LaTeX/Markdown, ready for the report's Methods section.

## Steps
- [x] Start from [knowledge/logistic-regression-derivation.md](../knowledge/logistic-regression-derivation.md) and [knowledge/decision-tree-split-derivation.md](../knowledge/decision-tree-split-derivation.md), which are already written for Prosit 2.
- [x] Link each step to our flood features: what the coefficient on `rain_7d_mm` means in odds.
- [ ] Each member reads both and can explain them without notes. The defence will ask.
- [x] Output: `report/derivations.md`, plus a learning note ([check each derivation step against the library](../learnings/check-each-derivation-step-against-the-library.md)).
- [x] Numeric check of every step: `python src/derivation_checks.py` (15/15 on synthetic).
- [x] Run the checks on the real `table.parquet` (15/15), fill in the real values, and add the CSV to `learnings/results_index.md`.
- [ ] Each member reads both derivations and can explain them without notes.
