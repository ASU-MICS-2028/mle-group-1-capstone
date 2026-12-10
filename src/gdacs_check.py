"""After the test: did the frozen dashboard warn the regions GDACS recorded as flooded in 2024-25?
Same frozen predictions, an independent label source. Nothing in the model or the alert rule changes.

    python src/gdacs_check.py     # needs data/processed/predictions_test.parquet (python src/final_test.py --verify)

GDACS (www.gdacs.org, open, no account) lists only floods large enough for its global alerts. Its event list for
2024-01-01..2025-12-31, queried in 10-day windows (none hit the 100-event cap), has two Ghana floods; they are listed
below with their ids. Their polygons are downloaded to data/raw/gdacs/ (not committed).
"""
import json
import sys
import urllib.request
from pathlib import Path

import geopandas as gpd
import pandas as pd
import shapely

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from regions import load as load_regions  # noqa: E402

RAW = ROOT / "data" / "raw" / "gdacs"
OUT = ROOT / "learnings" / "tables" / "w06_test_gdacs_check.csv"
# (event id, episode id, first day, last day) from the GDACS event list, all "Green" alerts
EVENTS = [(1102687, 2, "2024-05-25", "2024-06-06"), (1103284, 1, "2025-05-18", "2025-05-20")]
URL = "https://www.gdacs.org/gdacsapi/api/polygons/getgeometry?eventtype=FL&eventid={}&episodeid={}"


def polygon(eid: int, ep: int):
    f = RAW / f"FL_{eid}_{ep}.geojson"
    if not f.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urllib.request.urlopen(URL.format(eid, ep), timeout=60).read())
    g = json.loads(f.read_text())
    shapes = [shapely.geometry.shape(x["geometry"]) for x in g["features"] if x["geometry"]["type"] in ("Polygon", "MultiPolygon")]
    assert shapes, f"no flood polygon in {f.name}"
    return shapely.union_all(shapes)


def main() -> None:
    pred = pd.read_parquet(ROOT / "data" / "processed" / "predictions_test.parquet")
    reg = load_regions()
    rows = []
    for eid, ep, a, b in EVENTS:
        hit = reg[reg.intersects(polygon(eid, ep))]
        # every Monday-start week that overlaps the event
        weeks = pd.date_range(pd.Timestamp(a) - pd.Timedelta(days=pd.Timestamp(a).weekday()), b, freq="7D")
        d = pred[pred.region_id.isin(hit.region_id) & pred.week_start.isin(weeks)]
        rows.append(d.assign(gdacs_event=f"{eid}-{ep}", event_dates=f"{a} to {b}"))
    out = pd.concat(rows)[["gdacs_event", "event_dates", "region_name", "week_start", "p", "rank_in_week", "alert", "flood"]]
    out = out.rename(columns={"flood": "news_label_flood"}).sort_values(["gdacs_event", "week_start", "rank_in_week"])
    out["p"] = out.p.round(3)
    out.to_csv(OUT, index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
