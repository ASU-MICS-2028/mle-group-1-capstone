# MLE Group 1 · Capstone: weekly flood early warning for Ghana

Should a NADMO regional office or district assembly prepare for flooding this week? For each of Ghana's 16 regions, we predict the chance of at least one reported flood in the coming week from recent rain, soil wetness, terrain and land. A dashboard then shows which regions to watch and why.

ICS553 Machine Learning Essentials, Ashesi University · Alice, Germain, Joseph, Liza · approved 9 Nov 2026 ([decision 0002](docs/decisions/0002-project-flood-early-warning.md))

**Live dashboard:** https://ghana-flood-warning-miink3gwpq-bq.a.run.app. It shows every week of 2026 up to this week, updated every Monday ([decision 0016](docs/decisions/0016-live-model-for-2026.md)), and the 2024–25 test weeks of the frozen model ([decision 0015](docs/decisions/0015-publish-dashboard-predictions.md)). The first load after a quiet spell takes a few seconds.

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

How an officer reads it: [report/explainer.md](report/explainer.md).

The 2026 view (needs Earth Engine, like `src/weather.py`):

```sh
.venv/bin/python src/live.py --fit      # once: fit the live model on 2015-2025 -> app/data/live_model.json (about 40 s)
.venv/bin/python src/live.py            # score every week of 2026 up to this week -> app/data/predictions_live.parquet (about 1 min)
.venv/bin/python src/w16_june_check.py  # the June 2026 floods check
```

The weekly update runs the second line on Cloud Run every Monday; set it up once with `PROJECT=<project-id> sh deploy/weekly_job.sh`.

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
| [`learnings/`](learnings/README.md) | What we learned by doing (Prosits 1–2, and this project) · [results index](learnings/results_index.md) |
| [`data/README.md`](data/README.md) | Data sources, licences, columns (the data itself isn't committed) |
| `src/` · `notebooks/` · `app/` · `tests/` · `report/` | Code · exploration · dashboard · checks · report drafts |
