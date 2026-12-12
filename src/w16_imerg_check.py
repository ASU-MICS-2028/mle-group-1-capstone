"""W16: is IMERG (rescaled) a fair stand-in for CHIRPS in the newest weeks?

Score the 2026 weeks CHIRPS already covers twice: once with CHIRPS (what the dashboard shows) and once as if only
IMERG had been available. Compare the rain, the risk and the warnings.

    python src/w16_imerg_check.py
Writes learnings/tables/w16_imerg_check.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import live  # noqa: E402
import live_score  # noqa: E402


def main():
    m = live_score.load(live.MODEL)
    d_ch, last = live.weather_2026(m)
    d_im, _ = live.weather_2026(m, imerg_from=live.FROM)
    covered = pd.Timestamp(last["chirps"])
    a = live.predict(live.features(d_ch), m)
    b = live.predict(live.features(d_im), m)
    k = ["region_id", "week_start"]
    x = a.merge(b, on=k, suffixes=("_chirps", "_imerg"))
    x = x[x.week_start - pd.Timedelta(days=1) <= covered]
    wet = x.month_chirps.between(4, 10)
    top = lambda d, s: set(zip(d.week_start, d.region_id))  # noqa: E731
    t3a = top(x[x.rank_in_week_chirps <= 3], "chirps")
    t3b = top(x[x.rank_in_week_imerg <= 3], "imerg")
    rows = [{"weeks": x.week_start.nunique(), "chirps_through": last["chirps"],
             "rain_7d_corr": np.corrcoef(x.rain_7d_mm_chirps, x.rain_7d_mm_imerg)[0, 1],
             "rain_7d_mean_chirps": x.rain_7d_mm_chirps.mean(), "rain_7d_mean_imerg": x.rain_7d_mm_imerg.mean(),
             "p_mean_abs_diff": (x.p_chirps - x.p_imerg).abs().mean(),
             "p_mean_abs_diff_apr_oct": (x.p_chirps - x.p_imerg)[wet].abs().mean(),
             "top3_same_share": len(t3a & t3b) / len(t3a),
             "alert_agreement": (x.alert_chirps == x.alert_imerg).mean(),
             "alerts_per_week_chirps": x.alert_chirps.sum() / x.week_start.nunique(),
             "alerts_per_week_imerg": x.alert_imerg.sum() / x.week_start.nunique()}]
    out = pd.DataFrame(rows).round(3)
    out.to_csv(ROOT / "learnings" / "tables" / "w16_imerg_check.csv", index=False)
    print(out.T.to_string())


if __name__ == "__main__":
    main()
