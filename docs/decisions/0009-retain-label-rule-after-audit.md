---
id: 0009
status: Accepted
date: 2026-12-03
owner: Germain
issue: "#5"
---
# 0009 · Retain the label rule after the audit

## Context

[Decision 0007](0007-label-rule.md) uses the region containing the Groundsource polygon centroid, the event start week, and all polygon sizes. W04 checked public sources for a stratified sample and compared the region-week labels with mapped flooding from the Global Flood Database.

## Evidence and options

| Option | Evidence | Proposed use |
|---|---|---|
| Keep the centroid, start week, and all polygon sizes | The satellite event had a same-week label in 4 of 8 affected regions. Public sources corroborated 27 of 100 sampled records, with 73 unclear. | Keep this setting for the main comparison. |
| Allow a week on either side for the satellite comparison | Coverage rose to 6 of 8 regions for the same footprint. This checks sensitivity to the timing convention for one event. | Report this alongside the same-week count. |
| Shift all label dates or exclude polygons by size | The original articles are unavailable. The public-source matches do not establish a general date offset or the accuracy of large polygons. | Defer until source-linked evidence supports a change. |

## Decision

Keep decision 0007 for the course comparison. Report the exact-week and one-week satellite counts together. Describe the model target as **reported flooding** in the report, dashboard, and ethics pack.

## Consequences

Bono East and Oti lack a matching Groundsource label during the mapped event window. Document this as a reporting gap for that event. Revisit the rule if source-linked audits establish a consistent regional date lag or show that broad polygons regularly assign events to the wrong region.

## Links

- [W04 plan](../../plans/W04-label-audit.md)
- [Learning note](../../learnings/public-sources-corroborate-some-flood-labels.md)
- [Satellite match table](../../learnings/tables/w04_satellite_matches.csv)
