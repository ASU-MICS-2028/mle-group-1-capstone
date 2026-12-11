# Decisions

One file per decision. Copy [`../templates/decision.md`](../templates/decision.md) and take the next number. A changed decision gets a **new** file that replaces the old one; the old file's status becomes `Replaced by NNNN`.

| # | Decision | Status | Date |
|---|---|---|---|
| [0001](0001-working-method.md) | Working method: issues + plan files + atomic logs | Accepted | 2026-11-15 |
| [0002](0002-project-flood-early-warning.md) | Project: weekly flood early warning (Option B); galamsey is the fallback | Accepted | 2026-11-09 |
| [0003](0003-region-week-table-contract.md) | Shared contract: one row per region per week | Accepted | 2026-11-15 |
| [0004](0004-temporal-split.md) | Split by time: train 2015–22, tune 2023, test 2024–25 | Accepted | 2026-11-09 |
| [0005](0005-public-repo-and-data-handling.md) | Public repo: no data, slides or transcripts committed | Accepted | 2026-11-15 |
| [0006](0006-workstream-owners.md) | Owners: Joseph holds the critical path, the rest drawn at random | Accepted | 2026-11-22 |
| [0007](0007-label-rule.md) | Label rule: centroid region, start week, keep all polygons | Accepted | 2026-11-23 |
| [0008](0008-land-features-hold-forward.md) | Land features: hold the last observed value forward, never interpolate | Accepted | 2026-12-03 |
| [0010](0010-main-model-logistic-regression.md) | Main model: logistic regression, L2, C = 0.001, weather + where/when | Accepted | 2026-12-04 |
| [0011](0011-land-features-not-in-main-model.md) | Land features: out of the main model; report the unseen-region gain | Accepted | 2026-12-04 |
| [0012](0012-region-floor-alerts.md) | Alerts: top 3 plus a per-region floor | Accepted | 2026-12-09 |
| [0013](0013-calibration-platt-on-all-earlier-years.md) | Calibration: Platt scaling fitted on every earlier year | Accepted | 2026-12-04 |
| [0014](0014-operating-point-frozen.md) | Operating point frozen before the test: top 3 + region floor | Accepted | 2026-12-10 |
| [0009](0009-retain-label-rule-after-audit.md) | Keep the label rule after the audit; call the target reported flooding | Accepted | 2026-12-03 |
| [0015](0015-publish-dashboard-predictions.md) | Publish the dashboard's two prediction files so it can run live (exception to 0005) | Accepted | 2026-12-10 |
| [0016](0016-live-model-for-2026.md) | Live model for 2026: refit on 2015–2025 without recent floods, updated weekly | Accepted | 2026-12-10 |
