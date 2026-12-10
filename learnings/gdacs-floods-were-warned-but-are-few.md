---
summary: GDACS lists only two Ghana floods in 2024-25, both centred in Greater Accra; the frozen dashboard warned Greater Accra in all 5 event weeks (rank 1 in 4), and 15 of the 24 region-weeks the GDACS polygons touched
type: result
tags: [test, w06, labels, robustness]
sources: [learnings/tables/w06_test_gdacs_check.csv, src/gdacs_check.py]
---
# GDACS floods in 2024–25 were warned, but there are only two

**After the test, not tuning.** [`src/gdacs_check.py`](../src/gdacs_check.py) compares the saved frozen predictions with an independent source. The model and the alert rule do not change.

GDACS (open, no account) lists every flood big enough for its global alerts. For 2024–25 it has two in Ghana, both "Green", the lowest level:

| GDACS event | Dates | Centre | Regions its polygon touches | Dashboard |
|---|---|---|---|---|
| 1102687 | 25 May–6 Jun 2024 | Greater Accra | 6 | Greater Accra warned and ranked 1st in all 3 weeks; 11 of 18 region-weeks warned |
| 1103284 | 18–20 May 2025 | Greater Accra | 3 | Greater Accra warned (ranked 2nd, then 1st); 4 of 6 region-weeks warned; Volta (5th) not warned |

- The news labels agree with GDACS: they record a flood in 14 of the 24 region-weeks, and the warnings covered 12 of those 14.
- **This is weak evidence.** Two events, both in the region the model already ranks highest, and the GDACS polygons are broad. It shows the warnings and the labels line up with the one independent record that exists, not that the model works in the sparser regions. That needs NADMO's records ([report/next_steps.md](../report/next_steps.md)).
