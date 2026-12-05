"""Draw the W04 audit sample without displaying any event rows."""

import argparse
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path

import pyarrow.parquet as pq
from shapely import from_wkb


ROOT = Path(__file__).resolve().parents[1]
SEED = 553
SAMPLE_SIZE = 100


def priority(event_id, purpose):
    return hashlib.sha256(f"{SEED}:{purpose}:{event_id}".encode()).digest()


def allocate(counts):
    # Give each eligible region up to three places, then distribute the rest
    # proportionally to the eligible records remaining in each region.
    minimum = {region: min(3, count) for region, count in counts.items()}
    capacity = {region: counts[region] - n for region, n in minimum.items()}
    places = SAMPLE_SIZE - sum(minimum.values())
    total = sum(capacity.values())
    if places < 0 or places > total:
        raise ValueError("The requested sample cannot fit the regional allocation.")
    if not places:
        return minimum
    shares = {region: divmod(places * cap, total) for region, cap in capacity.items()}
    result = {region: minimum[region] + share[0] for region, share in shares.items()}
    order = sorted(shares, key=lambda region: (-shares[region][1], region))
    for region in order[: SAMPLE_SIZE - sum(result.values())]:
        result[region] += 1
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/interim/groundsource_ghana.parquet")
    parser.add_argument("--output", type=Path, default=ROOT / "data/w04/sample.json")
    args = parser.parse_args()
    source = args.input
    cols = ["uuid", "centroid_region", "start", "end", "area_km2", "geometry"]
    records = pq.read_table(source, columns=cols).to_pylist()
    eligible = [
        row for row in records
        if row["centroid_region"] and row["start"]
        and date(2015, 1, 1) <= row["start"].date() <= date(2025, 12, 31)
    ]
    if any(not row["uuid"] for row in eligible):
        raise ValueError("An eligible event lacks its record ID.")
    if len({row["uuid"] for row in eligible}) != len(eligible):
        raise ValueError("The sampling frame has duplicate record IDs.")
    counts = Counter(row["centroid_region"] for row in eligible)
    quotas = allocate(counts)
    picked = []
    for region, n in sorted(quotas.items()):
        candidates = (row for row in eligible if row["centroid_region"] == region)
        picked.extend(sorted(candidates, key=lambda row: priority(row["uuid"], "sample"))[:n])
    picked.sort(key=lambda row: priority(row["uuid"], "review-order"))
    assert len(picked) == SAMPLE_SIZE
    assert Counter(row["centroid_region"] for row in picked) == quotas

    audit = []
    for number, row in enumerate(picked, 1):
        point = from_wkb(row["geometry"]).representative_point()
        audit.append([
            number, row["centroid_region"], row["start"].date().isoformat(),
            row["end"].date().isoformat(), round(point.y, 4), round(point.x, 4),
            round(row["area_km2"], 2), row["uuid"],
        ])
    output = {
        "seed": SEED,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "counts": [[region, counts[region], quotas[region]] for region in sorted(counts)],
        "source_columns": pq.ParquetFile(source).schema_arrow.names,
        "rows": audit,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"Ghana records touching a region: {len(records)}; eligible centroid-dated records: {len(eligible)}")
    print(json.dumps({key: value for key, value in output.items() if key != "rows"}))


if __name__ == "__main__":
    main()
