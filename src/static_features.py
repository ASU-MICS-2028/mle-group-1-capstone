"""W03: terrain, water, built-up and population features per region (and per year where they change).

    python src/static_features.py   # needs `earthengine authenticate` and EE_PROJECT in .env

Writes
  data/processed/static.parquet     region_id, year (2014-2024), features below. build_table.py joins
                                    week w to year(w) - 1, so a week only sees last year's value.
  data/processed/landcover.parquet  region_id, year (2015-2024), Dynamic World shares. For W14 only:
                                    there is no 2014, so it stays out of the main table.

No future data: a year never uses a GHSL epoch or WorldPop year after itself; missing later years
hold the last available value forward (decision 0008).
Earth Engine pulls are cached in data/interim/ee_cache/static_*.parquet.
"""
import sys
import warnings
from pathlib import Path

import ee
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from weather import CACHE, PROCESSED, project, region_fc  # noqa: E402

warnings.filterwarnings("ignore", category=DeprecationWarning)  # older asset IDs, chosen on purpose below
YEARS = range(2014, 2025)  # table weeks 2015-2025 use year - 1
NORTH = {"GH-NP", "GH-NE", "GH-SV", "GH-UE", "GH-UW"}


def reduce(img: ee.Image, fc, reducer, scale: int, name: str) -> pd.DataFrame:
    """One value per region per band, cached under name."""
    f = CACHE / f"static_{name}.parquet"
    if not f.exists():
        feats = img.reduceRegions(fc, reducer, scale, tileScale=4).map(lambda x: x.setGeometry(None)).getInfo()["features"]
        pd.DataFrame([x["properties"] for x in feats]).to_parquet(f)
        print(f"  {name}: {len(feats)} rows")
    return pd.read_parquet(f).set_index("region_id")


def area_km2(fc) -> pd.Series:
    return reduce(ee.Image.pixelArea().divide(1e6).rename("area_km2"), fc, ee.Reducer.sum(), 100, "area")["sum"].rename("area_km2")


def terrain(fc) -> pd.DataFrame:
    # Superseded by GLO30_2024_1 (same bands); kept for the ID in knowledge/copernicus-dem.md.
    dem_c = ee.ImageCollection("COPERNICUS/DEM/GLO30").select("DEM")
    dem = dem_c.mosaic().setDefaultProjection(dem_c.first().projection())
    img = dem.rename("elev_mean_m").addBands(ee.Terrain.slope(dem).rename("slope_mean_deg"))
    return reduce(img, fc, ee.Reducer.mean(), 90, "terrain")[["elev_mean_m", "slope_mean_deg"]]


def water(fc) -> pd.DataFrame:
    occ = ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence").unmask(0)
    img = occ.gte(50).rename("surface_water_share")  # water in at least half of observations, 1984-2021
    return reduce(img, fc, ee.Reducer.mean(), 90, "water")[["mean"]].rename(columns={"mean": "surface_water_share"})


def rivers(fc) -> pd.Series:
    f = CACHE / "static_rivers.parquet"
    if not f.exists():
        riv = ee.FeatureCollection("WWF/HydroSHEDS/v1/FreeFlowingRivers")

        def per_region(r):
            g = r.geometry()
            km = riv.filterBounds(g).map(lambda x: x.set("km", x.intersection(g, 100).length(100).divide(1000)))
            return ee.Feature(None, {"region_id": r.get("region_id"), "river_km": km.aggregate_sum("km")})

        feats = fc.map(per_region).getInfo()["features"]
        pd.DataFrame([x["properties"] for x in feats]).to_parquet(f)
        print(f"  rivers: {len(feats)} rows")
    return pd.read_parquet(f).set_index("region_id")["river_km"]


def builtup(fc) -> pd.DataFrame:
    """GHSL built-up share per 5-year epoch (2005, 2010, 2015, 2020: observed, not projected)."""
    rows = []
    for e in (2005, 2010, 2015, 2020):
        img = ee.Image(f"JRC/GHSL/P2023A/GHS_BUILT_S/{e}").select("built_surface").divide(1e4).rename("share")  # m² per 100 m cell
        rows.append(reduce(img, fc, ee.Reducer.mean(), 100, f"ghsl_{e}")[["mean"]].rename(columns={"mean": e}))
    return pd.concat(rows, axis=1)  # region × epoch


