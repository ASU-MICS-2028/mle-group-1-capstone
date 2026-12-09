# Draft flood-label audit slide and speaking notes

## How reliable are our flood labels?

| Check | Finding |
|---|---|
| Public-source review | **27 of 100** records corroborated. **73** unresolved. |
| September 2018 satellite check | **4 of 8** affected regions had a same-week label. **6 of 8** matched within one week on either side. |

**Takeaway.** The model predicts reported flooding. A region can experience flooding even when the dataset has no label for it. [W04 audit](https://github.com/ASU-MICS-2028/mle-group-1-capstone/pull/28)

## Speaking notes

We wanted to know how well our dataset reflects flooding on the ground. We sampled 100 records and searched for public reports of flooding in the same place and around the same time. We found supporting evidence for 27. For the other 73, we couldn’t tell from the available sources. We also looked at one flood mapped by satellite. It affected eight regions, and our dataset had a label for four of those regions in the same week. That matters when interpreting the model. A low score can reflect gaps in reporting, so it should never be taken as assurance that a region is safe.

**AI-use declaration.** OpenAI Codex drafted the slide text and speaking notes from the recorded W04 aggregate results. No private data was uploaded.
