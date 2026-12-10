# Learnings: what we learned by doing

`knowledge/` is what the course says. `learnings/` is **what we found out ourselves**: lessons from Prosits 1 and 2 (including the marks we lost), procedures that worked and results worth remembering. Notes from this project go here too, one idea per file, in plain words, with the real numbers pasted in.

> **The Prosit notes were drafted with AI from our Prosit 1–2 repos, notes and grade, and are unchecked until a human reads them** ([W13](../plans/W13-knowledge-base.md)).

**How to add one:** copy [`../docs/templates/note.md`](../docs/templates/note.md) and use `type: lesson | procedure | result`. Paste the actual numbers in, and save the tables and figures behind them in `tables/` and `figures/`, listed in [`results_index.md`](results_index.md). Say what you'd do differently, then run `python tools/index_notes.py .` to rebuild this index.

## The five that matter most for the floods project
1. [Time split must respect when labels are known](time-split-must-respect-when-labels-are-known.md): news dates may lag the floods.
2. [Missing is not zero](missing-is-not-zero.md): no report doesn't mean no flood.
3. [Make a fresh clone run without a teammate](make-a-fresh-clone-run-without-a-teammate.md): our biggest Prosit 1 loss.
4. [Calibrate before applying a cost cutoff](calibrate-before-applying-a-cost-cutoff.md) and [derive the cutoff from a cost matrix](derive-the-cutoff-from-a-cost-matrix.md).
5. [Simple models held up better over time](simple-models-held-up-better-over-time.md) and [measure the noise floor before claiming a win](measure-the-noise-floor-before-claiming-a-win.md).

<!-- index: generated from each note's frontmatter; edit the notes, not this table -->

## Lessons: what to repeat or avoid (19)

| Note | In one line |
|---|---|
| [A setting tuned on one year can break on other years](a-setting-tuned-on-one-year-can-break-on-others.md) | The best 2023 setting for logistic + land fell to chance in 2018–19; check a tuned setting on every year |
| [A time split must respect when labels are known](time-split-must-respect-when-labels-are-known.md) | A time split must train only on outcomes known before the test period starts |
| [AI drafts must match the house format](ai-drafts-must-match-the-house-format.md) | AI-drafted report and slides had to be rebuilt in Ashesi templates and our own style |
| [Assert full coverage after a chunked download](assert-full-coverage-after-chunked-downloads.md) | Chunked API pulls can silently skip days; assert the full date range after joining |
| [Calibrate before applying a cost cut-off](calibrate-before-applying-a-cost-cutoff.md) | A cost-derived cut-off is only valid on calibrated probabilities; class weights break them |
| [Check the data against the brief first](check-the-data-against-the-brief-first.md) | Inspect the delivered data and dictionary against the brief before writing any model code |
| [Choose the fairness measure before the fix](choose-the-fairness-measure-before-the-fix.md) | Decide which fairness criterion comes first, then compare mitigations against it |
| [Make a fresh clone run without a teammate](make-a-fresh-clone-run-without-a-teammate.md) | Reproducibility lost two marks because a clone needed data handed over by a teammate |
| [Missing is not zero](missing-is-not-zero.md) | An unreported value is missing, often not at random, and must not be coded as zero |
| [Never show raw rows to an AI tool](never-show-raw-rows-to-an-ai-tool.md) | AI tools see shapes, counts, aggregates and made-up rows, never real data rows |
| [Never tune on the test set](never-tune-on-the-test-set.md) | Anything learned from the test set contaminates every later score on it |
| [Normalise by exposure before comparing regions](normalise-by-exposure-before-comparing-regions.md) | Counts across units of different size mostly measure size; model or map rates instead |
| [Plan slack for handovers and the final week](plan-slack-for-handovers-and-the-final-week.md) | Dependent steps slipped and changed hands; plan buffer, early provisional outputs and owners' sign-off |
| [Rank on the upper bound under uncertainty](rank-on-the-upper-bound-under-uncertainty.md) | When data is thin and stakes are high, rank on the upper bound so doubt favours the vulnerable |
| [Recall at an alert budget has a chance level](recall-at-k-has-a-chance-level.md) | Recall@top-3 of 16 regions is 19% by pure chance; always quote it beside that |
| [Report the named subgroup separately](report-the-named-subgroup-separately.md) | When the brief names a subgroup, give its own number, not a table of every group |
| [Search for audits of your label source before claiming novelty](search-for-audits-of-your-label-source-before-claiming-novelty.md) | A novelty search found Groundsource already audited in West Africa, which narrowed our claim and backed our caveat |
| [Source or stress-test every assumed number](source-or-stress-test-every-assumed-number.md) | An unsourced planning number costs marks; measure it, cite it, or show sensitivity |
| [Stratify and group the split](stratify-and-group-the-split.md) | A split can be grouped by cluster and still lose marks if it isn't stratified |

## Procedures: how-tos that worked (17)

