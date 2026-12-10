---
id: 0008
status: Accepted
date: 2026-12-03
owner: Joseph (W03) · team to accept
issue: "#4"
---
# 0008 · Land features: hold the last observed value forward, never interpolate

## Context
GHSL built-up comes in 5-year epochs (2005, 2010, 2015, 2020; 2025 and 2030 are projections). WorldPop GP 100 m stops at 2020. The table needs a value for every year from 2014 to 2024, because `build_table.py` joins week w to year(w) − 1.

## Options
1. **Interpolate** between epochs (2017 = 60% of 2015 + 40% of 2020). Smooth, but 2017 then uses the 2020 epoch, which describes the future.
2. **Hold forward:** each year uses the latest epoch at or before it. Steps every 5 years, but never looks ahead.
3. Use the projected epochs or WorldPop's R2025A projections. Fills the gaps with modelled values, not observations.

## Decision
Option 2. `builtup_share` and `builtup_growth_5y` use the latest GHSL epoch ≤ year (2014 → 2010, 2015–2019 → 2015, 2020–2024 → 2020). `pop_density_per_km2` uses WorldPop for 2014–2020 and holds 2020 for 2021–2024. No projected epoch is used.

## Why
- The project's first rule is no time leakage ([0004](0004-temporal-split.md)). Interpolation leaks a little of the future into every year between epochs.
- The values move slowly (Greater Accra built-up 9.9% → 10.7% → 11.2% across epochs), so the steps cost little.
- Caveat we accept: each GHSL epoch was itself produced years later (P2023A), from imagery of that year. It describes the past correctly, but a forecaster in 2016 could not have had it. Say so in the limitations.

## Consequences
- The checks in `src/static_features.py` assert that 2015 = 2019 and 2020 = 2024 for built-up, and 2020 = 2024 for population.
- Dynamic World starts in June 2015, so it cannot fill 2014; it lives in `landcover.parquet` for W14, not in the main table.
