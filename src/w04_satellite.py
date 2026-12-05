"""Compare public GFD flood footprints with the capstone's reported labels."""

import argparse
import csv
import hashlib
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
import pyarrow.parquet as pq
import rasterio
from rasterio.features import geometry_mask, geometry_window
from rasterio.io import MemoryFile
from rasterio.warp import transform_geom
from rasterio.errors import WindowError
from shapely.geometry import box, shape


ROOT = Path(__file__).resolve().parents[1]
START = date(2015, 1, 1)
END = date(2018, 12, 31)
BOUNDARY_MD5 = "4f7060f8ba71fcf84390d455fbce2e34"


def monday(day):
    return day - timedelta(days=day.weekday())


def candidates(regions, catalogue):
    xmin, ymin, xmax, ymax = np.array([shape(r["geometry"]).bounds for r in regions]).T
    # Include nearby DFO polygons as well as Ghana tags. A mapped watershed
    # may extend beyond the DFO event polygon.
    nearby = box(min(xmin) - 1, min(ymin) - 1, max(xmax) + 1, max(ymax) + 1)
    result = {}
    with catalogue.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            start = datetime.strptime(row["Began"], "%m/%d/%Y").date()
            end = datetime.strptime(row["Ended"], "%m/%d/%Y").date()
            if start > END or end < START:
                continue
            parts = ElementTree.fromstring("<Root>" + row["geometry"] + "</Root>")
            coords = [
                tuple(map(float, coord.split(",")[:2]))
                for ring in parts.iter("coordinates")
                for coord in (ring.text or "").split()
            ]
            intersect = False
            if coords:
                xs, ys = zip(*coords)
                intersect = nearby.intersects(box(min(xs), min(ys), max(xs), max(ys)))
            if intersect or "ghana" in (row["Country"] + " " + row["OtherCountry"]).lower():
                result[int(row["ID"])] = (start, end)
    return result


def region_counts(archive, regions):
    totals = dict.fromkeys((r["properties"]["shapeISO"] for r in regions), 0)
    with ZipFile(archive) as zipped:
        tiffs = [file for file in zipped.namelist() if file.lower().endswith((".tif", ".tiff"))]
        if len(tiffs) != 1:
            raise ValueError("Expected one GFD GeoTIFF in the event archive.")
        with MemoryFile(zipped.read(tiffs[0])) as mem, mem.open() as raster:
            print("Raster bands:", raster.descriptions, "grid size:", raster.res, "CRS:", raster.crs)
            names = list(raster.descriptions)
            if "flooded" not in names or "jrc_perm_water" not in names:
                raise ValueError("The GeoTIFF did not identify the needed flood and water bands.")
            bands = [names.index(name) + 1 for name in ("flooded", "jrc_perm_water")]
            for region in regions:
                geometry = transform_geom("EPSG:4326", raster.crs, region["geometry"])
                try:
                    window = geometry_window(raster, [geometry])
                except WindowError:
                    continue
                flood, permanent = raster.read(bands, window=window, masked=True)
                inside = geometry_mask(
                    [geometry], out_shape=flood.shape,
                    transform=raster.window_transform(window), invert=True,
                )
                observed = np.ma.filled((flood == 1) & (permanent == 0), False)
                totals[region["properties"]["shapeISO"]] = int(np.count_nonzero(inside & observed))
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--satellite-dir", type=Path, default=ROOT / "data/w04/satellite")
    parser.add_argument("--boundaries", type=Path,
                        default=ROOT / "data/raw/geoboundaries/geoBoundaries-GHA-ADM1.geojson")
    parser.add_argument("--labels", type=Path, default=ROOT / "data/processed/labels.parquet")
    parser.add_argument("--output", type=Path, default=ROOT / "learnings/tables/w04_satellite_matches.csv")
    args = parser.parse_args()
    boundaries = args.boundaries.read_bytes()
    if hashlib.md5(boundaries).hexdigest() != BOUNDARY_MD5:
        raise ValueError("Ghana region boundaries differ from the pinned capstone snapshot.")
    regions = json.loads(boundaries)["features"]
    if len({region["properties"]["shapeISO"] for region in regions}) != 16:
        raise ValueError("Expected all 16 capstone regions.")
    events = candidates(regions, args.satellite_dir / "gfd-qc.csv")
    print("Candidate events:", sorted(events))
    archives = {}
    for event_id in events:
        files = list(args.satellite_dir.glob(f"DFO_{event_id}_*.zip"))
        if len(files) != 1:
            raise FileNotFoundError(f"Expected one archive for GFD event {event_id}.")
        archives[event_id] = files[0]

    labels = pq.read_table(args.labels, columns=["region_id", "week_start", "flood"])
    news = {
        (row["region_id"], row["week_start"].date()): bool(row["flood"])
        for row in labels.to_pylist()
    }
    detail = []
    for event_id, (start, end) in events.items():
        first = monday(start)
        active = [first + timedelta(weeks=i) for i in range((monday(end) - first).days // 7 + 1)]
        nearby = [first + timedelta(weeks=i) for i in (-1, 0, 1)]
        counts = region_counts(archives[event_id], regions)
        for region, cells in sorted(counts.items()):
            if cells:
                detail.append({
                    "event_id": event_id, "region_id": region,
                    "event_start": start, "event_end": end, "start_week": first,
                    "flooded_raster_cells": cells,
                    "report_exact_start_week": int(news[region, first]),
                    "report_within_one_week": int(any(news.get((region, wk)) for wk in nearby)),
                    "report_during_event": int(any(news.get((region, wk)) for wk in active)),
                })
    output = args.output
    with output.open("w", encoding="utf-8", newline="") as file:
        fields = [
            "event_id", "region_id", "event_start", "event_end", "start_week",
            "flooded_raster_cells", "report_exact_start_week", "report_within_one_week",
            "report_during_event",
        ]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(detail)
    for threshold in (1, 4):
        eligible = {(r["region_id"], r["start_week"]): r for r in detail
                    if r["flooded_raster_cells"] >= threshold}
        print("Minimum cells:", threshold, "region-weeks:", len(eligible),
              "with a start-week report:", sum(r["report_exact_start_week"] for r in eligible.values()),
              "with a report within 1 week:", sum(r["report_within_one_week"] for r in eligible.values()),
              "with a report during event:", sum(r["report_during_event"] for r in eligible.values()))


if __name__ == "__main__":
    main()
