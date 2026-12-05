# MLE Group 1 · Capstone: weekly flood early warning for Ghana

Should a NADMO regional office or district assembly prepare for flooding this week? For each of Ghana's 16 regions, we predict the chance of at least one reported flood in the coming week from recent rain, soil wetness, terrain and land. A dashboard then shows which regions to watch and why.

ICS553 Machine Learning Essentials, Ashesi University · Alice, Germain, Joseph, Liza · approved 9 Nov 2026 ([decision 0002](docs/decisions/0002-project-flood-early-warning.md))

**New here?** Read [`AGENTS.md`](AGENTS.md) (10 min), then the plan for your issue in [`plans/`](plans/README.md).

## Now

| | |
|---|---|
| **Next milestone** | **Final Project Clinic, Fri 4 Dec:** model comparison on 2023, report draft. **Final presentation, Tue 8 Dec:** everything done by then. |
| **This week** | **Thu 3:** 4 models on 2023 ([W06](plans/W06-model-comparison.md)) · label audit ([W04](plans/W04-label-audit.md)) · derivations ([W07](plans/W07-derivations.md)) · **Fri 4:** clinic · related work ([W08](plans/W08-related-work.md)) · **Sat 5:** land-change check ([W14](plans/W14-land-change-addon.md)), then the test set runs once · **Sat 5–Sun 6:** ethics pack ([W09](plans/W09-ethics-pack.md)), dashboard ([W10](plans/W10-dashboard.md)), report and deck ([W12](plans/W12-report-and-slides.md)) · **Mon 7:** rehearsal, contribution statements ([W15](plans/W15-contribution-and-declarations.md)) |
| **Waiting on the team** | Download the new `table.parquet` from Drive ([data/README.md](data/README.md)) · accept or change decisions [0007](docs/decisions/0007-label-rule.md) (label rule), [0008](docs/decisions/0008-land-features-hold-forward.md) (land features), [0010](docs/decisions/0010-main-model-logistic-regression.md) (main model) and [0011](docs/decisions/0011-land-features-not-in-main-model.md) (land out of the main model) at the clinic |
| **Just finished** | 4 models on 2023 ([W06](plans/W06-model-comparison.md), 4 Dec): logistic regression best, PR-AUC 0.386 against 0.251 for the best baseline; land features don't help on 2023 · land and terrain features, table now 21 columns ([W03](plans/W03-land-and-terrain-features.md), 3 Dec) |

All workstreams, their owners and status: [`plans/README.md`](plans/README.md).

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

## Where things are

| Path | What |
|---|---|
| [`AGENTS.md`](AGENTS.md) | How we work (people and AI agents) |
| [`plans/`](plans/README.md) | One plan per workstream / GitHub issue |
| [`docs/decisions/`](docs/decisions/README.md) | One file per decision |
| [`docs/changes/`](docs/changes/README.md) | One file per change: who, what, AI use |
| [`knowledge/`](knowledge/README.md) | Course knowledge as atomic notes (lectures, brief, derivations, datasets) |
| [`learnings/`](learnings/README.md) | What we learned by doing (Prosits 1–2, and this project) · [results index](learnings/results_index.md) |
| [`data/README.md`](data/README.md) | Data sources, licences, columns (the data itself isn't committed) |
| `src/` · `notebooks/` · `app/` · `tests/` · `report/` | Code · exploration · dashboard · checks · report drafts |
