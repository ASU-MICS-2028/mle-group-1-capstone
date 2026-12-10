# Q&A crib sheet for the presentation

One short answer per likely question, with the file that backs it. Learn the answer, then read the file once, so you can go one level deeper if asked. Every number here is in [`learnings/results_index.md`](../learnings/results_index.md).

## Problem and data
**Why region-week, not district or day?** Some Groundsource flood areas are large, and when a flood counts for every region it touches, those big areas are where the label rules disagree. Finer units would make that problem worse. A Monday forecast for the coming week gives an office time to prepare. Districts are future work and need NADMO's records. → [decision 0003](../docs/decisions/0003-region-week-table-contract.md), [learning](../learnings/large-polygons-drive-label-disagreement.md)

**What is a "flood" in your data?** At least one news-reported flood whose area's centre falls in the region, counted in the week it started. That is why we always say *reported* floods. → [decision 0007](../docs/decisions/0007-label-rule.md), [0009](../docs/decisions/0009-retain-label-rule-after-audit.md)

**How good are the labels?** Noisy. The public-source review of 100 records corroborated 27 (region-weighted 32%, 22–41%). Joseph's hand recheck of 20 corroborated 11 (55%, 34–74%), or 9 counting only exact matches. One record was contradicted: a misprinted date from the 2023 Akosombo spill. Unclear does not mean false: many articles are gone. → `learnings/tables/w04_hand_check_20.csv`, [audit](flood-label-audit.md)

**Does the label rule change the result?** No. With the alternative rule (any overlap, drop areas over 500 km²), test PR-AUC is 0.38 against 0.33. → `w06_test_2024_2025.csv`

## Evaluation
**Why split by time, not at random?** A warning only ever predicts the future. Shuffled splits let the model see neighbouring weeks and overstate scores. We used train 2015–22, tune 2023 and test 2024–25, once. → [decision 0004](../docs/decisions/0004-temporal-split.md), [learning](../learnings/shuffled-validation-inflates-scores.md)

**Why PR-AUC and recall@3, not accuracy?** Only 6.6% of region-weeks flood, so saying "no flood" every week scores 93% accuracy and is useless. PR-AUC's chance level is the flood rate (0.066). Recall@3 matches the decision: which 3 regions to prepare. Its chance level is 3/16 = 19%. → [learning](../learnings/recall-at-k-has-a-chance-level.md)

**Why bootstrap by week?** Regions in the same week share the weather, so their rows are not independent. Resampling rows gives intervals that are too narrow. → [learning](../learnings/bootstrap-by-the-correlated-unit.md)

**How do we know you didn't tune on the test?** Decision 0014 froze the model, calibration and alert rule, and was committed before the run. `src/final_test.py` refuses to run twice. `--verify` re-creates it and checks it matches. → [decision 0014](../docs/decisions/0014-operating-point-frozen.md)

## Models
**Why logistic regression over LightGBM or random forest?** It was best on 2023 (PR-AUC 0.386, against LightGBM 0.300 and the seasonal baseline 0.251). Over 2018–2023 it was level with the best (0.276 against LightGBM + land 0.279; the ranges overlap). Being level, we took the simpler model: it is convex (one global optimum), its coefficients explain each score, and it held up better on future years. → [decision 0010](../docs/decisions/0010-main-model-logistic-regression.md), [learning](../learnings/simple-models-held-up-better-over-time.md)

**Why C = 0.001 (strong regularisation)?** Tuned on 2023. It also keeps the weights finite: Ahafo has no flood weeks, so without a penalty its weight runs to minus infinity (separation, derivation step 7). → [derivations](derivations.md)

**Why no land features?** They added nothing on 2023 once the model knows the region, because they barely change over time. They only help for a region the model has never seen (about +0.04 for tree models). → [decision 0011](../docs/decisions/0011-land-features-not-in-main-model.md)

**Why not use a rain forecast?** Even the rain that actually fell during the week, which is a perfect forecast, lifts 2023 PR-AUC by only 0.04–0.06, and the range includes zero. → [learning](../learnings/perfect-rain-forecast-adds-little.md)

**Why calibrate?** Class weights inflate probabilities: the mean prediction was 0.40 against a flood rate near 0.06. Platt scaling on all earlier years cut the Brier score from 0.173 to 0.063. On the test years it predicted 7.2% on average against 6.6% observed. → [decision 0013](../docs/decisions/0013-calibration-platt-on-all-earlier-years.md)