| Note | In one line |
|---|---|
| [Audit leaks by building the cheating version](audit-leaks-by-building-the-cheating-version.md) | Quantify each suspected leak by scoring a leaky and a clean model on one test set |
| [Check domain shift with a domain classifier](check-domain-shift-with-a-domain-classifier.md) | Train a classifier to tell old from new data; high AUC means expect transfer failure |
| [Check each derivation step against the library](check-each-derivation-step-against-the-library.md) | Turn each derivation step into a numeric check against scikit-learn before it goes in the report |
| [Defend every number without AI](defend-every-number-without-ai.md) | Work in small explained steps and keep a panel Q&A sheet so anyone can defend any number |
| [Derive the cut-off from a cost matrix](derive-the-cutoff-from-a-cost-matrix.md) | Set the decision threshold from the costs of each error, then stress-test the costs |
| [Faithful reason codes from a linear model](faithful-reason-codes-from-a-linear-model.md) | For a logistic model, weight × (value − reference) gives exact, checkable reasons |
| [Fit preprocessing inside the fold](fit-preprocessing-inside-the-fold.md) | Every imputer, scaler, encoder, sampler and calibrator is fitted only on training rows |
| [Harmonise boundaries before joining](harmonise-boundaries-before-joining.md) | Ghana's 2018 region split and district renames need an explicit crosswalk before joins |
| [Log actions and AI use as you go](log-actions-and-ai-use-as-you-go.md) | Keep a one-line action log and an AI-use log daily; they become the declaration |
| [Measure the noise floor before claiming a win](measure-the-noise-floor-before-claiming-a-win.md) | Use paired bootstrap intervals and a noise floor before saying one model beats another |
| [One shared feature module](one-shared-feature-module.md) | All notebooks and the deployed app build features from one tested module |
| [Pre-submission check against the rubric](pre-submission-check-against-the-rubric.md) | Before submitting, walk the rubric and last grade line by line and clean out draft traces |
| [Record decisions as ADRs](record-decisions-as-adrs.md) | Each decision gets a short numbered record of options tested, choice, why, consequences |
| [Review by rerunning from a fresh clone](review-by-rerunning-from-a-fresh-clone.md) | A step is merged only after a teammate reruns it from a clean checkout and checks numbers |
| [Save every result to a results index](save-every-result-to-a-results-index.md) | Every printed result, including failures, goes to a file listed in a results index |
| [Test every diverging path in a table](test-every-diverging-path-in-a-table.md) | Where two reasonable choices exist, run both and pick with numbers in a saved table |
| [Write pass rules before the stress test](write-pass-rules-before-the-stress-test.md) | Fix what counts as a pass before running stress tests, and report partial passes honestly |

## Results worth remembering (20)

| Note | In one line |
|---|---|
| [The live model warned for the June 2026 floods](the-live-model-warned-for-june-2026.md) | Without labels after Feb 2026 the live model drops recent floods (2023 PR-AUC 0.386 → 0.273) but warned all 6 documented flood region-weeks of June–July 2026 |
| [A fresh-clone test reproduced the results, once it found the code](fresh-clone-test-reproduced-the-results.md) | A fresh-clone test reproduced the labels and every baseline table byte for byte, but only after guessing the branch, and it stopped at Earth Engine |
| [A perfect rain forecast adds little](perfect-rain-forecast-adds-little.md) | Even the rain that actually fell during the week lifts 2023 PR-AUC by only 0.04–0.06, and the 95% range of the gain includes zero |
| [Bootstrap by the correlated unit](bootstrap-by-the-correlated-unit.md) | Resampling rows when rows are correlated gives intervals far too narrow |
| [Calibration data must span all periods](calibration-data-must-span-all-periods.md) | Calibrating on only the newest slice priced everyone at that slice's base rate |
| [Data gaps moved decisions more than models](data-gaps-moved-decisions-more-than-models.md) | Swapping models barely changed the answer; one coarse input swapped four of ten |
| [Features that encode the period hurt on the future](features-that-encode-the-period-hurt-on-the-future.md) | Calendar and slow macro features learn which period a row came from, not risk |
| [Hiding a column does not hide the group](hiding-a-column-does-not-hide-the-group.md) | Dropping a sensitive column rarely removes the group; other features act as proxies |
| [Land change adds nothing beyond rain](land-change-adds-nothing-beyond-rain.md) | Adding one-year land-cover change and five-year built-up growth to the main model did not help on 2023, and it hurt the random forest |
| [Land features help only when the region is unseen](land-features-help-only-unseen-regions.md) | Land features added nothing on 2023 but lifted tree models by ~0.04 PR-AUC when predicting an unseen region |
| [Large polygons drive most of the label disagreement](large-polygons-drive-label-disagreement.md) | Label-rule choices barely matter, except big polygons under an "any region touched" rule |
| [Leaky features top the leaderboard](leaky-features-top-the-leaderboard.md) | When many configurations are compared, the top scorers are usually the leaky ones |
| [Public sources corroborate some flood labels](public-sources-corroborate-some-flood-labels.md) | Public sources corroborated some flood labels and left most sampled records unclear |
| [Rarely reported regions get almost no alerts](rare-reporting-regions-get-almost-no-alerts.md) | The main model's top-3 alerts catch 64% of flood weeks in the denser regions but 4% in the sparser ones; a per-region floor lifts that to 54% at the same precision |
| [Reporting drift makes calibrated probabilities run low](reporting-drift-makes-calibrated-probabilities-run-low.md) | Every calibration option under-predicted 2022–23 (e.g. 8.5% vs 10.9%) because flood reports grow each year |
| [Scorer tests catch what metrics miss](scorer-tests-catch-what-metrics-miss.md) | Unit tests on the deployed scorer found gaps that aggregate metrics never showed |
| [Shuffled validation inflates scores](shuffled-validation-inflates-scores.md) | Shuffled splits overstate scores, most for flexible models that memorise units |
| [Simple models held up better over time](simple-models-held-up-better-over-time.md) | On future data, regularised logistic regression beat random forest and LightGBM |
| [The test years: better than rain alone, a little better than the calendar](test-years-beat-rain-baselines-not-clearly-seasonal.md) | On 2024-2025 the frozen model catches 56% of flood weeks in its top 3 and beats the rain baselines clearly, but beats the seasonal baseline only on recall, not clearly on PR-AUC |
| [Where and when beat rain alone (first baselines)](where-and-when-beat-rain-alone.md) | First baselines: the region-month flood rate beats rain-only models on 2023 |
