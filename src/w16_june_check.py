"""W16: would the live model have warned for the June-July 2026 floods? A case check, not a score.

There are no Groundsource labels after 3 Feb 2026, so this compares the live predictions (app/data/predictions_live
.parquet, from `python src/live.py`) with the floods documented in the news and by NADMO. The model was fitted on
2015-2025 and never saw 2026.

    python src/w16_june_check.py
Writes learnings/tables/w16_june_2026_check.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# region, week (Monday) of the documented flood, what happened, source
EVENTS = [
    ("Western", "2026-06-15", "Flooding collapses more than 24 buildings in Samreboi-Asankragwa (about 19 June)",
     "https://en.wikipedia.org/wiki/2026_Ghana_floods"),
    ("Central", "2026-06-15", "NADMO: 18 dead, over 5,000 affected in 13 districts (reported 22 June)",
     "https://www.citinewsroom.com/2026/06/central-region-floods-building-collapses-kill-18-displace-over-5000-nadmo/"),
    ("Central", "2026-06-22", "Same floods, week of the NADMO report",
     "https://www.citinewsroom.com/2026/06/central-region-floods-building-collapses-kill-18-displace-over-5000-nadmo/"),
    ("Greater Accra", "2026-06-29", "Floods on Monday 29 June; NADMO confirms 10 dead",
     "https://www.citinewsroom.com/2026/06/accra-floods-nadmo-confirms-10-deaths-rescue-efforts-ongoing/"),
    ("Volta", "2026-07-06", "NADMO: 54,000 displaced in 12 districts (reported 18 July, floods not yet receded)",
     "https://www.graphic.com.gh/news/general-news/ghana-news-floods-displace-54-000-in-volta-region.html"),
    ("Volta", "2026-07-13", "Same floods, week of the relief distribution (11 July)",
     "https://www.graphic.com.gh/news/general-news/ghana-news-floods-displace-54-000-in-volta-region.html"),
]


def main():
    p = pd.read_parquet(ROOT / "app" / "data" / "predictions_live.parquet")
    per_week = p.groupby("week_start").alert.sum()
    rows = []
    for region, wk, what, src in EVENTS:
        r = p[(p.region_name == region) & (p.week_start == wk)].iloc[0]
        rows.append({"region": region, "week_start": wk, "event": what, "rank": int(r.rank_in_week), "p": round(r.p, 3),
                     "p_lo": round(r.p_lo, 3), "p_hi": round(r.p_hi, 3), "warned": bool(r.alert),
                     "by": "top 3" if r.rank_in_week <= 3 else ("region floor" if r.above_floor else "-"),
                     "regions_warned_that_week": int(per_week[pd.Timestamp(wk)]), "source": src})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "learnings" / "tables" / "w16_june_2026_check.csv", index=False)
    print(out.drop(columns=["event", "source"]).to_string(index=False))
    print(f"warned in {out.warned.sum()} of {len(out)} documented region-weeks")


if __name__ == "__main__":
    main()
