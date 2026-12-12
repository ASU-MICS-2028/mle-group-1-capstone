<p align="center">
  <img src="docs/media/hero-rain.gif" width="820" alt="Animated rain falling over a map of Ghana's 16 regions, with three southern regions shaded as at risk">
</p>

<h1 align="center">Which Ghanaian region floods next week?</h1>

<p align="center">
  A weekly flood early warning for Ghana's 16 regions, built from news reports and satellite rain.<br>
  <b>MLE Group 1</b> · ICS553 Machine Learning Essentials · Ashesi University · Final capstone, December 2026
</p>

<p align="center">
  <a href="https://ghana-flood-warning-miink3gwpq-bq.a.run.app"><b>Open the live dashboard</b></a> ·
  <a href="#reproduce-it">Reproduce it</a> ·
  <a href="#how-the-pieces-fit-together">How it fits together</a> ·
  <a href="#the-team">The team</a>
</p>

---

Every Monday, a NADMO regional officer has to decide where to send staff and supplies first. Our model ranks Ghana's 16 regions by the chance of at least one reported flood that week, using only rain, soil wetness and records from before that Monday. A dashboard shows the ranking, the rain behind it, and what the number does and doesn't mean.

**Status: finished.** Repo submitted 11 Dec 2026 and presented the same day. The dashboard keeps running on 2026 data.

## Why this matters

<p align="center"><img src="docs/media/toll.gif" width="820" alt="Three cards: 159 people died in the 3 June 2015 Accra flood and fire; 26,857 people were affected in Volta when the Akosombo dam spilled in October 2023; 18 people died in Central Region alone in June 2026"></p>

Floods hit Ghana every rainy season. Missing a real flood costs far more than preparing for one that doesn't come, so we judge every model by how many flood weeks it catches near the top of its list.

## At a glance

| | |
|---|---|
| **Data** | 16 regions × 574 weeks (2015–2025) = **9,184 region-weeks**, of which **585** had a news-reported flood |
| **Labels** | 2,725 Ghanaian flood events from Google's Groundsource (floods found in news articles) |
| **Inputs** | Rain over the past 1–30 days and the wettest day (CHIRPS), soil wetness (ERA5-Land), month, region |
| **Model** | Logistic regression with strong L2 regularisation, then Platt calibration so the chances are honest |
| **Split** | Train 2015–2022 · tune on 2023 · test once on 2024–2025 |
| **Test result** | PR-AUC **0.33** (95% range 0.23–0.44) against 0.07 for chance · warning the top 3 regions caught **56%** of flood weeks |
| **Live check** | Refit on 2015–2025, it warned **all 6** documented flood region-weeks of June–July 2026 on the Monday before |

## How the pieces fit together

<p align="center"><img src="docs/media/data-sources.gif" width="820" alt="Three input cards (flood reports, rain and soil, land and terrain) flowing into a grid of region-weeks where flood weeks light up"></p>

```mermaid
flowchart LR
  GS["Groundsource<br/>news-reported floods"]:::src --> L["labels.py<br/>flood = a report starts<br/>in the region that week"]
  GB["geoBoundaries<br/>16 regions"]:::src --> L
  CH["CHIRPS rain<br/>ERA5-Land soil"]:::src --> W["weather.py<br/>days before Monday only"]
  LT["DEM · GHSL · WorldPop"]:::src --> S["static_features.py"]
  L --> T["build_table.py<br/>9,184 region-weeks"]:::hub
  W --> T
  S --> T
  T --> E["evaluate.py · baselines<br/>4 model families<br/>train 2015–22, tune 2023"]
  E --> C["calibrate.py<br/>scores → honest chances"]
  C --> F["final_test.py<br/>2024–25, runs once"]
  C --> LV["live.py<br/>2026, refit on 2015–25"]
  F --> APP["app/app.py<br/>dashboard on Cloud Run"]:::out
  LV --> APP
  classDef src fill:#E3F4F7,stroke:#2A7480,color:#0B1F33
  classDef hub fill:#1E4B53,stroke:#12343B,color:#FFFFFF
  classDef out fill:#E8913A,stroke:#B86A1E,color:#0B1F33
```

Every build script checks its own output before the next one runs. Every result table the report quotes is saved in [`learnings/tables/`](learnings/tables/) and listed in the [results index](learnings/results_index.md). A fresh clone rebuilds the baseline tables byte for byte.

<p align="center"><img src="docs/media/model-flow.gif" width="820" alt="Four inputs (rain, soil wetness, month, region) feed a logistic regression with calibration, which outputs all 16 regions ranked every Monday"></p>

### How the team split the work

