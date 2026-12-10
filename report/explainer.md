# Weekly flood-risk dashboard: a one-page guide for NADMO officers

## What it tells you
Every Monday, for each of Ghana's 16 regions: **how likely it is that at least one flood in the region will be reported in the news this week.** It also names the **regions to warn this week**: usually 4 or 5.

## How to read it
- **The map and the list** show each region's risk. Darker means more likely. The colours use the same scale every week, so a dark region is high risk, not just "the highest this week".
- **"Warn this week"** names two kinds of region. Use it to decide where to check supplies, warn district assemblies, or send staff first.
  - **The top 3** (solid outline on the map, red bar): the 3 highest-risk regions this week.
  - **"Unusual for this region"** (dashed outline, orange bar): not in the top 3, but its risk is higher than in 9 out of 10 of its own past weeks. Regions with few news reports almost never reach the top 3, so this is how they get warned after unusual rain.
  - In our 2023 check, this warned about 5 regions a week and caught 68% of the weeks with a reported flood (the top 3 alone: 45%). In the 8 less densely populated regions it caught 54% (the top 3 alone: 4%). About 1 warning in 4 was followed by a reported flood.
- **"Why this week?"** shows the rain behind a region's score: rain in the last 7 and 30 days compared with what is normal for that month, the wettest single day, and whether floods were reported in the last 4 weeks.
- **The line chart** shows the region's risk week by week. A ▼ marks a week when a flood was reported.

Example: Greater Accra shows 25% and is in the top 3. "Rain, last 7 days: 80 mm, +45 mm vs normal" tells you the score is high because the last week was much wetter than usual. Upper West shows only 8%, but that is unusually high for Upper West, so it is warned too. *(Made-up numbers.)*

## What it can't tell you
- **A low score does not mean safe.** The model learned from floods that made the news. Floods in rural areas, or that nobody wrote about, are missing, so some regions look safer than they are. Use local knowledge alongside it.
- **The percentages are probably a little low.** Flood reporting grows every year, and the model learned from earlier years. Trust the order (which region first) more than the exact number.
- **It uses rain that has already fallen**, not a forecast. A storm that starts this week is not in the score yet. Check the Ghana Meteorological Agency's forecast as well.
- **It works at region level.** It can't say which district or town will flood.
- **Dam releases** (such as the Akosombo spill in 2023) are not in the data. The model can't see them coming.

## Where the numbers come from
Rain: CHIRPS satellite rainfall. Soil wetness: ERA5-Land. Flood reports: Google's Groundsource (news reports, 2015–2025). Model: logistic regression, trained on 2015–2022 and checked on 2023. Details: the project report and repository.
