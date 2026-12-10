# W15 · Contribution statement

**Liza Aikins** (derivations, related work and report editing)

**My role.** I owned two workstreams: the derivations (W07) and the related work (W08). I was also the editor of the whole report (W12).

**Derivations (W07, LO3).** My job was to show the maths behind the two kinds of model our team uses. The first is logistic regression, our main model, which turns rain and other features into a flood probability. The second is decision trees, which learn yes-or-no rules such as "more than 68 mm of rain this week?", and which random forests and LightGBM are built from. Each step is checked with numbers by `src/derivation_checks.py`. I brought the project's data table in from the shared Drive so the checks could run on real data instead of the synthetic table, and all 15 pass. They give the real numbers in §6: for example, every extra 10 mm of rain over seven days multiplies the odds of a flood by 1.37. In review, Joseph asked me to soften one claim, and I made that fix. [PR #29](https://github.com/ASU-MICS-2028/mle-group-1-capstone/pull/29), [PR #35](https://github.com/ASU-MICS-2028/mle-group-1-capstone/pull/35)

**Related work (W08, LO7).** I read seven papers in full, among them the Groundsource paper, Obeng Junior's audit of Groundsource in West Africa, and Nearing on Google Flood Hub, and used them to ground our design choices in §3. From my own notes, I pointed out that Ghansah's 92.3% measures land-cover accuracy, not flood prediction. I cut two papers I couldn't read in full, because their full texts were behind publisher paywalls that our university library does not cover, rather than cite them unread. The Obeng Junior audit led us to narrow our novelty claim. [PR #30](https://github.com/ASU-MICS-2028/mle-group-1-capstone/pull/30)

**Report editing (W12).** ⟨I will fill in when done.⟩

**AI-use declaration.** I used Claude Code (Anthropic) to search for and check papers, draft the source notes, the derivations and related-work drafts and this statement, and write and run the derivation-check script. Every use is logged in the AI-use tables of changes 0011 and 0012 and in the `AI:` line of each commit. I read the cited papers, corrected the notes from my own reading, and decided which papers to cut. I shared only shapes, counts and scores with the tool, never raw data rows, and no personal data was involved. I take responsibility for all of the work above.
