# Ethics and fairness review pack (LO5)

Group 1 · W09 (issue #10) · owner Joseph (from Germain, 6 Dec). Source for the report's Section 7 and Appendix D.

The pack has seven parts: a datasheet, a model card, results by region, a proxy test, one mitigation tested before and after, a regulatory mapping, and a harm analysis. All the numbers come from `src/fairness.py` and are saved in `learnings/tables/w09_fairness_2023.csv`. Sections 1–3 use **2023, the tuning year**. Section 3b gives the check on the test years (2024–2025), from `src/final_test.py` and `learnings/tables/w09_fairness_test.csv`.

**The groups here are regions, not people.** Our data holds no personal data. The fairness question is whether some regions get worse warnings because their floods are reported less often.

---

## 1. Results by region (2023)

**Alert rule (W05):** each week, warn the 3 regions with the highest scores. A flood week is **caught** when its region was warned that week. We split the regions into two groups of 8 by 2022 population density (W03). The **sparser 8** are Savannah, Upper West, Bono East, Oti, North East, Western North, Northern and Bono.

| Setting | Group | Flood weeks | Caught | Recall (95% range) | Warnings per week |
|---|---|---|---|---|---|
| Main model, top 3 | denser 8 | 63 | 40 | **64%** (51–74%) | 2.9 |
| | sparser 8 | 28 | 1 | **4%** (1–18%) | 0.1 |
| | all | 91 | 41 | 45% (35–55%) | 3.0 |

**This is the central finding.** The main model warns the 8 sparser regions about once every 10 weeks, all of them together. It caught 1 of their 28 reported flood weeks in 2023. Savannah had 6 flood weeks and Bono East had 9, and none was caught.

The ranges come from the Wilson interval, which stays sensible for small counts. Regions with no flood week in 2023 (Ahafo, Northern, Upper East) have no recall.

## 2. Proxy test: is the model learning where the news is?

The main model knows each region by name (one indicator column per region) and how many floods were reported there in the past 4 weeks. Both features carry each region's **reporting history**. A region with more news coverage gets higher scores, whatever the rain.

**Test:** retrain the same model without either feature, so that it sees only rain, soil moisture and the month.

| Setting | Denser 8 | Sparser 8 | All |
|---|---|---|---|
| Main model | 64% | 4% | 45% |
| No region, no flood history | 19% | 14% | 18% |

- **The gap almost closes,** from 60 points to 5.
- **Overall recall collapses,** from 45% to 18%.
- **Most of the model's skill and most of its unfairness come from the same place:** knowing which regions are usually reported.
- **Rain alone treats the regions similarly but warns poorly.** So the fix isn't to remove the region. It's to add a rule that lets rain speak for regions that are rarely reported.

**Built-up area and population (W06, decision 0011):** the land features were tested with and without. They added nothing on 2023 and are not in the main model, so they can't act as a proxy in it.

## 3. Mitigation, tested: a region floor

**Rule:** keep the top 3, and also warn any region whose score is above **its own 90th percentile** of scores from the training years. A rarely reported region is then warned when its score is unusual *for that region*, which usually means unusual rain. The 90% level was fixed in advance, not tuned on 2023.

| Setting | Denser 8 | Sparser 8 | All | Warnings per week | Share of warnings that were floods |
|---|---|---|---|---|---|
| Main model, top 3 | 64% | 4% (1 of 28) | 45% | 3.0 | 26% |
| **Top 3 + region floor** | 75% | **54% (15 of 28)** | **68%** | 4.7 | 26% |
| Top 5, no floor (same budget) | 83% | 21% (6 of 28) | 64% | 5.0 | 22% |

- **Sparser regions go from 1 to 15 flood weeks caught.** Savannah goes from 0 of 6 to 5 of 6, Bono East from 0 of 9 to 7 of 9, and Oti from 0 of 4 to 2 of 4.
- **The cost is about 1.7 extra warnings a week.** The share of warnings that were real floods stays at 26%, so the extra warnings are no worse than the usual ones.
- **Simply warning more regions doesn't fix it.** Top 5 uses about the same number of warnings and reaches only 21% in the sparser regions.
- **Not every region gains.** Bono (2 flood weeks), Upper West (2) and Western North (3) are still not caught.

**Proposed:** [decision 0012](../docs/decisions/0012-region-floor-alerts.md) uses the floor for the dashboard's alerts; [decision 0014](../docs/decisions/0014-operating-point-frozen.md) froze it before the test.

**Caveat:** this is one year, chosen in advance but scored on the tuning year. Some 2023 sparser-region floods (Bono East, Oti) were Akosombo spill floods along the Volta. The test years are the honest check.

## 3b. The test years (2024–2025)

| Setting | Denser 8 | Sparser 8 | All | Warnings per week |
|---|---|---|---|---|
| Main model, top 3 | 62% (58 of 94) | 24% (4 of 17; 10–47%) | 56% | 3.0 |
| Top 3 + region floor | 66% (62 of 94) | 35% (6 of 17; 17–59%) | 61% | 3.9 |

The gap stayed and the floor helped less than on 2023. It narrows the gap but doesn't close it. The sparser regions had only 17 reported flood weeks in the two years, so the ranges are wide. Only 16% of test-year warnings were followed by a reported flood, against 26% in 2023.

---

## 4. Datasheet: the region-week table (Gebru et al. 2021)

**Motivation.** Built by MLE Group 1 (ICS553, Ashesi University, Nov–Dec 2026) to train and test a weekly flood warning for Ghana's 16 regions. It has no funding and no external sponsor.

**Composition**
- **Size:** one row per region per week, 16 regions × 574 weeks (5 Jan 2015 to 29 Dec 2025), so 9,184 rows and 21 columns.
- **Label (`flood`):** 1 when at least one Groundsource event whose centre is in the region starts that week (decision 0007). There are 585 positives, 6.4% of rows.
- **The label measures reported floods, not all floods.** Flood weeks range from 21.6% of Greater Accra's weeks to 1.2% of Oti's, and 0% of Ahafo's. The flood rate also rises with news coverage, from 2.6% of rows in 2015 to 10.9% in 2023.
- **Features:**
  - rain over 1–30 days (CHIRPS);
  - soil moisture (ERA5-Land);
  - month, region, and floods reported in the previous 4 weeks;
  - seven land and terrain features (Copernicus DEM, JRC Global Surface Water, HydroSHEDS, GHSL, WorldPop).

  Every feature uses only information from before the week starts.
- **Personal data:** none. Every row is a regional aggregate.

**Collection process**
- **Groundsource [Mayo et al. 2026]:** a language model (Gemini) extracted flood events from news articles. In the authors' manual review, 60% of events were right in place and time and 82% were close enough to be useful.
- **Our audit (W04):** public sources corroborated 31.6% of 100 sampled Ghanaian events (95% range 22–41%), and contradicted none.
- **A West Africa audit (Obeng Junior et al. 2026)** found that recording follows urbanisation, not flood severity.
- **The other sources** are satellite and model products, pulled through Google Earth Engine from 22 Nov to 3 Dec 2026.
- **Consent and ethical review:** not applicable, because the table holds no data about people.

**Preprocessing**
- Events are assigned to the region that contains their centre and to their start week.
- Rain is averaged over each region's area, day by day.
- Land values hold the last release forward and are never interpolated (decision 0008).
- **Code:** `src/regions.py`, `labels.py`, `weather.py`, `static_features.py` and `build_table.py`. A fresh clone rebuilds the table, and on 28 Nov the baseline tables came out byte for byte the same.

**Uses**
- **Intended:** ranking regions for weekly flood preparation; research on news-based labels.
- **Must not be used for:**
  - concluding that a region with few reports is safe;
  - decisions about individual towns, households or settlements;
  - insurance pricing or land-use enforcement;
  - justifying evictions from informal settlements.

**Distribution**
- The data is **not committed** to the public repository (decision 0005). The code and instructions to rebuild it are.
- Each source keeps its own licence (Section 6).

**Maintenance.** Joseph rebuilds the table when the code changes and records the change in `data/README.md`. CHIRPS v2 stops on 31 Dec 2026, so a live version must move to CHIRPS v3.

## 5. Model card: main model (Mitchell et al. 2019)

**Model details**
- Logistic regression with an L2 penalty, C = 0.001, and balanced class weights (decision 0010). Built with scikit-learn 1.9.
- **Features:** rain over 1, 3, 7, 14 and 30 days; the wettest day in the last 7; soil moisture; month; region; floods reported in the previous 4 weeks. Rain and other skewed features are log-transformed, and every feature is standardised on the training rows.
- **Trained on 2015–2022 and tuned on 2023.** Refitted on 2015–2023 for the single test on 2024–2025.
- Owners: MLE Group 1. Code licence: as in the repository.

**Intended use**
- **Users:** NADMO regional officers, as a decision aid on Monday mornings.
- **What it outputs:** the 16 regions ranked by the chance of a reported flood that week, with the recent rain behind each score.
- **It supports officers' judgement and local knowledge. It does not replace them.**

**Out of scope**
- Reading a low score as safe.
- Town- or district-level decisions, or individual households.
- Insurance, land-use enforcement or evictions.
- Any use outside Ghana's 16 regions, or with rain data from a different product without rechecking the model.

**Factors**
- **Region**, and **denser against sparser regions** (reported here).
- **Season and coverage era:** relevant, and still to be reported.
- **Region × rainy season:** not yet reported by intersection. The test years have too few sparser-region floods (17) to split them further.

**Metrics**
- **PR-AUC (main):** how well flood weeks are ranked at the top, against a chance level equal to the flood rate.
- **Recall@3:** the share of flood weeks caught by warning the top 3 regions.
- **Uncertainty:** 95% ranges from 1,000 bootstrap resamples of whole weeks, or Wilson intervals for small counts.
- **Decision threshold:** top 3 plus the region floor (decisions 0012 and 0014). The dashboard shows probabilities calibrated by Platt scaling (decision 0013).

**Results on 2023 (tuning year)**
- **PR-AUC 0.386** (0.27–0.50), against 0.25 for the best baseline and 0.11 for chance.
- **Recall@3 45%.**
- **By group:** see Sections 1 and 3.
- **Test years 2024–2025 (single run):**
  - PR-AUC 0.327 (0.233–0.444), against 0.281 for the seasonal baseline and 0.066 for chance.
  - Recall@3 56%, 10 points more than the seasonal baseline (+3 to +17).
  - The alert rule caught 61% of flood weeks at 3.9 warnings a week.
  - Calibration held: mean predicted chance 6.5% against 5.5% observed in 2024, and 7.9% against 7.7% in 2025.

**Training data.** See the datasheet. The base rate is 5.74% of the training rows, and 38% of Ghana's events are in Greater Accra.

**Ethical considerations**
- The model favours regions that are reported often (Section 2).
- The balanced class weights inflate the raw probabilities: the mean is 0.40 against an 11% flood rate. They must be calibrated before anyone sees them.

**Caveats and recommendations**
- Show every result by region.
- Call the target **reported** floods.
- Use the region floor.
- Retrain each year as news coverage changes.
- Add official records (NADMO, Hydrological Authority) as labels when they become available.

## 6. Regulatory mapping

| Rule | What it requires | How we comply | Gap |
|---|---|---|---|
| **NADMO Act, 2016 (Act 927)** | Sets up NADMO, with national, regional and district offices, as the body for disaster preparedness and response | Our warning is regional and supports NADMO's decisions; it does not replace them | No agreement with NADMO, and no stakeholder consulted yet. We have not read the Act's individual sections, so we cite none |
| **Data Protection Act, 2012 (Act 843)** | Rules for processing personal data, including special categories | We hold no personal data: every row is a regional aggregate, and row-level data stays out of the public repo (decision 0005) | It would apply if we used incident records that name people |
| **Groundsource, CC BY 4.0** | Attribution | Cited in the report and `data/README.md` | — |
| **geoBoundaries, CC BY-SA 2.0** | Attribution; share-alike for adapted boundaries | Cited. We don't redistribute boundaries; outputs are per region | If we published adapted boundary files, they would need the same licence |
| **Global Flood Database, CC BY-NC 4.0** | Attribution; non-commercial use only | Used only for the W04 audit, an academic, non-commercial use | Any commercial deployment must drop it |
| **CHIRPS, ERA5-Land, Copernicus DEM, JRC Global Surface Water, GHSL, HydroSHEDS, WorldPop (CC BY 4.0), Dynamic World (CC BY 4.0)** | Attribution (ERA5 and Copernicus: under the Copernicus licence) | Cited in the report and `data/README.md` | Re-read each licence page before any public release |
| **Course AI policy (ICS553)** | Declare AI use; no private data in AI tools | An AI-use line in every commit and an AI table in every change file; only summary numbers were shared with AI | — |

## 7. Harm analysis

| Harm | Who | Likelihood | What we do |
|---|---|---|---|
| **A low score read as "safe"** in a rarely reported region | Communities in sparser regions | High without the floor: 1 of 28 flood weeks caught | Region floor (decision 0012); the dashboard says "reported floods"; results shown per region |
| **Alert fatigue:** too many false alarms and officers stop listening | NADMO staff, then everyone | Medium: about 3 in 4 warnings are not followed by a reported flood | A fixed, small alert budget; scores shown with the rain behind them |
| **False comfort from big probabilities:** raw scores are inflated by class weights | NADMO staff | Certain without calibration | Calibrate before display (W06) |
| **Eviction or stigma:** "flood risk" maps used against informal settlements | Residents of informal settlements | Low at regional scale, real at finer scale | Regional output only; listed as out of scope in the datasheet and model card |
| **Unequal attention over time:** more news online every year shifts the label | Regions with little online news | Ongoing | The model never uses the year; retrain yearly; add official records |
