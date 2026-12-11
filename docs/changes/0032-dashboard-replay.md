---
id: 0032
date: 2026-12-11
issue: "#61"
owner: Alice
---
# 0032 · Dashboard: replay a year week by week

## What we did
- Added a **"Replay week by week"** section to the dashboard, under the map and the ranked list. You pick a year and a speed and press ▶. The region map then steps through every week of that year, at 0.3–1.2 seconds a week.
  - The colours and outlines mean the same as on the main map: risk on the fixed 0–40% scale, solid outline for the top 3, dashed for "unusual for this region" (decision 0012).
  - **✕** marks a region with a reported flood that week. This is only in the test years, because 2026 has no flood labels yet.
  - Beside the map: the week, the warned regions, the regions with a reported flood, and a running count, "flood weeks caught so far", where *caught* means the region was warned that week.
  - Made-up example: in week 5, Volta is outlined and has a ✕, so it was warned and flooded. The count moves from "3 of 4" to "4 of 5".
- Before you press ▶, the section shows a still frame of the week chosen at the top of the page. Touching any control stops the replay, because Streamlit reruns the page.
- The main map and the replay now draw from one function (`risk_map`), and the per-week table comes from `week_table`. The main map is unchanged.
- No new dependency (Streamlit and Altair only), so the Cloud Run container is unchanged.

## Checks
- We played a full year headless in each view, with no errors:
  - synthetic 2023;
  - the real 2024 test year (2025 is offered too);
  - the 2026 live view, with no ✕ marks and no count, as intended.
- **The final count matches the predictions file.** For 2024 the replay ended at "33 of 47", and counting alert = 1 and flood = 1 in `predictions_test.parquet` also gives 33 of 47. Synthetic 2023: 10 of 25 both ways.
- The ✕ layer compiles onto the same map projection as the regions (one projection, no Vega-Lite warnings). We looked at one rendered frame using synthetic data only.

## Files
- `app/app.py`
- `plans/W17-dashboard-replay.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Replay and map refactor | Claude Code | Proposed the replay, wrote the code, played each view headless and checked the final count against the file | Alice: run `streamlit run app/app.py`, open the 2024–25 view, play 2024 and check the ✕ weeks against the "Why this week?" chart for one region |
| Issue #61, plan, this file | Claude Code | Drafted them | Alice: read and correct |
| Data handling | Claude Code | Printed only counts and error lists; the one frame it viewed used synthetic data | Alice: confirm |

## Results
- No new table or figure: a display feature. The 33 of 47 count for 2024 is a check, not a new result. It agrees with the 2024–25 alert numbers in [the test learning](../../learnings/test-years-beat-rain-baselines-not-clearly-seasonal.md).

## Decisions / learnings this produced
- None.
