---
summary: Of the 43 flood weeks the frozen alert rule missed in 2024-25, 20 followed a week no wetter than normal and 29 had no flood in the 4 weeks before; the model sees local rain and recent floods, not river or dam water
type: result
tags: [test, w06, errors, future-work]
sources: [learnings/tables/w06_test_misses.csv, src/test_misses.py]
---
# Missed floods mostly came without local rain or without a recent flood

**Analysis after the test, not tuning.** [`src/test_misses.py`](../src/test_misses.py) reads the saved 2024–25 predictions and only counts. Nothing in the model, the alert rule or a reported test number changes.

The frozen rule (top 3 + region floor, [decision 0014](../docs/decisions/0014-operating-point-frozen.md)) caught 68 of 111 flood weeks and missed 43.

| Why missed (what the model saw) | Missed weeks |
|---|---|
| Rain in the 7 days before was no higher than normal for that region and month | 20 |
| Wet, but ranked 4th–6th that week: just outside the top 3, and below the region's floor | 15 |
| Wet, ranked 7th or lower | 8 |

| Caught vs missed (medians) | Caught (68) | Missed (43) |
|---|---|---|
| Predicted chance | 29% | 9% |
| Rank that week | 2 | 5 |
| Rain, 7 days, above normal | +7.4 mm | +1.0 mm |
| Share with a flood in the 4 weeks before | 82% | 33% |

- **Where:** Western missed 5 of 6, Eastern 6 of 8, Bono 4 of 4, Volta 9 of 16. Greater Accra missed only 4 of 33. Sparser regions missed 11 of 17; denser regions 32 of 94.
- **When:** 2025 missed more (29 of 64) than 2024 (14 of 47).
- **Dry misses** sit mostly in Volta (5), Eastern (3) and Western (3), the regions along the Volta and the large rivers. River and dam water arriving from upstream would fit, but the table cannot show that: it has no river or dam data.

## What it means
- The model is strong when a region is already flooding and rain is above normal, and weak on the **first** flood of a spell (29 of 43 misses had no recent flood).
- About half the misses are invisible to any model built on local rain alone. **River discharge (GloFAS) and dam-release notices** are the inputs most likely to catch them; a rain forecast would help the in-week storms.
- 15 misses were close calls (ranks 4–6). A lower floor would catch some of them at the cost of more alerts. Choosing that needs new validation years (2026 on), not these test years.

Next steps: [report/next_steps.md](../report/next_steps.md).
