---
summary: Roberts et al. 2017 show random CV underestimates error on structured data; block by time or space
type: source
tags: [source, validation, related-work, lo7]
sources: [Roberts DR et al. (2017), Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure, Ecography 40(8), 913–929, doi:10.1111/ecog.02881]
---
# Blocked cross-validation for structured data (Roberts et al. 2017)

> **Read:** Liza, 5 Dec 2026. Claims below also checked against the full text by Claude Code (5 Dec). Key quotes: random CV on structured data results in "serious underestimation of predictive error"; blocking "may also unwittingly induce extrapolations … thus overestimating interpolation errors"; "We recommend that block cross-validation be used wherever dependence structures exist in a dataset, even if no correlation structure is visible in the fitted model residuals". Open PDF: https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf

**Claim.** When rows are linked in time, space or by group, random cross-validation puts near-copies of a test row in training. It then **underestimates prediction error**. The links persist in the model's residuals even when they don't show, and even with mixed or autoregressive models. The authors recommend **blocking**: hold out whole time periods, areas or groups.

**Their warning about blocking.** Holding out a block can force the model to **extrapolate** to predictor values it never saw in training, so blocked CV can *overstate* error for a model that will only ever interpolate. Choose blocks that match how the model will be used.

**Method.** A literature review plus simulations, written for ecology.

**Critique.** The guidance is general, so it doesn't tell us how big a block should be for weekly flood data. Ecology examples are mostly about space, while our main structure is time.

*Example:* the week after a big Accra storm is very likely to also be a flood week. With a random split, that week can sit in training while its neighbour is in the test set. The model "predicts" the test week from what is almost the same storm.

## For the capstone
This grounds decision 0004: train 2015–2022, tune 2023, test 2024–25, never shuffle. It also grounds leave-one-region-out as a spatial block. Their extrapolation warning fits our test years: 2024–25 has more news coverage than the training years (reporting drift).

## Related
- [Temporal split](temporal-split.md)
- [Temporal leakage in cross-validation](temporal-leakage-in-cross-validation.md)
- [Shuffled validation inflates scores](../learnings/shuffled-validation-inflates-scores.md)
