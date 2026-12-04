---
summary: Forson et al. map Greater Accra flood susceptibility with a frequency ratio from nine factors (AUROC 0.788)
type: source
tags: [source, flood, ghana, susceptibility, related-work, lo7]
sources: [Forson ED, Amponsah PO, Hagan GB, Sapah MS (2023), Frequency ratio-based flood vulnerability modeling over the Greater Accra Region of Ghana, Modeling Earth Systems and Environment 9(2), 2081–2100, doi:10.1007/s40808-022-01616-y (online 2022)]
---
# Greater Accra flood susceptibility by frequency ratio (Forson et al. 2023)

> **Read in full:** not yet (Liza). Checked so far: citation and abstract (4 Dec 2026). Our older notes give the year as 2022 (the online date); the issue is 2023.

**What they did.** They combined a flood inventory with **nine conditioning factors**, such as elevation, slope, drainage and land use, in GIS. They then weighted each factor class by how often floods fell in it (the frequency ratio). 70% of the inventory built the model and a random 30% tested it.

**What they found.** A map with five classes. About 21% of the region, 751 km², is "very high" susceptibility. Validation **AUROC 0.788**.

**Critique.** It's a **static** map: it says *where* floods happen, not *when*. The 70/30 split is random over flood locations, so nearby points end up on both sides, which is the inflation Roberts et al. warn about. AUROC on an inventory also doesn't tell you how many false alarms a user would get.

## For the capstone
This grounds the static features (elevation, slope, built-up, from W03): the literature uses them for "where". We add "when" with weekly rain, and we validate forward in time.

## Related
- [Ghansah et al. 2021](ghansah-2021-nasia-random-forest.md)
- [Roberts et al. 2017](roberts-2017-blocked-cross-validation.md)
- [Existing flood tools](existing-flood-tools.md)
