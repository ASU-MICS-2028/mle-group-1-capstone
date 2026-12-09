---
id: 0015
date: 2026-12-09
issue: "#10"
owner: Joseph (took over W09 from Germain, 6 Dec)
---
# 0015 · Ethics and fairness pack (W09)

## What we did
- `src/fairness.py` scores the main model's alerts per region on 2023, split into denser and sparser 8 by 2022 population density, with Wilson 95% ranges.
- Proxy test: the same model without region and recent flood reports.
- Mitigation test: top 3 plus a per-region floor (90th percentile of training scores), against top 3 and top 5.
- `report/ethics_pack.md`: results, datasheet, model card, regulatory mapping and harm analysis.

## Files
- `src/fairness.py`
- `learnings/tables/w09_fairness_2023.csv`
- `report/ethics_pack.md`
- `learnings/rare-reporting-regions-get-almost-no-alerts.md`
- `docs/decisions/0012-region-floor-alerts.md`
- `plans/W09-ethics-pack.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Analysis script | Claude Code | Wrote `fairness.py` on the W05 harness and W06 model, and ran it | Joseph: checked the group split and the floor rule |
| Pack and decision | Claude Code | Drafted the pack, decision 0012, the learning note and this file | Joseph: checked numbers against the CSV and the licence and Act claims |

No raw data rows were shown to the AI tool; it saw only per-region counts and scores.

## Decisions / learnings this produced
- docs/decisions/0012-region-floor-alerts.md (Proposed)
- learnings/rare-reporting-regions-get-almost-no-alerts.md
