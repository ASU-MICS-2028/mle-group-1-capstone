---
id: 0025
date: 2026-12-10
issue: "#11"
owner: Alice
---
# 0025 · Dashboard: "All 16 regions, highest first" is sorted by risk again

## What we did
- Fixed the bar chart in `app/app.py`, which was showing the regions A–Z instead of highest risk first.
- **Why it happened.** The chart has two layers on the same y-axis: the bars and the percentage labels. Vega-Lite (the library behind Altair) merges the two layers' y-axes into one. It keeps a sort on a merged axis only if the sort uses `count`, `min` or `max`. `sort="-x"` means "sort by the sum of x", so Vega-Lite dropped it with a warning and fell back to alphabetical order.
  - Made-up example: Volta 30%, Ashanti 5%, Bono 20%. The chart should list Volta, Bono, Ashanti. Before the fix it listed Ashanti, Bono, Volta.
- **The fix.** The app now sorts the week's regions by risk in pandas and gives the chart that list as the order. An explicit list survives the merge.
- **Checked:** `python src/final_test.py --verify` printed "results match the saved test run". We ran the app headless on the real 2024–25 predictions and on synthetic ones, and compiled the chart it produced. Before the fix the y-axis compiled to `sort: true` (A–Z) with the "Dropping sort property" warning. After the fix it follows the 16-region list on both layers, with no warning.

## Files
- `app/app.py`
- `plans/W10-dashboard.md` (steps)

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Diagnosis | Claude Code | Pulled the chart spec from a headless run of the app, compiled it with vl-convert (installed outside the project, not added to `requirements.txt`) and found the dropped-sort warning | Alice: run `streamlit run app/app.py`, open any week and see the bars run from highest to lowest |
| Fix and this file | Claude Code | Wrote the 3-line fix, rechecked it on real and synthetic predictions, and drafted this file | Alice: explain without AI why `-x` was dropped and why a list works |
| Data handling | Claude Code | Printed only counts and true/false checks; no data rows, no region scores | Alice: confirm |

## Results
- No new table or figure: a display fix only.

## Decisions / learnings this produced
- None.
