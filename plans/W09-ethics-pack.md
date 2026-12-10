---
workstream: W09
issue: "#10"
owner: Joseph (from Germain, 6 Dec)
status: Done on 2023; test-year rows after the W06 run
needs: none for Datasheet and regulatory mapping; W06 for the fairness numbers and Model Card (explicit)
due: 2026-12-11
---
# W09 · Ethics and fairness review pack (LO5)

## Goal
The brief's pack:
- a Datasheet;
- a Model Card;
- disaggregated results by region (and urban/rural);
- a proxy analysis;
- a regulatory mapping;
- one concrete mitigation, tested.

## Steps
- [x] **Datasheet** for our region-week dataset (start now): motivation, composition, collection process, and the news-bias caveat. Use the W04 audit numbers when they land.
- [x] **Regulatory mapping:** NADMO Act 2016 (Act 927, verified; read its sections), Data Protection Act 2012 (Act 843) and data licences. Say what applies and what doesn't (there's no personal data).
- [x] **Fairness:** (done as denser 8 against sparser 8, plus per region) recall and calibration per region, comparing Greater Accra with the rural regions (Oti, Bono, Ahafo, Western North).
- [x] **Proxy test:** the main model has no land columns (0011), so we removed region and recent flood reports instead.
- [x] **Mitigation:** (region floor, decision 0012) test per-region thresholds or an alert floor so rural regions aren't always below the cut-off. Record the result as a decision.
- [x] **Model Card** for the final model, including "must not be used for" (e.g. justifying evictions).

## Read first
- [knowledge/flood-ethics-concerns.md](../knowledge/flood-ethics-concerns.md)
- [knowledge/datasheets-for-datasets.md](../knowledge/datasheets-for-datasets.md)
- [knowledge/model-cards.md](../knowledge/model-cards.md)

## Result
[report/ethics_pack.md](../report/ethics_pack.md). Sparser regions: 4% recall with top 3, 54% with the region floor, same precision. Still to do: per-region rows for 2024–2025 after the single test run.
