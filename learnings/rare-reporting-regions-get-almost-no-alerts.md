---
summary: The main model's top-3 alerts catch 64% of flood weeks in the denser regions but 4% in the sparser ones; a per-region floor lifts that to 54% at the same precision
type: result
tags: [fairness, alerts, w09, w06]
sources: [learnings/tables/w09_fairness_2023.csv]
---
# Rarely reported regions get almost no alerts

On 2023, the main model's top-3 alerts caught 40 of 63 flood weeks in the 8 denser regions and 1 of 28 in the 8 sparser ones (4%, 95% range 1–18%). Savannah (6 flood weeks) and Bono East (9) got none.

**Why:** without the region columns and recent flood reports, the gap nearly closes (19% against 14%) but overall recall falls from 45% to 18%. The model's skill and its bias come from the same place: knowing which regions are usually in the news.

**Fix tested:** also warn any region scoring above its own 90th percentile of training scores. Sparser regions go to 15 of 28 (54%), overall to 68%, at 4.7 warnings a week and the same 26% precision. A plain top 5 reaches only 21% there. Proposed as [decision 0012](../docs/decisions/0012-region-floor-alerts.md).

**Caution:** one tuning year; some sparser-region floods were the late-2023 Akosombo spill. The test years decide.

## Related
- [W09 plan](../plans/W09-ethics-pack.md)
- [Ethics pack](../report/ethics_pack.md)
