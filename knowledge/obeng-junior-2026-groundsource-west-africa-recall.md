---
summary: A 2026 West Africa audit finds Groundsource records urban floods and misses remote ones, whatever their severity
type: source
tags: [source, labels, groundsource, news-label-bias, related-work, lo7]
sources: [Obeng Junior J et al. (2026), data deposit for "Evaluating the reliability of news-derived flood data in a data-sparse region: the case of West Africa", Zenodo, doi:10.5281/zenodo.20073065 (v1, MIT licence)]
---
# Groundsource misses remote floods in West Africa (Obeng Junior et al. 2026)

> **Read:** Liza, 5 Dec 2026 (the data deposit). We have read only the **data deposit** (its README and per-country recall table, 4 Dec 2026). We found no published paper or preprint. Cite it as a dataset/manuscript, and search again before the final report. The author list differs between the Zenodo page (Yuan, Huang, Liu) and the README (Yuan, Chen, Huang).

**What they did.** For 15 West African countries, 2018–2025, they took **171 verified floods from GDACS** and asked whether Groundsource recorded each one. Their main rule counts a match within 50 km and ±3 days.

**What they found.** Whether a flood is recorded depends on **where it happened, not how bad it was**. Every measure of how urban the location is predicts capture, but deaths and the number of people displaced don't. News data "under-represent remote and rural floods in a predictable, distance-dependent way".

**Ghana** (their `country_recall_clean.csv`): 24 reference floods; recall **0.71** within 25 km, **0.79** within 50 km and **0.88** within 100 km. That's among the higher rates in the region (Nigeria 0.78 within 50 km; Mali 0.00; Niger 0.33).

**Critique.** It measures **recall** only, so it can't tell us how many Groundsource events are false. GDACS itself lists large, severe floods, so recall for small urban flash floods (most of our labels) is untested. 24 Ghana floods is a small sample. The code is available only on request.

## For the capstone
- This is the closest existing work. **Novelty claim:** Groundsource has been *audited* in West Africa, including Ghana, but we found no one using it as a **training label for weekly forecasting** in Ghana.
- It supports our label caveat with evidence: our 0% flood weeks for Ahafo and 21.6% for Greater Accra are partly a coverage gap, not just a flood gap. Report per-region results separately (W09), and word the dashboard as "reported flood".

## Related
- [Groundsource dataset](groundsource-dataset.md)
- [News label bias](news-label-bias.md)
- [Disaggregated evaluation](disaggregated-evaluation.md)