Who handed what to whom. Numbers are GitHub issues, all closed. Each one has a plan file in [`plans/`](plans/README.md).

```mermaid
flowchart TB
  subgraph J["Joseph · project manager"]
    J1["Repo + working method (#1)"]
    J2["Labels (#2)"] --> J5["Table builder + harness<br/>+ baselines (#6)"]
    J3["Weather features (#3)"] --> J5
    J4["Land + terrain (#4)"] --> J5
    J9["Ethics + fairness pack (#10)"]
    J12["Report + slides (#13)"]
    J16["Live 2026 model (#58)"]
  end
  subgraph A["Alice · models and dashboard"]
    A6["Model comparison<br/>+ calibration (#7)"]
    A10["Streamlit dashboard (#11)"]
    A17["Rain map + replay (#61)"]
  end
  subgraph G["Germain · label audit"]
    G4["Audit of 100 flood<br/>labels (#5)"]
  end
  subgraph L["Liza · derivations, related work, editing"]
    L7["Derivations by hand (#8)"]
    L8["Related work (#9)"]
    LE["Report editing"]
  end
  ALL["Everyone: mid-check (#12), contribution<br/>statements (#16), final presentation"]
  J2 -- "flood labels" --> G4
  J5 -- "region-week table<br/>+ evaluation harness" --> A6
  A6 -- "results per region" --> J9
  A6 -- "calibrated model" --> A10
  A6 -- "frozen model" --> J16
  J16 -- "2026 predictions" --> A17
  A10 --> A17
  G4 -- "audit section" --> J12
  L7 -- "Section 5.5 + App. C" --> J12
  L8 -- "Section 2" --> J12
  J12 --> LE
  J9 --> J12
  J12 --> ALL
  A17 --> ALL
  classDef jo stroke:#2A7480,stroke-width:2px
  classDef al stroke:#E8913A,stroke-width:2px
  classDef ge stroke:#5B6B7F,stroke-width:2px
  classDef li stroke:#1E4B53,stroke-width:2px
  class J1,J2,J3,J4,J5,J9,J12,J16 jo
  class A6,A10,A17 al
  class G4 ge
  class L7,L8,LE li
```

Owners were drawn at random with seed 553, except the critical path, which the project manager held ([decision 0006](docs/decisions/0006-workstream-owners.md)). Handovers are recorded in the [plans index](plans/README.md). Each person's own account is in their contribution statement.

## The team

<table>
  <tr>
    <td align="center" width="25%"><a href="https://github.com/thealiceiris"><img src="https://github.com/thealiceiris.png?size=120" width="96" alt=""><br><b>Alice Iris Kare Acquah</b></a><br><sub>Models and dashboard</sub></td>
    <td align="center" width="25%"><a href="https://github.com/germainemil1"><img src="https://github.com/germainemil1.png?size=120" width="96" alt=""><br><b>Germain Allotey-Pappoe</b></a><br><sub>Label audit</sub></td>
    <td align="center" width="25%"><a href="https://github.com/josetseph"><img src="https://github.com/josetseph.png?size=120" width="96" alt=""><br><b>Joseph Delali Kodzo Etse</b></a><br><sub>Project manager</sub></td>
    <td align="center" width="25%"><a href="https://github.com/lnaikins"><img src="https://github.com/lnaikins.png?size=120" width="96" alt=""><br><b>Liza Aikins</b></a><br><sub>Derivations, related work, report editing</sub></td>
  </tr>
  <tr valign="top">
    <td><sub>Compared four model families with and without land features, calibrated the scores, built the dashboard and added the rain map and replay.</sub><br><sub><a href="Alice/contribution-statement.md">Statement</a></sub></td>
    <td><sub>Audited 100 flood labels against public sources and a 2018 satellite flood map, and wrote the audit section and slide notes.</sub><br><sub><a href="Germain/contribution-statement.md">Statement</a></sub></td>
    <td><sub>Set up the repo and working method, built the data pipeline and evaluation harness, ran the final test, the ethics pack and the live 2026 model, and assembled the report and slides.</sub><br><sub><a href="Joseph/contribution-statement.md">Statement</a></sub></td>
    <td><sub>Derived logistic regression and decision trees by hand with 15 numeric checks, wrote the related work, and edited the report into one voice.</sub><br><sub><a href="Liza/contribution-statement.md">Statement</a></sub></td>
  </tr>
</table>

## Can we trust the labels?

<p align="center"><img src="docs/media/label-audit.gif" width="820" alt="A grid of 100 dots counting up to 27 confirmed flood reports, 0 contradicted and 73 unclear; beside it, 4 of 8 regions on a 2018 satellite flood map had a news report that same week"></p>

