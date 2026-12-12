---
id: 0030
date: 2026-12-10
issue: "#11"
owner: Joseph
---
# 0030 · Live dashboard on Google Cloud Run

## What we did
- **[Decision 0015](../decisions/0015-publish-dashboard-predictions.md):** the two prediction files the dashboard reads (158 KB) are published in `app/data/`. The rest of decision 0005 stands.
- **`app/app.py`:** reads `data/processed/` when the data has been built, and otherwise the published copy in `app/data/`.
- **`Dockerfile`, `app/requirements.txt`, `.gcloudignore`:**
  - a slim container with only the dashboard's packages, at the same pinned versions as `requirements.txt`;
  - the pinned geoBoundaries file is downloaded and MD5-checked at build time;
  - only the Dockerfile, `app/`, `src/regions.py` and the theme are uploaded.
- **Deployed** to Cloud Run (africa-south1, the region nearest Ghana). It is public, with 1 GiB of memory and at most 2 instances. It scales to zero when nobody is visiting, so it costs nothing while idle.
  - **Live:** https://ghana-flood-warning-miink3gwpq-bq.a.run.app
  - **Checked:** the health check answers "ok". A browser screenshot of the week of 3 Jun 2024 matches the local app: 6 regions warned, Greater Accra 85%, with the 90% range lines.
- **Fixes on the way:**
  - The first deploy left out `.streamlit/config.toml`, so the live app used Streamlit's default colours. Redeployed with the theme.
  - A local Docker test couldn't download packages (the sandbox has no network), so Cloud Build built the image.

## Files
- `docs/decisions/0015-publish-dashboard-predictions.md`, `app/data/*.parquet`, `app/app.py`, `app/requirements.txt`, `Dockerfile`, `.gcloudignore`
- `README.md`, `data/README.md`, `plans/W10-dashboard.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Decision, container, deploy | Claude Code | Wrote the decision and the files, ran the deploy with Joseph's Google Cloud login, screenshotted the live page | Joseph: chose to publish the two files (option 1) and to host on the team's Google Cloud project; opens the link |

The project ID and number are not written in the repo; the public link uses Cloud Run's hashed address.
