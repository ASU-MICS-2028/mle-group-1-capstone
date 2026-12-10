---
id: "0021"
date: 2026-12-10
issue: "#5"
owner: Germain
---
# 0021 · W04 AI review verdicts by record

## What we did

- Exported Codex’s original flood verdict for each of the 100 records in the frozen W04 sample.
- Join a second review by `groundsource_id`. The `sample_number` column matches the original audit order. The `ai_flood_verdict` column uses `yes` for corroborated, `unclear` when the available evidence was inconclusive, and `no` for directly contradicted.
- Verified that the export contains 27 corroborated records, 73 unclear records, and zero directly contradicted records. The region-weighted corroboration estimate is 31.6%. The workbook and evidence notes stay local.

## Files

- [W04 AI review verdicts](../../learnings/tables/w04_ai_review_verdicts.csv)

## AI use

| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Verdict export | OpenAI Codex | Exported the original verdicts, matched all 100 identifiers to the frozen sample, and verified the totals and weighted estimate. | Germain requested publication of the calls for comparison. |