Groundsource doesn't link the news articles behind its events, so we checked them another way. Of 100 sampled Ghanaian events, other public sources confirmed **31.6%** after weighting by region (95% range 22–41%), and contradicted none. "Unclear" doesn't mean false: many real floods leave no other trace online. Either way, **the model predicts reported floods, not all floods**, and the dashboard says so. Full audit: [`report/flood-label-audit.md`](report/flood-label-audit.md).

## Results

<p align="center"><img src="docs/media/model-comparison.gif" width="640" alt="Bar chart of PR-AUC on 2023: logistic regression 0.39, LightGBM 0.30, random forest 0.28, SVM 0.28, region-and-month baseline 0.25, random ranking 0.11"></p>

On 2023, the tuning year, logistic regression ranked flood weeks best. But the 95% ranges overlap, and without the Akosombo spill weeks it ties the tree models. When scores tie, we pick the model people can read: each weight is a change in the odds of a flood.

<p align="center"><img src="docs/media/final-test.gif" width="820" alt="A padlock opens once, then three result cards: PR-AUC 0.33 on 2024-25, 56% of flood weeks caught by warning the top 3 regions, and 10 points more than the region-and-month baseline"></p>

We kept 2024–2025 locked away until everything else was frozen and committed. The script then ran once and refuses to run again ([`learnings/tables/w06_test_2024_2025.csv`](learnings/tables/w06_test_2024_2025.csv)).

| Model (2024–2025) | PR-AUC (95% range) | Flood weeks caught, top 3 |
|---|---|---|
| Main model, calibrated | 0.33 (0.23–0.44) | 56% |
| Region-and-month flood history | 0.28 (0.20–0.37) | 46% |
| Rain in the past 14 days | 0.12 (0.09–0.16) | 31% |
| Random ranking | 0.07 | 19% |

To be honest about it: on the overall ranking, our gain over the history baseline is +0.05 and its range includes zero. Most of the skill is knowing where and when floods are usually reported. Rain sharpens which regions make the weekly top 3.

## June 2026: the live check

<p float="left" align="center">
  <img src="docs/media/june-2026-ranking.gif" width="520" alt="Animated ranking of the 16 regions week by week through June 2026, with Greater Accra rising to first">
  <img src="docs/media/june-2026-map.gif" width="300" alt="Map of Ghana highlighting the regions hit by floods in June and July 2026">
</p>

We refit the model on 2015–2025, so it never saw 2026, and scored every Monday of this year. It warned **all 6** flood region-weeks we could document in June and July on the Monday before. Greater Accra was ranked first at 64% on 29 June, the week 10 people died. Central and Volta were second in each of their flood weeks, and Western was caught by the per-region rule. The fair caveat: in the wettest weeks of June it warned 8 to 10 regions, against 3.9 a week in the test years ([`learnings/the-live-model-warned-for-june-2026.md`](learnings/the-live-model-warned-for-june-2026.md), [decision 0016](docs/decisions/0016-live-model-for-2026.md)).

## Who gets warned: fairness

<p align="center"><img src="docs/media/four-calls.gif" width="640" alt="A two-by-two grid of the model's four possible calls: caught, false alarm, missed flood and quiet week"></p>

The worst call is a flood nobody was warned about, and our labels make it most likely in the wrong places. Cities get more news coverage, so a rural region can score low because its floods go unreported, not because it is safe. With a plain top-3 rule, the model caught **1 of 28** flood weeks in the 8 sparser regions in 2023. We added a per-region floor (also warn any region whose score is unusual *for that region*). It took the sparser regions to **15 of 28**, and the share of warnings that were real floods stayed the same. On the test years the gain was smaller (24% to 35%): the gap narrows but doesn't close. Full review: [`report/ethics_pack.md`](report/ethics_pack.md).

## The dashboard

<p align="center"><img src="docs/media/dashboard.gif" width="820" alt="Screen recording of the dashboard stepping through June 2026: a risk map of Ghana with rain clouds and a ranked bar chart of all 16 regions"></p>

**Live:** https://ghana-flood-warning-miink3gwpq-bq.a.run.app. It opens on this week of 2026 and can replay any past week. A switch shows the 2024–25 test weeks. Each bar carries a 90% range, and weeks scored on NASA's faster IMERG rain (rescaled to CHIRPS, the same warning 91% of the time) are marked provisional. How an officer reads it: [`report/explainer.md`](report/explainer.md).

## The maths, by hand

<p float="left" align="center">
  <img src="docs/media/derivation-logit.gif" width="400" alt="An S-shaped logistic curve: the chance of a flood rising with rain in the past 7 days">
  <img src="docs/media/derivation-gini.gif" width="400" alt="A slider sweeping rain thresholds to find the best decision-tree split">
