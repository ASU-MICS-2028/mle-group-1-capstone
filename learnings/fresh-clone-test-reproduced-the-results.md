---
summary: A fresh-clone test on 28 Nov reproduced the baselines but exposed doc gaps; a second on 10 Dec, after every merge, reproduced every results table byte for byte in about 11 minutes
type: result
tags: [reproducibility, w05, docs, rubric-e]
sources: [fresh-clone test on 2026-11-28, docs/changes/0007-reproducibility-fixes.md, fresh-clone test on 2026-12-10 (docs/changes/0027-fresh-clone-and-plan-tidy.md)]
---
# A fresh-clone test reproduced the results, once it found the code

On 28 Nov 2026 a tester with no other context cloned the repo into an empty folder and followed only the README and the docs it links to.

**What reproduced exactly:**
- Quick start: the Drive tables plus `build_table.py`, `evaluate.py` and `baselines.py` gave all three baseline CSVs byte for byte (seasonal 0.2507, rain rule 0.1836, logistic 0.178 on 2023). Time: about 16 minutes.
- Full rebuild up to labels: the Groundsource download matched its size and MD5, and the labels came out identical (2,725 events, 585 flood region-weeks). Combined with the Drive weather files, the baselines again matched byte for byte.

**What blocked a teammate:**
1. The code was only on unmerged PR branches. `main` had no pointer to them.
2. The Earth Engine project ID is kept out of the public repo, and no doc said how to get it.
3. geoBoundaries' "current" API rejected Python's default requests (HTTP 403), and its build date had moved since we pulled it.
4. Smaller gaps: no run commands in the quick start, no rebuild order, caches that silently skip a rebuild, no direct Groundsource download command, no memory warning (labels need about 6 GB), no uv install line, and a stale "Now" box.

All of these are fixed in change 0007, except the first, which the merge of #17–#19 fixes.

## Second test, 10 Dec (after every merge, main at 7260f21)
Cloned into an empty folder, followed the README: `uv` install (1 min 10 s), the Drive quick-start tables (their MD5s match ours), then steps 4–5. Then every result script in `src/`: `models`, `calibrate`, `fairness`, `operating_point`, `final_test --verify`, `test_paired`, `test_misses`, `gdacs_check`, `forecast_experiment`, `land_change`, `report_figures`, `derivation_checks`.
- All 13 commands exited cleanly. `final_test --verify` printed "results match the saved test run"; the derivation checks passed 15 of 15.
- **`git diff` on `learnings/tables/` was empty: every results table matched byte for byte.**
- One figure, `learnings/figures/w06_models_2023.png`, differed in bytes. Side by side it is the same chart; only the order in which overlapping points are drawn differs. Its table is identical.
- Total time from clone to the last script: about 11 minutes. This used the Drive tables, not the Earth Engine rebuild, which needs the project ID (see `data/README.md`).

## For the capstone
- Done on 10 Dec (above), by Claude Code from an empty folder; a teammate who did not write the pipeline has not repeated it. Prosit 1 lost 2 marks for reproducibility.
- Pin every external download to an exact version and checksum.

## Related
- [Assert full coverage after chunked downloads](assert-full-coverage-after-chunked-downloads.md)
- [Make a fresh clone run without a teammate](make-a-fresh-clone-run-without-a-teammate.md)
