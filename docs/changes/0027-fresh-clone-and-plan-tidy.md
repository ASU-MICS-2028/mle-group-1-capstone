---
id: 0027
date: 2026-12-10
issue: "#13"
owner: Joseph
---
# 0027 · Fresh-clone test after every merge; plans tidied; Q&A crib sheet

## What we did
- **Fresh-clone test:**
  - cloned `main` (7260f21) into an empty folder and followed the README with the Drive quick-start tables;
  - then ran every result script.
  - Every results table in `learnings/tables/` matched byte for byte, and `final_test.py --verify` matched the saved test run. One figure differs only in the order in which overlapping points are drawn.
  - Details: [learning note](../../learnings/fresh-clone-test-reproduced-the-results.md).
- **Plans:**
  - statuses brought up to date, with a box ticked only where the work is done;
  - items not done are marked "not recorded" or moved to future work.
  - `plans/README.md` matches.
- **`report/qa_crib_sheet.md`:** likely presentation questions, each with a short answer and the file that backs it.

## Files
- `learnings/fresh-clone-test-reproduced-the-results.md`
- `plans/*.md`, `plans/README.md`
- `report/qa_crib_sheet.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Fresh-clone test | Claude Code | Cloned, installed, ran the README and all scripts, compared outputs, checked the changed figure by eye | Joseph: asked for it, reviews this PR |
| Plans, crib sheet | Claude Code | Updated the statuses from the repo record; drafted the answers from decisions, learning notes and the results index | Joseph and the team: rehearse with it and fix any answer that is wrong |

No raw data rows were shown to the AI tool.
