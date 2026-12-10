---
workstream: W04
issue: "#5"
owner: Germain (@germainemil1); 20-record recheck by Joseph (from 6 Dec)
status: Done
needs: none (works on the raw Ghana subset of Groundsource; doesn't need labels.parquet)
due: 2026-11-27
---
# W04 · How good are the labels? Hand audit and satellite check

The [aggregate results](../learnings/public-sources-corroborate-some-flood-labels.md) and [proposed decision](../docs/decisions/0009-retain-label-rule-after-audit.md) are ready for teammate review. The Ghana subset provides no original article links. Public-source corroboration is the review's observed outcome, while label precision and a national rural under-reporting rate remain unresolved.

## Goal
- An honest estimate of how often a Groundsource "flood in Ghana" is a real flood, on the right date, in the right region.
- How much rural under-reporting there is.

## Why it matters
The labels come from the news. A model could learn where journalists are as well as where floods happen. This audit is the core of the ethics section (rubric LO5) and makes the limitations honest.

## Steps
- [x] Draw a random sample of 100 Ghana events (2015–2025), stratified by region, with a fixed seed.
- [x] ~~For each event, check the source article.~~ Replaced: the original article links were unavailable, so the 100 records went through a public-source review (change 0021) and a 20-record hand recheck by Joseph (11 of 20 corroborated). Original step: Record whether it was a flood, whether the date is right (with the lag in days), whether the location is right, and the type: rain, river, dam spill or other. The audit sheet lives in `data/` and isn't committed; only the aggregate results are.
- [x] Measure corroboration overall and by region, with confidence intervals (27/100; region-weighted 31.6%, 22.0–41.3%; `learnings/tables/w04_hand_check_summary.csv`).
- [x] Compare against the Global Flood Database for 2015–2018: which satellite-seen floods have no news report, by region.
- [x] Write a proposed label-rule decision and learning note.

## Read first
- [knowledge/news-label-bias.md](../knowledge/news-label-bias.md)
- [knowledge/global-flood-database.md](../knowledge/global-flood-database.md)
