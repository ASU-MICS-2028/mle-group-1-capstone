# Data: where it comes from (the data itself is never committed)

The repo is public, so this folder is gitignored and only this note is committed ([decision 0005](../docs/decisions/0005-public-repo-and-data-handling.md)). Anyone can rebuild every file from the instructions below.

```
data/raw/         downloads, untouched
data/interim/     per-source tables (e.g. region-mean daily rain)
data/processed/   region-week files from decision 0003 (labels, weather, static, table)
```

## Quick start: download the built tables

You can skip the 667 MB Groundsource download and the Earth Engine setup. The built files are in the team Google Drive: **[final project → data](https://drive.google.com/drive/folders/1dR6fG05fACSeCf_11TTVHr6ED-e9oJYv)** (team members only; ask Joseph for access).

1. Download the `processed` and `interim` folders.
2. Put them inside this `data/` folder, so you end up with `data/processed/table.parquet`.
3. Run steps 4 and 5 of [Reproduce it](../README.md#reproduce-it): `build_table.py`, `evaluate.py` and `baselines.py`, then `git diff --stat learnings/tables/`. No difference means your setup matches ours.

`table.parquet` is the main table: one row per region per week, with the flood label, the rain features and the land features.

| File | What it holds |
|---|---|
| `processed/table.parquet` | The model table: labels + weather + land + region and month (9,184 rows, 21 columns) |
| `processed/labels.parquet` | Flood label per region-week ([decision 0007](../docs/decisions/0007-label-rule.md)) |
| `processed/weather.parquet` | Rain and soil-moisture features per region-week |
| `processed/static.parquet` | Terrain, water, built-up and population per region and year |
| `processed/landcover.parquet` | Dynamic World land-cover shares per region-year, 2015–2024 (W14 only) |
| `processed/weather_forecast_experiment.parquet` | Rain during the week itself, for the forecast experiment only |
| `interim/groundsource_ghana.parquet` | The 2,725 Groundsource flood events in Ghana, with their regions |
| `interim/weather_daily.parquet` | Daily rain and soil moisture per region |

Built on 23 Nov 2026 from the code in PRs #17–#19; `static.parquet`, `landcover.parquet` and the 21-column `table.parquet` added on 3 Dec 2026 (W03). If the code changes, Joseph rebuilds and replaces these files.

## Full rebuild from the original sources

Run these in order from the repo root. A full rebuild takes about 30 minutes, mostly the Groundsource download.

1. **Clear old outputs.** `labels.py` and `weather.py` reuse cached files, so a rebuild on top of the quick start would quietly reuse them:
   `rm -rf data/interim data/processed`
2. **Regions:** `.venv/bin/python src/regions.py`. This downloads a pinned geoBoundaries snapshot and checks its MD5.
3. **Groundsource** (667 MB):
   ```sh
   mkdir -p data/raw/groundsource
   curl -L -C - -o data/raw/groundsource/groundsource_2026.parquet "https://zenodo.org/records/18647054/files/groundsource_2026.parquet?download=1"
   md5 data/raw/groundsource/groundsource_2026.parquet   # Linux: md5sum. Must be cd1b5de6508f7aad8e1d1d0dd4cecea6
   ```
   If the download stops early, run the same `curl` again; `-C -` resumes it.
4. **Labels:** `.venv/bin/python src/labels.py --compare`. The first run reads all 2.6 million events and needs about 6 GB of free memory.
5. **Weather** (Google Earth Engine):
   - Ask Joseph for the Earth Engine project ID and to add your Google account to the project. We keep the ID out of this public repo.
   - `cp .env.example .env`, then put the ID after `EE_PROJECT=` in `.env` (git ignores `.env`).
   - `.venv/bin/earthengine authenticate --auth_mode=localhost` and sign in with the Google account Joseph added.
   - `.venv/bin/python src/weather.py`. The first run pulls about 11 years of daily data, one quarter at a time, and caches it.
   - `.venv/bin/python src/static_features.py`. Land and terrain features, about 5 minutes; same Earth Engine setup.
6. **Table, checks and baselines:** steps 4 and 5 of [Reproduce it](../README.md#reproduce-it).

Steps 4 and 6 rewrite files in `learnings/tables/` and `learnings/figures/`. Use `git diff` to compare them with the committed versions. A fresh-clone test on 28 Nov 2026 reproduced the labels and all baseline tables byte for byte ([learning note](../learnings/fresh-clone-test-reproduced-the-results.md)).

## Published exception
Derived files are committed in `app/data/` so the dashboard can run live: `predictions_test.parquet` and `predictions_test_band.parquet` ([decision 0015](../docs/decisions/0015-publish-dashboard-predictions.md)), and `live_model.json` and `predictions_live.parquet` ([decision 0016](../docs/decisions/0016-live-model-for-2026.md)): the live model's fitted weights, region floors and monthly rain normals, and its 2026 predictions. Nothing else from `data/` is committed.

## Sources
Whoever adds a source fills in its row: version or date, and the fetch command or script.

| Source | Used for | Licence | Version / date pulled | How to fetch | Status |
|---|---|---|---|---|---|
| [Groundsource](https://zenodo.org/records/18647054) ([note](../knowledge/groundsource-dataset.md)) | labels (W01) | CC BY 4.0 | `groundsource_2026.parquet`, 667,122,400 bytes, md5 cd1b5de6508f7aad8e1d1d0dd4cecea6, published 2026-02-15; pulled 2026-11-22 | download into `data/raw/groundsource/` from the Zenodo record, then `python src/labels.py` | downloaded |
| [geoBoundaries GHA ADM1](https://www.geoboundaries.org/api/current/gbOpen/GHA/ADM1/) | 16 region polygons | CC BY-SA 2.0 (from OSM; verified via API 2026-11-15) | boundaryID GHA-ADM1-69750345, 2021 boundaries, build Dec 12 2023 (geoBoundaries commit 9469f09); md5 4f7060f8ba71fcf84390d455fbce2e34; pulled 2026-11-22 | `python src/regions.py` downloads this pinned snapshot and checks the MD5 | downloaded |
| CHIRPS daily | rain features (W02) | v2 public domain · v3 CC BY 4.0 (re-check on the CHC page) | | Earth Engine `UCSB-CHG/CHIRPS/DAILY` (v2; ID checked 2026-11-22, data 1981-01-01 to 2026-09-30) or the CHC server for v3. **v2 stops on 31 Dec 2026** | `python src/weather.py`; pulled 2026-11-22 |
| ERA5-Land daily | soil moisture (W02) | Copernicus licence, attribution | | Earth Engine `ECMWF/ERA5_LAND/DAILY_AGGR` (ID verified), band `volumetric_soil_water_layer_1` | `python src/weather.py`; pulled 2026-11-22 |
| [Copernicus DEM GLO-30](../knowledge/copernicus-dem.md) | `elev_mean_m`, `slope_mean_deg` (W03) | free with attribution | `COPERNICUS/DEM/GLO30` (superseded by `GLO30_2024_1`, same bands); pulled 2026-12-03 | `python src/static_features.py` | pulled |
| [HydroSHEDS Free Flowing Rivers](../knowledge/hydrosheds.md) | `river_density_km_per_km2` (W03) | free | `WWF/HydroSHEDS/v1/FreeFlowingRivers`; pulled 2026-12-03 | `python src/static_features.py` | pulled |
| [JRC Global Surface Water](../knowledge/jrc-global-surface-water.md) | `surface_water_share` (W03) | free, with acknowledgement | `JRC/GSW1_4/GlobalSurfaceWater` (1984–2021); pulled 2026-12-03 | `python src/static_features.py` | pulled |
| [GHSL built-up surface](../knowledge/ghsl-built-up.md) | `builtup_share`, `builtup_growth_5y` (W03) | open, attribution | `JRC/GHSL/P2023A/GHS_BUILT_S`, epochs 2005–2020 (observed only; 2025 and 2030 are projections, unused); pulled 2026-12-03 | `python src/static_features.py` | pulled |
| [WorldPop](../knowledge/worldpop.md) | `pop_density_per_km2` (W03) | CC BY 4.0 | `WorldPop/GP/100m/pop`, Ghana 2014–2020. Its successor `R2025A` starts in 2015 and projects past 2024, so we keep the older one; pulled 2026-12-03 | `python src/static_features.py` | pulled |
| [Dynamic World](../knowledge/dynamic-world.md) | `dw_*` in `landcover.parquet` (W14) | CC BY 4.0 | `GOOGLE/DYNAMICWORLD/V1`, yearly means 2015 (from June) to 2024, at 500 m; pulled 2026-12-03 | `python src/static_features.py` | pulled |
| Global Flood Database | label audit (W04) | CC BY-NC 4.0 | | Earth Engine `GLOBAL_FLOOD_DB/MODIS_EVENTS/V1` (ID verified; 913 events 2000–2018) | |

## Columns
Each column, its unit, and how it's computed without seeing the future (decision 0003). Add a row whenever you add a column.

| Column | File | Unit | Computed from | Made by |
|---|---|---|---|---|
| `region_id` | all | ISO 3166-2:GH code | geoBoundaries `shapeISO` | W01 |
| `week_start` | all | date (Monday) | | W01 |
| `flood` | labels | 0/1 | ≥1 Groundsource event whose polygon centroid is in the region and whose start date is in that week (decision 0007) | W01 |
| `n_events` | labels | count | number of such events (one storm can produce many) | W01 |
| `rain_1d_mm`, `rain_3d_mm`, `rain_7d_mm`, `rain_14d_mm`, `rain_30d_mm` | weather | mm | sum of region-mean CHIRPS daily rain over the k days **before** `week_start` | W02 |
| `rain_max1d_7d_mm` | weather | mm | wettest single day in the 7 days before `week_start` | W02 |
| `soil_moisture` | weather | m³/m³ | mean ERA5-Land top-layer (0–7 cm) volumetric soil water over the 7 days before `week_start` | W02 |
| `rain_thisweek_mm` | weather_forecast_experiment | mm | rain over `week_start` to +6 days. **Uses the future: forecast experiment only, never in the main model** | W02 |
| `elev_mean_m`, `slope_mean_deg` | static | m, degrees | region mean of Copernicus DEM at 90 m; slope from the DEM. Same every year | W03 |
| `surface_water_share` | static | 0–1 | share of the region with water in ≥ 50% of JRC observations, 1984–2021. Same every year | W03 |
| `river_density_km_per_km2` | static | km/km² | HydroSHEDS river length inside the region ÷ area. Nearly equal across regions (about 0.2), because HydroSHEDS uses a fixed catchment threshold: little signal | W03 |
| `builtup_share` | static | 0–1 | GHSL built-up m² ÷ region m², from the latest epoch at or before the year (decision 0008) | W03 |
| `builtup_growth_5y` | static | 0–1 | `builtup_share` of that epoch minus the epoch 5 years earlier | W03 |
| `pop_density_per_km2` | static | people/km² | WorldPop people ÷ area for the year; 2021–2024 hold 2020 (decision 0008) | W03 |
| `dw_built`, `dw_trees`, `dw_crops`, `dw_water` | landcover | 0–1 | mean Dynamic World class probability over the calendar year. Join week w to year(w) − 1; no 2014, so weeks before 2016 have none | W03 → W14 |

`static.parquet` is keyed on `region_id`, `year` (2014–2024). `build_table.py` joins each week to **the previous year**, so a 2016 week sees 2015 values. Features that never change are repeated in every year. They are constant per region, so a model that already has the region one-hot gets nothing new from them; they matter when the model must generalise to a region it hasn't seen (leave-one-region-out).

| `region_name`, `month` | table | text, 1–12 | lookup from `region_id`; month of `week_start` | W05 |
| `floods_prev_4w` | table | count | `flood` summed over the 4 weeks before `week_start` (shift 1, never the current week) | W05 |

## Synthetic stand-in
`python src/synthetic.py` writes `data/processed/table_synthetic.parquet` (fake numbers, real shape). Use it to build code, and never to report results.
