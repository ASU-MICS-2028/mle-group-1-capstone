# W15 · Contribution statement

**Joseph Delali Kodzo Etse** (project manager)

**Project management.** I proposed the flood early-warning topic and set up how we worked: the repository and its rules, the workstream plans, GitHub issues, and decision and change records. I reviewed and merged pull requests, and took over W04's hand check, W09 and W14 when Germain handed them over on 6 December.

**Data and evaluation.** I built the data pipeline: region boundaries, the Groundsource flood labels (decision 0007), rain and soil-moisture features from Earth Engine, land and terrain features (decision 0008) and the region-week table. I built the evaluation harness with its three baselines and the perfect-rain-forecast experiment, fixed every gap a fresh-clone test found, and rechecked 20 audit records against public news (11 corroborated, 1 misdated).

**Analyses.** Land-cover change adds nothing beyond rain (W14). For fairness (W09), I proposed and tested the per-region alert floor, which lifts flood weeks caught in the 8 sparser regions from 4% to 54% at the same precision (decision 0012).

**Live model, report and presentation.** I refit the model on 2015–2025 for 2026, with rescaled IMERG rain until CHIRPS arrives (decision 0016), deployed the dashboard, and built a weekly refresh job that we dropped when the project ended. I built the report and the story deck with its animations, and wrote the introduction, problem formulation, data, limitations, reproducibility and fairness sections.

**A correction to my Q&A answer.** I said the news reports were a feature. They are the labels. The only feature built from them was "floods in the previous 4 weeks", which the frozen model used and the live model drops.

**AI-use declaration.** I used Claude Code (Anthropic) to write and run code, check sources, and draft documents, slides and animations. Every use is logged in `docs/changes/` and in each commit's `AI:` line. I made the decisions, reran the scripts and checked the numbers against the saved results. I shared only shapes, counts and scores, never raw data rows, and no personal data was involved.
