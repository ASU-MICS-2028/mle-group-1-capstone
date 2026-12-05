---
summary: Nearing et al. 2024 forecast river floods in ungauged basins up to 5 days ahead; Google Flood Hub's model
type: source
tags: [source, flood, forecasting, related-work, lo7]
sources: [Nearing G et al. (2024), Global prediction of extreme floods in ungauged watersheds, Nature 627, 559–563, doi:10.1038/s41586-024-07145-1 (open access, PMC10954541)]
---
# AI river-flood forecasting in ungauged basins (Nearing et al. 2024)

> **Read in full:** not yet by Liza. Checked against the full text by Claude Code (5 Dec 2026).

**What they did.** They trained an LSTM-based model on discharge records from gauged rivers worldwide, then predicted **extreme river discharge** in basins with no gauge. Only a few per cent of the world's watersheds have gauges, and they are sparsest in Africa.

**What they found.** Their reliability at a **5-day lead time** in ungauged basins is similar to or better than GloFAS's **same-day** nowcasts. The model runs Google Flood Hub's free warnings in more than 80 countries, including Ghana.

**Details from the full text.** 5,680 gauged watersheds. Skill is precision, recall and F1 for 1-, 2-, 5- and 10-year return-period events. The AI model was at least as good as GloFAS v4 at 65–76% of gauges. In Africa it lifted forecast skill "to be similar to what are currently available in Europe". The authors also say that "the comparison favours the GloFAS benchmark", and that the AI model is not better everywhere.

**Critique.** The target is **river discharge**, so the model says nothing direct about rain-driven flash flooding in city drains, which makes up most of Accra's reported floods. Its skill is measured against gauge records, which are thin in Africa. It forecasts discharge, not impact: whether anyone was flooded.

## For the capstone
This grounds our scope. We **don't compete with river forecasting**. We target the gap: weekly, all 16 regions, rain-driven, labelled by reported impact. A NADMO officer could use both. Since 2026 Google also uses Groundsource for urban flash-flood forecasts in Flood Hub, so say that this work exists and that ours is a small, transparent, regional version for one country.

## Related
- [Existing flood tools](existing-flood-tools.md)
- [GloFAS (Alfieri et al. 2013)](alfieri-2013-glofas.md)