</p>

We derived logistic regression and decision-tree splits by hand and checked every step on our own data (`src/derivation_checks.py`, all 15 checks pass). One example: each extra 10 mm of rain in the past week multiplies the odds of a reported flood by 1.37. Full derivations: [`report/derivations.md`](report/derivations.md).

## Reproduce it

Needs Python 3.12 through [uv](https://docs.astral.sh/uv/) (`brew install uv` or `pipx install uv`).

```sh
# 1. Get the code.
git clone https://github.com/ASU-MICS-2028/mle-group-1-capstone.git && cd mle-group-1-capstone

# 2. Install the packages. Run this again whenever you switch branches.
#    A fresh install takes under a minute. If it sits silent for minutes, a download has stalled:
#    press Ctrl-C and run the same line again (finished downloads are cached).
uv venv --python 3.12 && uv pip install -r requirements.txt

# 3. Get the data: the quick start (download the built tables) or the full rebuild. Both are in data/README.md.

# 4. Build the table, run the self-checks and the baselines (about 30 seconds).
.venv/bin/python src/build_table.py && .venv/bin/python src/evaluate.py && .venv/bin/python src/baselines.py

# 5. Check. The baselines rewrite learnings/tables/; no difference means you reproduced our results.
git diff --stat learnings/tables/
```

No data yet? `.venv/bin/python src/synthetic.py` writes a fake table in the real shape, so you can build and test code.

## Run the dashboard

```sh
.venv/bin/python src/final_test.py --verify   # rebuilds data/processed/predictions_test.parquet (2024-25, the frozen model)
.venv/bin/python src/uncertainty.py           # optional: the 90% band on the ranked list (about 20 s)
.venv/bin/streamlit run app/app.py       # or: ... app/app.py -- --synthetic  (no data needed)
```

The 2026 view (needs Earth Engine, like `src/weather.py`):

```sh
.venv/bin/python src/live.py --fit      # once: fit the live model on 2015-2025 -> app/data/live_model.json (about 40 s)
.venv/bin/python src/live.py            # score every week of 2026 up to this week -> app/data/predictions_live.parquet (about 1 min)
.venv/bin/python src/w16_june_check.py  # the June 2026 floods check
```

A scheduled Monday update can be set up once with `PROJECT=<project-id> sh deploy/weekly_job.sh`. We didn't switch it on, so the live copy is refreshed by hand.

Redeploy the live copy (needs access to the team's Google Cloud project; the project ID is not kept in this repo):

```sh
cp data/processed/predictions_test.parquet data/processed/predictions_test_band.parquet app/data/   # only if they were rebuilt
gcloud run deploy ghana-flood-warning --source . --region africa-south1 --allow-unauthenticated --memory 1Gi --max-instances 2 --project <project-id>
```

## Where things are

| Path | What |
|---|---|
| [`AGENTS.md`](AGENTS.md) | How we work (people and AI agents) |
| [`plans/`](plans/README.md) | One plan per workstream / GitHub issue |
| [`docs/decisions/`](docs/decisions/README.md) | One file per decision |
| [`docs/changes/`](docs/changes/README.md) | One file per change: who, what, AI use |
| [`knowledge/`](knowledge/README.md) | Course knowledge as atomic notes (lectures, brief, derivations, datasets) |
| [`learnings/`](learnings/README.md) | What we learned by doing · [results index](learnings/results_index.md) |
| [`data/README.md`](data/README.md) | Data sources, licences, columns (the data itself isn't committed) |
| [`report/`](report/) | Report sections in Markdown: derivations, related work, label audit, ethics pack, explainer |
| [`docs/media/`](docs/media/) | The animations on this page, from our final presentation |
| `src/` · `notebooks/` · `app/` · `tests/` | Code · exploration · dashboard · checks |

## Limits and next steps

- We predict **reported** floods, not all floods. Rural floods are likely under-counted.
- Regions are large, so the model can't say which district or town will flood.
- It uses past rain only. Our experiment showed a perfect rain forecast would add a little, but only a little.
- Next: add official NADMO and Hydrological Authority records as labels, move to districts where the data allows, and switch on the Monday update ([`report/next_steps.md`](report/next_steps.md)).

## AI-use declaration

We used AI coding tools (Claude Code by Anthropic and OpenAI Codex) to help write code, run analyses and draft text. Every change records which tool did what and what the person in charge checked, in [`docs/changes/`](docs/changes/README.md) and in the `AI:` line of each commit. We shared only shapes, counts and scores with these tools, never raw data rows. Each member answers for their own work, as their contribution statement says. The animations on this page were made for our presentation with Remotion and rough.js, drawn from our own result tables.
