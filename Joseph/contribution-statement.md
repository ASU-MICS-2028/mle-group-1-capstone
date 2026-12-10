# W15 · Contribution statement

**Joseph Delali Kodzo Etse** (project manager)

**Project management.** I proposed the flood early-warning topic and set up how we worked: the repository, the working rules (AGENTS.md), the workstream plans, GitHub issues, and decision and change records. I reviewed and merged teammates' pull requests, kept the indexes up to date, and sent each member their remaining tasks. When Germain handed over W04's hand check, W09 and W14 on 6 December, I took them on.

**Data and evaluation.** I built the data pipeline:
- region boundaries;
- flood labels from Groundsource (W01, decision 0007);
- rain and soil-moisture features from Earth Engine (W02);
- land and terrain features (W03, decision 0008);
- the region-week table.

I also built the evaluation harness with its three baselines (W05) and the forecast experiment, which tested what perfect rain knowledge would add. I fixed every reproducibility gap a fresh-clone test found. For the label audit, I rechecked 20 sampled flood records against public news, keeping the article behind each verdict: 11 were corroborated and 1 had a date wrong by more than a year.

**Analyses I took over.**
- **W14 (land change):** it adds nothing beyond rain.
- **W09 (ethics and fairness):** the main model's top-3 alerts caught 4% of flood weeks in the sparser regions. I proposed and tested a per-region alert floor that raises this to 54% at the same precision (decision 0012).

**Report and slides.** I built the report and deck templates and figures. I wrote the introduction, problem formulation, data, limitations, reproducibility and fairness sections, and integrated teammates' sections.

**AI-use declaration.** I used Claude Code (Anthropic) to write and run code, search and check sources, and draft documents, decisions and text. Every use is logged in a change file in `docs/changes/` and in the `AI:` line of each commit. I chose the approach and the decisions, reran the scripts, and checked the numbers against the saved results. I shared only shapes, counts and scores with the tool, never raw data rows, and no personal data was involved. I take responsibility for all of the work above.
