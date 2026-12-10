---
id: 0011
date: 2026-12-04
issue: "#8"
owner: Liza
---
# 0011 · Derivations for the report (LO3), with numeric checks

## What we did
- `report/derivations.md`: report-ready derivations for §6 Methods. (1) Logistic regression, from log-odds and the Bernoulli likelihood to the gradient $X^T(p-y)$, the base-rate identity, convexity, L2 and separation, and how class weights shift every log-odds by $\log(w_1/w_0)$. (2) Decision-tree splits (Gini, entropy, and why not error rate with rare floods), pruning, and how random forests and LightGBM build on them. Each step is tied to our flood features.
- `src/derivation_checks.py`: 15 numeric checks, one per claim (finite-difference gradient, base rate, Hessian eigenvalues, class-weight shift, the Gini worked example, our split search vs scikit-learn). Trains on 2015–2022 only. Passes 15/15 on the synthetic table and on the real table. The real run caught a wrong expectation in our own check (weighted vs plain mean under balanced weights), which we fixed. Real numbers are now in the report: odds ×1.37 per 10 mm of 7-day rain; the best Gini cut is 68.2 mm (24.6% flood rate above it vs 4.8% below).
- Learning note on checking each derivation step against the library.
- 6 Dec (review fix from Joseph): §6.1 step 8 now says the ranking "changes little" under class weights, not "doesn't change", and explains why: the coefficients also move.

## Files
- `report/derivations.md`
- `src/derivation_checks.py`
- `learnings/tables/w07_derivation_checks.csv`, `learnings/results_index.md`
- `learnings/check-each-derivation-step-against-the-library.md`, `learnings/README.md`
- `plans/W07-derivations.md`, `plans/README.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Derivations text | Claude Code | Drafted `report/derivations.md` from the team's knowledge notes | Liza: work through each step by hand, explain it without notes, fill in ⟨real⟩ values |
| Check script | Claude Code | Wrote `src/derivation_checks.py`, ran it on the synthetic table | Liza: rerun on the real table; confirm every check passes |

No data rows were shown to the AI tool; it saw only printed summaries from the synthetic table.

## Decisions / learnings this produced
- learnings/check-each-derivation-step-against-the-library.md
