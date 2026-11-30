---
summary: A fresh-clone test reproduced the labels and every baseline table byte for byte, but only after guessing the branch, and it stopped at Earth Engine
type: result
tags: [reproducibility, w05, docs, rubric-e]
sources: [fresh-clone test on 2026-11-28, docs/changes/0007-reproducibility-fixes.md]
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

## For the capstone
- Rerun this test before the 11 Dec submission, after the merges, with a teammate who did not write the pipeline. Prosit 1 lost 2 marks for reproducibility.
- Pin every external download to an exact version and checksum.

## Related
- [Assert full coverage after chunked downloads](assert-full-coverage-after-chunked-downloads.md)
- [Make a fresh clone run without a teammate](make-a-fresh-clone-run-without-a-teammate.md)
