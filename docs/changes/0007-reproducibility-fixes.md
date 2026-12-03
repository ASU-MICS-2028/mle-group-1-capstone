---
id: 0007
date: 2026-11-30
issue: "#6"
owner: Joseph
---
# 0007 · Reproducibility fixes from a fresh-clone test

## What we did
A tester with no other context cloned the repo on 28 Nov and followed only the docs ([learning note](../../learnings/fresh-clone-test-reproduced-the-results.md)). The results reproduced exactly, but the docs had gaps. This change fixes them:
- `src/regions.py` downloads a pinned geoBoundaries snapshot (commit 9469f09) with a User-Agent and checks its MD5. The "current" API had returned HTTP 403 and its build date had moved.
- `README.md`: a step-by-step **Reproduce it** section with the branch to use until the merge, the uv install line, the exact commands and a `git diff` check. The "Now" box is updated.
- `data/README.md`: the quick start lists the commands to run, and a new **Full rebuild** section gives the order, clearing the caches, a resumable Groundsource download with its MD5, the memory needed, and how to get Earth Engine access.
- `.env.example`: a template for `.env`. The project ID stays out of the public repo.

## Files
- `src/regions.py`, `README.md`, `data/README.md`, `.env.example`
- `learnings/fresh-clone-test-reproduced-the-results.md`, `learnings/results_index.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Fresh-clone test | Claude Code (a separate agent with no project context) | Cloned the repo, followed only the docs, and reported every gap | Joseph: read the report and chose the fixes |
| Fixes | Claude Code | Wrote the doc changes and the pinned download; tested the download from scratch (MD5 matched) | Joseph: follow the new Reproduce section once |
