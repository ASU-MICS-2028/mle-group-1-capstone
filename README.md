# MLE Group 1 · Capstone: weekly flood early warning for Ghana

Should a NADMO regional office or district assembly prepare for flooding this week? For each of Ghana's 16 regions, we predict the chance of at least one reported flood in the coming week from recent rain, soil wetness, terrain and land. A dashboard then shows which regions to watch and why.

ICS553 Machine Learning Essentials, Ashesi University · Alice, Germain, Joseph, Liza · approved 9 Nov 2026 ([decision 0002](docs/decisions/0002-project-flood-early-warning.md))

**New here?** Read [`AGENTS.md`](AGENTS.md) (10 min), then the plan for your issue in [`plans/`](plans/README.md).

## Now

| | |
|---|---|
| **Next milestone** | **Final Project Clinic, Fri 4 Dec:** validation, fairness analysis, first full report draft |
| **Critical path** | Review and merge PRs #17 → #18 → #19 (the code is not on `main` until then) · [W06 models](plans/W06-model-comparison.md) · [W04 label audit](plans/W04-label-audit.md) · [W12 report draft](plans/W12-report-and-slides.md) |
| **Waiting on the team** | Reviews on PRs #17–#21 · accept or change [decision 0007](docs/decisions/0007-label-rule.md) (label rule) · start your workstream |
| **Just finished** | Labels, weather, harness and baselines (#17–#19) · forecast experiment (#20) · report figures (#21) · reproducibility fixes from a fresh-clone test |

All workstreams, their owners and status: [`plans/README.md`](plans/README.md).

## Reproduce it

Needs Python 3.12 through [uv](https://docs.astral.sh/uv/) (`brew install uv` or `pipx install uv`).

```sh
# 1. Get the code. Until PRs #17-#19 are merged, it lives on the w05-harness branch.
git clone https://github.com/ASU-MICS-2028/mle-group-1-capstone.git && cd mle-group-1-capstone
git checkout w05-harness

# 2. Install the packages. Run this again whenever you switch branches.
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
