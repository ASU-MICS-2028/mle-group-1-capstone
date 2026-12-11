# W15 · Contribution statement

**Liza Aikins** (derivations, related work and report editing)

**Derivations (W07, LO3).** I derived the maths behind our two model families: logistic regression, our main model, and the decision trees that random forests and LightGBM are built from. Each step is checked on the real data table by `src/derivation_checks.py`; all 15 checks pass and give the numbers in Section 5.5 and Appendix C. For example, each extra 10 mm of rain over seven days multiplies the odds of a flood by 1.37. [PR #29](https://github.com/ASU-MICS-2028/mle-group-1-capstone/pull/29), [PR #35](https://github.com/ASU-MICS-2028/mle-group-1-capstone/pull/35)

**Related work (W08, LO7).** I read seven sources in full, including the Groundsource paper and Obeng Junior's audit of it in West Africa, which led us to narrow our novelty claim. I pointed out that Ghansah's 92.3% measures land-cover accuracy, not flood prediction, and I cut two paywalled papers rather than cite them unread. [PR #30](https://github.com/ASU-MICS-2028/mle-group-1-capstone/pull/30)

**Report editing (W12).** I edited the report Joseph assembled so that it reads as one document. I removed contradictions between sections, aligned the class-weight wording with our review fix, stated which years each figure comes from, simplified dense paragraphs and completed the references, including the IFRC flood report.

**AI-use declaration.** I used Claude Code (Anthropic) to search for papers, draft my notes, sections and this statement, and write and run the derivation-check script. Every use is logged in changes 0011 and 0012 and in the `AI:` line of each commit. I read the cited papers, corrected the notes from my own reading and chose which papers to cut. I shared no raw data rows or personal data, and I take responsibility for all of this work.
