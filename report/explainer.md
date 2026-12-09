# Weekly flood-risk dashboard: a one-page guide for NADMO officers

## What it tells you
Every Monday, for each of Ghana's 16 regions: **how likely it is that at least one flood in the region will be reported in the news this week.** It also names the **3 regions to watch first**.

## How to read it
- **The map and the list** show each region's risk. Darker means more likely. The colours use the same scale every week, so a dark region is high risk, not just "the highest this week".
- **"Watch this week"** names the 3 highest-risk regions. Use it to decide where to check supplies, warn district assemblies, or send staff first. In our 2023 check, these 3 regions each week covered about 45% of reported floods.
- **"Why this week?"** shows the rain behind a region's score: rain in the last 7 and 30 days compared with what is normal for that month, the wettest single day, and whether floods were reported in the last 4 weeks.
- **The line chart** shows the region's risk week by week. A ▼ marks a week when a flood was reported.

Example: Greater Accra shows 25% and is on the watch list. "Rain, last 7 days: 80 mm, +45 mm vs normal" tells you the score is high because the last week was much wetter than usual. *(Made-up numbers.)*

## What it can't tell you
- **A low score does not mean safe.** The model learned from floods that made the news. Floods in rural areas, or that nobody wrote about, are missing, so some regions look safer than they are. Use local knowledge alongside it.
- **The percentages are probably a little low.** Flood reporting grows every year, and the model learned from earlier years. Trust the order (which region first) more than the exact number.
- **It uses rain that has already fallen**, not a forecast. A storm that starts this week is not in the score yet. Check the Ghana Meteorological Agency's forecast as well.
- **It works at region level.** It can't say which district or town will flood.
- **Dam releases** (such as the Akosombo spill in 2023) are not in the data. The model can't see them coming.

## Where the numbers come from
Rain: CHIRPS satellite rainfall. Soil wetness: ERA5-Land. Flood reports: Google's Groundsource (news reports, 2015–2025). Model: logistic regression, trained on 2015–2022 and checked on 2023. Details: the project report and repository.