## Results
**Headline?** On 2024–25 the model scored PR-AUC 0.33 (0.23–0.44), against 0.28 for the seasonal baseline, 0.12 for rain only and 0.07 for chance. Its top 3 caught 56% of flood weeks. The alert rule caught 61% at about 4 warnings a week. → Table 6

**So it barely beats "where and when floods usually happen"?** On PR-AUC, the gain of +0.046 (−0.010 to +0.107) is not significant. On the decision that matters, its top 3 catches 9.9 points more flood weeks (+2.8 to +17.4), which is significant. Most of the skill is where and when; rain sharpens which regions make the top 3. Say this plainly. → `w06_test_paired.csv`

**Why only 1 warning in 6 followed by a flood?** The rule warns about 4 regions a week to catch 61%. Some "false" warnings may be real floods that were never reported. The cost of preparing is low next to a missed flood. → report §8

**What did it miss?** 43 flood weeks. 20 came after a week no wetter than normal, mostly in Volta, Eastern and Western: likely river or dam water, which we don't model. 29 had no flood in the 4 weeks before. → [learning](../learnings/missed-floods-came-without-local-rain.md)

**Any independent check?** GDACS lists two Ghana floods in 2024–25, both in Greater Accra. The dashboard warned Greater Accra in all 5 event weeks. Two events is weak evidence, and we say so. → [learning](../learnings/gdacs-floods-were-warned-but-are-few.md)

## Fairness and ethics
**Who does the model fail?** The 8 sparser regions, where floods are reported less. With the top 3 alone on 2023, it caught 1 of 28 flood weeks there. → [ethics pack](ethics_pack.md)

**What did you do about it?** We added a floor: also warn any region whose score is unusual *for that region* (above its own 90th percentile). On 2023 that took the sparser regions to 15 of 28, with precision unchanged. Warning a plain top 5 reached only 21%. On the test years: 4 of 17 → 6 of 17. It narrows the gap, but doesn't close it. → [decision 0012](../docs/decisions/0012-region-floor-alerts.md)

**Why not extrapolate the missing rural floods, as with bed nets in Prosit 1?** There, the gaps were missing at random, so medians and shrinkage toward the region were fair. Here the gaps follow the bias: rural floods are missing *because* they aren't reported. Filling them in from the cities would copy that bias, and we would have no labels left to check it. The model already extrapolates where it can: rain and soil coefficients are shared, so Ahafo gets a score with no floods on record. The fix is to estimate each region's reporting rate from an independent record, such as satellite maps or NADMO's DesInventar. → [next steps 2b](next_steps.md)

**Why the floor rule, not the cheaper cost threshold?** On 2023 a threshold at cost ratio 10 was about 10% cheaper. But the floor caught 15 of 28 sparser-region flood weeks against 10, never leaves a week without a warning, and doesn't depend on the probabilities staying calibrated as reporting grows. → report §6.3, Table 5

**Is there personal data?** No. The rows are regions and weeks. We never pasted data rows into an AI tool.

## Derivations (each member should explain both without notes)
**Logistic regression (§5.5, Appendix C):**
1. Log-odds → sigmoid.
2. Likelihood → log-loss.
3. Gradient = Xᵀ(p − y): each row pushes in proportion to its error.
4. At the optimum, the mean prediction equals the flood rate.
5. The Hessian XᵀWX is positive semi-definite, so the loss is convex: no closed form, but one global minimum.
6. L2 keeps the weights finite.
7. Class weights shift the probabilities, which is why we calibrate.

**Trees (§5.5, Appendix C):**
1. Greedy splits by impurity decrease.
2. Gini or entropy rather than error rate, because with rare floods most splits don't change the error.
3. Pruning by cost-complexity.
4. Random forest averages decorrelated trees.
5. Boosting fits trees to the gradient of the log-loss, which is the same p − y as logistic regression.

## Process and AI use
**How did you use AI?** Claude Code (Joseph, Alice, Liza) and OpenAI Codex (Germain) wrote and ran code, drafted documents and searched sources. Every change file has an AI-use table, and every commit has an `AI:` line. A human checked each number against the saved tables. → report §11, Appendix E

**Can someone reproduce it?** Yes. Clone the repo, follow the README, and `git diff learnings/tables/` shows whether you match. We re-ran this from a fresh clone on 10 Dec. → [learning](../learnings/fresh-clone-test-reproduced-the-results.md)

**What next?**
- NADMO district records as labels.
- River discharge (GloFAS) and dam-release signals for the misses.
- Pick a new floor on 2026 data.
- A season-long pilot with one regional office.

→ [next steps](next_steps.md)
