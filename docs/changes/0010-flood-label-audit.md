---
id: 0010
date: 2026-12-03
issue: "#5"
owner: Germain
---
# 0010 · Flood-label audit and satellite comparison

## What we did

- Recorded public-source corroboration for a 100-record stratified Ghana sample. The Ghana file lacks the original article URLs, so the review has 27 corroborated records and 73 unclear records.
- Saved aggregate regional results and confidence intervals. The weighted estimate measures corroboration by this review.
- Compared the Global Flood Database footprint for the September 2018 event with Groundsource region-weeks and proposed retaining the current label rule.

## Files

- [Hand-check aggregates](../../learnings/tables/w04_hand_check_summary.csv)
- [Satellite comparison](../../learnings/tables/w04_satellite_matches.csv)
- [Results index](../../learnings/results_index.md)
- [Learning note](../../learnings/public-sources-corroborate-some-flood-labels.md)
- [Decision 0009](../decisions/0009-retain-label-rule-after-audit.md)
- `src/w04_sample.py`, `src/w04_summarize.py`, and `src/w04_satellite.py`

## AI use

| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Sampling and public-source review | OpenAI Codex | Wrote the reproducible sampling and workbook scripts, searched public reports using grouped region-week queries, and recorded corroboration decisions. | A separate blind 20-record human review is pending. |
| Aggregate analysis and satellite comparison | OpenAI Codex | Computed weighted and regional intervals and compared the published flood footprint with project labels. Reran both calculations and reconciled the totals. | Joseph independently recomputed the weighted 31.6% rate in PR #28. |
| Documentation | OpenAI Codex | Drafted the learning note, proposed decision, and AI-use declaration. | Review of the decision and report wording requested. |

No private data was uploaded. The row-level audit workbook and inputs remain local. This change contains scripts, aggregate results, and documentation.
