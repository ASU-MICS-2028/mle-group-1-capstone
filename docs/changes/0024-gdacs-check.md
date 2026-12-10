---
id: 0024
date: 2026-12-10
issue: "#7"
owner: Joseph
---
# 0024 · GDACS check of the frozen 2024–25 warnings

## What we did
- Queried the GDACS event list for every flood in 2024–25, in 10-day windows so no window hit the 100-event cap. Two Ghana floods came back.
- **`src/gdacs_check.py`:** downloads their polygons to `data/raw/gdacs/` (not committed) and finds the regions they touch. It then reads the frozen predictions for the event weeks. The model, the alert rule and the reported test numbers do not change.
- **Result:** Greater Accra, where both events are centred, was warned in all 5 event weeks. Overall, 15 of the 24 touched region-weeks were warned. Two events give weak evidence; see the learning note.

## Files
- `src/gdacs_check.py`, `learnings/tables/w06_test_gdacs_check.csv`, `learnings/gdacs-floods-were-warned-but-are-few.md`
- `learnings/results_index.md`, `report/next_steps.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Query, script, note | Claude Code | Searched GDACS, wrote and ran the script, drafted the note | Joseph: asked for the check, reviews the PR |

GDACS data is public. No raw rows from our table were shown to the AI tool; it saw only the event-week scores listed in the CSV.
