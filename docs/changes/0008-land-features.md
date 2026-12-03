---
id: 0008
date: 2026-12-03
issue: "#4"
owner: Joseph (took W03 from Alice so she can focus on models and the dashboard)
---
# 0008 · Land and terrain features (W03)

## What we did
- `src/static_features.py` pulls from Earth Engine, per region: elevation and slope (Copernicus DEM), surface-water share (JRC), river density (HydroSHEDS), built-up share and its 5-year growth (GHSL), population density (WorldPop). It writes `static.parquet` keyed on region and year 2014–2024, and `landcover.parquet` (Dynamic World built, trees, crops, water, 2015–2024) for W14.
- Years between GHSL epochs and after WorldPop's last year hold the last value forward ([decision 0008](../decisions/0008-land-features-hold-forward.md)).
- Self-checks: 16 × 11 rows, no gaps, Greater Accra highest built-up (11%) and density (~1,480/km²), Savannah lowest density, Lake Volta regions top water share, no future epoch used.
- `build_table.py` already joined `static.parquet` by previous year, so the table grows from 14 to 21 columns with no code change. The baseline tables are unchanged byte for byte.
- River density came out nearly equal across regions (about 0.2 km/km²). It is documented as low-signal, not dropped.

## Files
- `src/static_features.py`, `data/README.md`, `docs/decisions/0008-land-features-hold-forward.md`
- `learnings/tables/static_features_2024.csv`, `learnings/results_index.md`, `plans/W03-land-and-terrain-features.md`, `plans/README.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Extraction and checks | Claude Code | Chose sources, wrote the script and checks, ran it on Earth Engine | Joseph: rerun `python src/static_features.py`; check the region values look right |
| Docs and decision | Claude Code | Wrote the columns, sources, decision 0008 and this file | Joseph: accept or change decision 0008 |
