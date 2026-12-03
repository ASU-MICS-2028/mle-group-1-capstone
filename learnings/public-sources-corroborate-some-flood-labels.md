---
summary: Public sources corroborated some flood labels and left most sampled records unclear
type: result
tags: [flood, labels, data-quality, fairness]
sources: [Groundsource Ghana subset, public news and agency reports, Global Flood Database v1]
---
# Public sources corroborate some flood labels

We drew 100 records from 2,305 eligible Groundsource records for Ghana in 2015–2025 using seed 553. We allocated at least three to each region where available and allocated the remainder in proportion to the eligible records left after that minimum. Ahafo had no eligible record under the current label rule.

The Ghana file omits original article links. We searched public news and agency reports for flooding in the assigned region and time window. We corroborated 27 records, found no direct contradictions, and left 73 unclear. The estimate weighted by the eligible record counts was **31.6% (95% stratified bootstrap interval 22.0%–41.3%)**. The interval comes from 10,000 draws within regions with fixed region weights. The [audit table](tables/w04_hand_check_summary.csv) also gives regional Wilson intervals, which remain informative when a small stratum has zero corroborations.

This measures public-source corroboration. The true precision remains unknown because the unclear records may include real floods. The match used region and timing, so exact dates available for 13 matched records cannot independently validate dates or polygon boundaries. [Groundsource data records](https://eartharxiv.org/repository/object/12083/download/21690/#page=5)

## For the capstone

The 2015–2018 catalogue screening found one mapped flood footprint that overlapped Ghana. We removed permanent water and intersected the footprint with the pinned project boundaries. Four of eight affected regions had a Groundsource label in the start week and six within one week on either side. Bono East and Oti had no label during the event window. This is evidence for one event and cannot support a national rural under-reporting rate. [Global Flood Database v1](https://developers.google.com/earth-engine/datasets/catalog/GLOBAL_FLOOD_DB_MODIS_EVENTS_V1)

## Related

- [Audit counts and intervals](tables/w04_hand_check_summary.csv)
- [Satellite matches](tables/w04_satellite_matches.csv)
- [News label bias](../knowledge/news-label-bias.md)
- [Decision after W04](../docs/decisions/0009-retain-label-rule-after-audit.md)
