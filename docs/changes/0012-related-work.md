---
id: 0012
date: 2026-12-04
issue: "#9"
owner: Liza
---
# 0012 · Related work (LO7): nine source notes and the section draft

## What we did
- Nine `source` notes in `knowledge/`, one per paper. Each gives what the paper did, what it found, a critique, and how it applies to us, plus a line saying who read it. Liza read seven of them in full (5–6 Dec).
- `report/related_work.md`: §3 draft tying six choices to the literature (scope vs river forecasting, static features, land/exposure features, news labels, time-blocked validation, PR-AUC), with a choice table, references and a search log.
- Novelty check: found an independent audit of Groundsource in West Africa (Obeng Junior et al. 2026; Ghana recall 19/24 within 50 km; capture depends on urbanness). We found no use of Groundsource as a forecasting label in Ghana. Added this to the Groundsource and existing-tools notes.
- 5 Dec: recorded reading status per note (Liza read four; Claude checked full texts of Roberts, Nearing and Alfieri, and only abstracts of the rest). Fixed two errors found that way: Forson's nine factors, and unverified names for Amoako & Frimpong Boamah's three dimensions. Added GloFAS details (0.1° grid, upstream area > 4,000 km²).
- Corrected three citation years to the issue year (Forson 2023, Amoako & Inkoom 2018, Amoako & Frimpong Boamah 2015).

## Files
- `report/related_work.md`
- `knowledge/roberts-2017-blocked-cross-validation.md`, `knowledge/obeng-junior-2026-groundsource-west-africa-recall.md`, `knowledge/nearing-2024-flood-hub.md`, `knowledge/alfieri-2013-glofas.md`, `knowledge/forson-2023-greater-accra-frequency-ratio.md`, `knowledge/ghansah-2021-nasia-random-forest.md`, `knowledge/amoako-inkoom-2018-informal-urbanisation-and-flooding.md`, `knowledge/amoako-frimpong-boamah-2015-causes-of-accra-flooding.md`, `knowledge/saito-rehmsmeier-2015-precision-recall.md`
- `knowledge/existing-flood-tools.md`, `knowledge/ghana-flood-context.md`, `knowledge/groundsource-dataset.md`
- `learnings/search-for-audits-of-your-label-source-before-claiming-novelty.md`
- `plans/W08-related-work.md` (status: In review)

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Literature search | Claude Code (web search, web-fetch agent) | Verified citations and abstracts; found the West Africa audit; downloaded its per-country recall table (aggregate, public) | Liza read the seven cited papers in full and checked each note against them |
| Full-text check (5 Dec) | Claude Code (web-fetch agents, PDF text) | Checked note claims against the full texts it could reach; flagged the rest as abstract-only | Liza: read Groundsource, Obeng Junior, Roberts and Saito herself |
| Source notes and §3 draft | Claude Code | Drafted the notes, the critiques and `report/related_work.md` | Liza read the papers, corrected the Ghansah note from her own reading, and decided which papers to cut |

No project data rows were shown to the AI tool.

## Decisions / learnings this produced
- learnings/search-for-audits-of-your-label-source-before-claiming-novelty.md

## Index lines for Joseph to add after merge (rule 9)
- **`docs/changes/README.md`:** `| [0012](0012-related-work.md) | Related work (LO7): nine source notes and the section draft | #9 | Liza | 2026-12-04 |`
- **`plans/README.md`:** W08 status → In review (Done after merge).
- **`knowledge/README.md`:** rebuild with `python tools/index_notes.py .` (nine new `source` notes: roberts-2017, obeng-junior-2026, nearing-2024, alfieri-2013, forson-2023, ghansah-2021, amoako-inkoom-2018, amoako-frimpong-boamah-2015, saito-rehmsmeier-2015).
- **`learnings/README.md`:** same rebuild (one new lesson: search-for-audits-of-your-label-source-before-claiming-novelty).
