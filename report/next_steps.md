# Next steps

The test years (2024–25) are spent. Any change below must be chosen on new data, either new label sources or new validation years from 2026 on, and tested on years the changed model has never seen. Ordered by effort.

## 1. Check the frozen model against other flood records (hours to a day)
Same frozen predictions (`data/processed/predictions_test.parquet`), different labels. The model does not change, so this is a robustness check, not tuning.

| Source | Online? | Access | What it gives for Ghana 2024–25 | Use |
|---|---|---|---|---|
| [GDACS](https://www.gdacs.org) | Yes | Open, no account | Two floods, both centred in Greater Accra (25 May–6 Jun 2024, 18–20 May 2025) | **Done:** Greater Accra was warned in all 5 event weeks ([note](../learnings/gdacs-floods-were-warned-but-are-few.md)) |
| [EM-DAT](https://www.emdat.be) | Yes | Free account for non-commercial use ([knowledge/em-dat.md](../knowledge/em-dat.md)) | Large disasters with dates and affected regions | Same check, plus deaths and people affected |
| [Global Flood Database](https://developers.google.com/earth-engine/datasets/catalog/GLOBAL_FLOOD_DB_MODIS_EVENTS_V1) | Yes | Earth Engine | Ends in 2018; one Ghana event in 2015–18 | Already used in the label audit (W04) |
| IFRC GO / ReliefWeb | Yes | Open | Appeal and situation reports, as text | Dates and districts for the largest events |

All of these record only **large** floods, so they cannot replace the news-based labels. They can only confirm the biggest weeks.

## 2. Official district-level records (weeks: needs NADMO)
NADMO has kept disaster records in DesInventar since 2017 and began moving them to UNDRR's DELTA system in 2026 ([UNDRR](https://www.undrr.org/quick/105141)). The records are **not public**, so this needs a formal data request from the department to NADMO. They would give:
- labels that do not depend on news coverage (the main bias in [ethics_pack.md](ethics_pack.md));
- district-level labels, so a region alert can name districts;
- a fair test for the 8 sparser regions, where news labels are thinnest.

## 2b. Correct for under-reporting (weeks, after step 1 or 2)
In Prosit 1 we filled gaps in clinic records and pulled small districts toward their regional average. That worked because the missing values were missing at random. Here they are not: a rural region shows few floods because floods there reach the news less often. Filling in its labels from the cities would copy that bias, and nothing would be left to test it on. The honest version needs an independent record (satellite flood maps, the step 1 sources, or NADMO's records from step 2) to estimate each region's **reporting rate**, the share of real floods that make the news. Then train against reported floods but read each score through that rate, or weight the sparser regions' flood weeks by it. The model already borrows strength across regions, because its rain and soil coefficients are shared, so Ahafo gets a score with no floods on record. What is missing is a way to check that score.

## 3. Inputs for the floods we missed (weeks)
20 of the 43 missed test flood weeks came after a week no wetter than normal ([learning note](../learnings/missed-floods-came-without-local-rain.md)).

| Input | Source | Why |
|---|---|---|
| River discharge | GloFAS reanalysis and forecasts (Copernicus, free account) | Water arriving from upstream, which local rain does not show |
| Dam releases | Volta River Authority spill notices (Akosombo, Kpong); Bagre dam notices from Burkina Faso | The 2023 Akosombo spill and the yearly Bagre spill flood the Volta and the north |
| Rain forecast | ECMWF open data or GFS | Storms inside the week. The W08 experiment found a perfect forecast adds little *on average*, so test it on the missed weeks |

## 4. Alert rule tuning (needs 2026 data)
15 misses ranked 4th–6th. A lower region floor would catch some of them at the cost of more alerts. Choose it on 2026 as the new validation year, then test it on 2027.

## 5. Use with NADMO (months)
Pilot the dashboard with one regional office for a rainy season. Record which warnings were acted on and what was found, which also becomes a source of labels.
