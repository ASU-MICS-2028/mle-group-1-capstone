---
summary: GloFAS couples a hydrological model with ensemble weather forecasts to warn of large river floods
type: source
tags: [source, flood, forecasting, related-work, lo7]
sources: [Alfieri L, Burek P, Dutra E, Krzeminski B, Muraro D, Thielen J, Pappenberger F (2013), GloFAS – global ensemble streamflow forecasting and flood early warning, Hydrol. Earth Syst. Sci. 17, 1161–1175, doi:10.5194/hess-17-1161-2013]
---
# GloFAS (Alfieri et al. 2013)

> **Read in full:** not yet by Liza. Checked against the full text by Claude Code (5 Dec 2026).

**What it is.** The Global Flood Awareness System, now part of Copernicus. ECMWF ensemble forecasts (VarEPS) give runoff through the HTESSEL land-surface model, and the **Lisflood** model routes it through rivers on a **0.1° grid (about 10 km)**. Warning thresholds for 2-, 5- and 20-year return periods come from a Gumbel fit to annual maxima of the model's own simulated discharge. Reporting points need an upstream area **larger than 4,000 km²**.

**What they found.** Over a two-year test, and in a case study of the 2010 Pakistan flood, it detected hazardous events in **large river basins up to a month ahead**. Skill depends most on getting the starting conditions and the model parameters right.

**Critique.** At 10 km and over 4,000 km² upstream, it covers large rivers only; Accra's drains are far smaller. Its thresholds come from simulated discharge, not observed impacts. The paper notes that in small basins the model's river network can differ from the real one.

## For the capstone
This is the physics-based reference point: our model is statistical and impact-labelled. GloFAS discharge could be a future feature for river-driven regions (Volta, Northern), but we didn't add it (time, and an account is needed).

## Related
- [Nearing et al. 2024](nearing-2024-flood-hub.md)
- [Existing flood tools](existing-flood-tools.md)
