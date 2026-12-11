---
workstream: W17
issue: "#61"
owner: Alice (@thealiceiris)
status: In review
needs: the dashboard (W10), the 2024–25 predictions (W06 test run)
due: 2026-12-11
---
# W17 · Dashboard: weather-station map and week-by-week replay

Asked for before the presentation: one still map shows a single week. A replay shows how the risk moves through a rainy season, and whether the warnings came before the reported floods.

## Goal
A "Replay week by week" section in `app/app.py`. You pick a year, press ▶ and the region map steps through its weeks:
- colours: that week's risk, on the same fixed 0–40% scale as the main map;
- solid or dashed outline: warned that week (decision 0012), the same as the main map;
- ✕: a flood was reported in that region that week (test years only; 2026 has no labels);
- a running count: of the flood weeks so far, how many had a warning.

Made-up example: in week 5 of the replay, Volta is dark, outlined and marked ✕, so it was warned and flooded. The count moves from "caught 3 of 4" to "caught 4 of 5".

## Outputs
- `app/app.py`: the replay section, with the main map and the replay sharing one map function.
- No new dependency: it uses Streamlit and Altair, which the app already has.

## Steps
- [x] Move the map into a function that both the main map and the replay use.
- [x] Replay: year and speed controls, a ▶ button, one frame per week, ✕ marks and the running count.
- [x] Run the app headless on the real 2024–25 predictions and the synthetic ones.
- [x] Change file, PR.

## Added on 11 Dec, from the deck's animations
- [x] Region map as a weather-station board: an animated weather symbol per region from its 7-day rain; warned regions pulse.
- [x] Replay runs in the browser (no reload between weeks), with a bar race of the 16 regions (deck slide 12).

## Done when
- The replay plays a whole year without errors, and the main map looks as it did before.
- The running count for a full year matches the count in `predictions_test.parquet` (alert = 1 and flood = 1).
