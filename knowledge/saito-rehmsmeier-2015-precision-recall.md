---
summary: Saito & Rehmsmeier 2015 show precision-recall plots are more informative than ROC on imbalanced data
type: source
tags: [source, metrics, imbalance, related-work, lo7]
sources: [Saito T, Rehmsmeier M (2015), The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets, PLoS ONE 10(3), e0118432, doi:10.1371/journal.pone.0118432 (open access)]
---
# Precision-recall beats ROC on imbalanced data (Saito & Rehmsmeier 2015)

> **Read in full:** not yet (Liza). Checked so far: citation and abstract (4 Dec 2026).

**Claim.** With many more negatives than positives, a ROC curve can look good while most alerts are false. ROC's x-axis (the false-positive rate) divides by the huge number of negatives, so many false alarms still look like a small rate. Precision ("of the alerts, how many were real?") shows the problem directly. Their simulations and a literature analysis support this.

*Example:* 9,000 non-flood weeks and 600 flood weeks. A model raises 900 alerts and catches 450 floods. FPR = 450/9,000 = 5%, which looks fine on a ROC plot, but precision = 450/900 = 50%: half the alerts are false.

**Critique.** The examples come from bioinformatics. Also, PR-AUC's chance level is the base rate, so it can't be compared across test sets with different rates (2023 is 10.9%, the full period 6.4%) without stating the base rate.

## For the capstone
This grounds PR-AUC as our main metric (decision 0004 and the W05 harness), always reported next to the base rate.

## Related
- [Precision-recall AUC](precision-recall-auc.md)
- [Accuracy misleads on imbalanced data](accuracy-misleads-on-imbalanced-data.md)
- [Recall at an alert budget has a chance level](../learnings/recall-at-k-has-a-chance-level.md)