def population(fc) -> pd.DataFrame:
    """WorldPop GP 100 m people per region, 2014-2020 (superseded R2025A starts at 2015 and projects past 2024)."""
    c = ee.ImageCollection("WorldPop/GP/100m/pop").filter(ee.Filter.eq("country", "GHA"))
    rows = []
    for y in range(2014, 2021):
        img = c.filter(ee.Filter.eq("year", y)).first().select("population")
        rows.append(reduce(img, fc, ee.Reducer.sum(), 100, f"pop_{y}")[["sum"]].rename(columns={"sum": y}))
    return pd.concat(rows, axis=1)  # region × year


def landcover(fc) -> pd.DataFrame:
    """Dynamic World mean class probability per region-year, 2015 (from June) to 2024."""
    bands = ["built", "trees", "crops", "water"]
    out = []
    for y in range(2015, 2025):
        img = ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1").filterDate(f"{y}-01-01", f"{y + 1}-01-01").select(bands).mean()
        df = reduce(img.rename([f"dw_{b}" for b in bands]), fc, ee.Reducer.mean(), 500, f"dw_{y}")
        out.append(df[[f"dw_{b}" for b in bands]].assign(year=y))
    return pd.concat(out).reset_index()[["region_id", "year", *[f"dw_{b}" for b in bands]]]


def held(by_period: pd.DataFrame, period) -> pd.DataFrame:
    """For each year, the latest column at or before it (never a later one)."""
    cols = sorted(by_period.columns)
    return pd.concat({y: by_period[max(c for c in cols if c <= period(y))] for y in YEARS}, names=["year"]).rename("v")


def build(fc) -> pd.DataFrame:
    area = area_km2(fc)
    const = terrain(fc).join(water(fc)).join((rivers(fc) / area).rename("river_density_km_per_km2"))
    ghsl = builtup(fc)
    growth = pd.DataFrame({e: ghsl[e] - ghsl[e - 5] for e in (2010, 2015, 2020)})
    pop = population(fc).div(area, axis=0)
    yearly = pd.concat({
        "builtup_share": held(ghsl, lambda y: y),
        "builtup_growth_5y": held(growth, lambda y: y),
        "pop_density_per_km2": held(pop, lambda y: y),
    }, axis=1)
    df = yearly.reset_index()  # columns year, region_id, ...
    df = df.merge(const.reset_index(), on="region_id")
    return df.sort_values(["region_id", "year"]).reset_index(drop=True)


def check(df: pd.DataFrame, lc: pd.DataFrame) -> None:
    assert len(df) == 16 * len(YEARS) and not df.duplicated(["region_id", "year"]).any()
    assert df.notna().all().all(), df.isna().sum()
    for c in ["builtup_share", "surface_water_share", "builtup_growth_5y"]:
        assert df[c].between(-1, 1).all(), c
    last = df[df.year == 2024].set_index("region_id")
    assert last.builtup_share.idxmax() == "GH-AA" and last.pop_density_per_km2.idxmax() == "GH-AA", "Greater Accra should top both"
    assert last.pop_density_per_km2.nsmallest(3).index.isin(NORTH | {"GH-OT", "GH-BE"}).all(), "lowest density should be north or middle belt"
    assert last.surface_water_share.idxmax() in {"GH-TV", "GH-OT", "GH-BE", "GH-EP"}, "Lake Volta should dominate water share"
    # No future: 2014 uses the 2010 epoch, 2019 the 2015 epoch, 2024 holds the 2020 epoch.
    by = df.set_index(["region_id", "year"]).builtup_share
    assert (by.xs(2015, level="year") == by.xs(2019, level="year")).all()
    assert (by.xs(2020, level="year") == by.xs(2024, level="year")).all()
    pop = df.set_index(["region_id", "year"]).pop_density_per_km2
    assert (pop.xs(2020, level="year") == pop.xs(2024, level="year")).all()
    assert len(lc) == 16 * 10 and lc.notna().all().all()
    assert lc[lc.year == 2024].set_index("region_id").dw_built.idxmax() == "GH-AA"


def main() -> None:
    ee.Initialize(project=project())
    CACHE.mkdir(parents=True, exist_ok=True)
    fc = region_fc()
    df, lc = build(fc), landcover(fc)
    check(df, lc)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_parquet(PROCESSED / "static.parquet", index=False)
    lc.to_parquet(PROCESSED / "landcover.parquet", index=False)
    print(f"passed: static {df.shape}, landcover {lc.shape}")
    print(df[df.year == 2024].set_index("region_id").drop(columns="year").round(3).to_string())


if __name__ == "__main__":
    main()
