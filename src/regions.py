"""Ghana's 16 regions from geoBoundaries gbOpen GHA ADM1 (CC BY-SA 2.0), pinned snapshot.

    python src/regions.py            # download once into data/raw/geoboundaries/, then self-check
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "geoboundaries"
FILE = RAW / "geoBoundaries-GHA-ADM1.geojson"
# Pinned snapshot: boundaryID GHA-ADM1-69750345, 2021 boundaries, build Dec 12 2023 (geoBoundaries commit 9469f09).
# The "current" API moves and rejects plain Python requests (HTTP 403), so we fetch this exact file and check it.
URL = "https://github.com/wmgeolab/geoBoundaries/raw/9469f09/releaseData/gbOpen/GHA/ADM1/geoBoundaries-GHA-ADM1.geojson"
MD5 = "4f7060f8ba71fcf84390d455fbce2e34"


def download() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(URL, headers={"User-Agent": "mle-group-1-capstone"})
    FILE.write_bytes(urllib.request.urlopen(req).read())
    got = hashlib.md5(FILE.read_bytes()).hexdigest()
    if got != MD5:
        FILE.unlink()
        raise RuntimeError(f"geoBoundaries file changed: md5 {got}, expected {MD5}")


def load() -> gpd.GeoDataFrame:
    """16 rows: region_id (shapeISO), region_name, geometry in EPSG:4326."""
    if not FILE.exists():
        download()
    g = gpd.read_file(FILE)[["shapeISO", "shapeName", "geometry"]]
    g = g.rename(columns={"shapeISO": "region_id", "shapeName": "region_name"}).to_crs(4326)
    return g.sort_values("region_id").reset_index(drop=True)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))
    from synthetic import REGIONS

    g = load()
    assert len(g) == 16 and g.region_id.is_unique, len(g)
    assert set(g.region_id) == set(REGIONS), set(g.region_id) ^ set(REGIONS)
    print("passed: 16 regions, codes match the contract")
