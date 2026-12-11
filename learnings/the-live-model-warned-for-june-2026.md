---
summary: Without labels after Feb 2026 the live model drops "recent floods" (mean PR-AUC 0.276 → 0.258 over 2018-23, 0.386 → 0.273 in 2023); it still warned all 6 documented flood region-weeks of June-July 2026, though June's wet weeks warned 8-10 regions
type: result
tags: [w16, live, 2026]
sources: [learnings/tables/w16_no_history.csv, learnings/tables/w16_june_2026_check.csv, learnings/tables/w16_imerg_check.csv]
---
# The live model warned for the June 2026 floods, with one feature fewer

**The cost of no labels.** The live model cannot know a region's recent floods, because the news labels stop on 3 Feb 2026. On 2018–2023 that cost little on average (PR-AUC 0.276 → 0.258, recall@3 46.0% → 45.2%), but a lot in 2023 (0.386 → 0.273), when the Akosombo spill kept Volta flooded for weeks.

**June 2026, never seen by the model:**

| Region, week | Rank | Risk (90% range) | Warned by | Regions warned that week |
|---|---|---|---|---|
| Western, 15 Jun | 6 | 29% (21–36%) | region floor | 10 |
| Central, 15 Jun | 2 | 46% (33–53%) | top 3 | 10 |
| Central, 22 Jun | 2 | 45% (32–52%) | top 3 | 8 |
| Greater Accra, 29 Jun | 1 | 64% (51–69%) | top 3 | 3 |
| Volta, 6 Jul | 2 | 26% (19–33%) | top 3 | 3 |
| Volta, 13 Jul | 2 | 28% (21–35%) | top 3 | 3 |

**Read it carefully.** This is a case check, not a score: without labels we cannot count false alarms. Mid-June was the wettest in decades, so the region floor fired almost everywhere; being on a list of 10 says less than being on a list of 3. The Accra and Volta weeks, with 3 warnings each, are the strong evidence.

**IMERG as a stand-in** for the newest weeks: on the 43 weeks of 2026 that CHIRPS covers, IMERG-based scores differed by 2 points on average and gave the same warning 91% of the time.

**Do next time:** when a label source ends, measure the cost of every feature that depends on it before going live, and mark the weeks that rely on a stand-in source.
