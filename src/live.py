"""W16: the live model, scoring every week of 2026 up to this week (decision 0016).

    python src/live.py --fit      # once, needs data/processed/table.parquet: fit and export app/data/live_model.json
    python src/live.py            # weekly: fetch 2026 weather from Earth Engine, score, write the predictions
    python src/live.py --out gs://bucket/predictions_live.parquet   # the Cloud Run job writes here as well

The live model is the frozen specification (logistic L2 C=0.001, Platt on every earlier year, top 3 + region floor)
without `floods_prev_4w`: the news labels end on 3 Feb 2026, so no live week can know its recent floods
(learnings/tables/w16_no_history.csv measures what that costs). It is refitted on every labelled week, 2015-2025:
the test years were used once (decision 0014) and are now training data.

Rain: CHIRPS, the model's training source, arrives about 5 weeks late. For the days after CHIRPS's last day the job
uses NASA IMERG (a day late), rescaled to CHIRPS per region and calendar month from their 2015-2025 monthly totals.
Weeks that use any IMERG day are marked provisional and are rescored with CHIRPS once it arrives. Soil moisture
(ERA5-Land, about a week late) carries its last value forward for at most 14 days.
"""
import io
import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import live_score  # noqa: E402

APP = ROOT / "app" / "data"
MODEL = APP / "live_model.json"
PRED = APP / "predictions_live.parquet"
TABLES = ROOT / "learnings" / "tables"
FROM = pd.Timestamp("2025-12-01")  # 30+ days before the first 2026 week
FIRST_WEEK = pd.Timestamp("2026-01-05")
B, SEED, FLOOR_Q, TOP_K = 200, 553, 0.90, 3
COLS = ["rain_1d_mm", "rain_3d_mm", "rain_7d_mm", "rain_14d_mm", "rain_30d_mm", "rain_max1d_7d_mm",
        "soil_moisture", "month"]  # models.BASE without floods_prev_4w
SOURCES = {"chirps": ("UCSB-CHG/CHIRPS/DAILY", "precipitation", 5566),
           "era5": ("ECMWF/ERA5_LAND/DAILY_AGGR", "volumetric_soil_water_layer_1", 11132),
           "imerg": ("NASA/GPM_L3/IMERG_V07", "precipitation", 11132)}


# ---------------------------------------------------------------- fitting (local, needs the labelled table)
def fit_raw(train: pd.DataFrame):
    """The main model's logistic regression (decision 0010), scaler folded in: returns (columns, w, b)."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    train = train.sort_values("week_start", kind="stable")
    X = live_score.design(train, COLS)
    s = StandardScaler().fit(X)
    m = LogisticRegression(C=0.001, l1_ratio=0.0, solver="lbfgs", class_weight="balanced", max_iter=5000,
                           random_state=SEED).fit(s.transform(X), train.flood.to_numpy())
    w = m.coef_[0] / s.scale_
    return list(X.columns), w, float(m.intercept_[0] - (m.coef_[0] * s.mean_ / s.scale_).sum())


def raw(d, columns, w, b):
    X = live_score.design(d, COLS).reindex(columns=columns, fill_value=0.0).to_numpy()
    return live_score.sigmoid(X @ w + b)


def fit_member(train: pd.DataFrame, columns_all=None):
    """Logistic + Platt on every earlier year from 2018 (decision 0013), like calibrate.calibrated('platt', 'all')."""
    from sklearn.linear_model import LogisticRegression
    cols, w, b = fit_raw(train)
    yr = train.week_start.dt.year
    cs, cy = [], []
    for Y in sorted(set(yr[yr >= 2018])):
        before, this = train[yr < Y], train[yr == Y]
        cs.append(raw(this, *fit_raw(before)))
        cy.append(this.flood.to_numpy())
    z = live_score.logit(np.concatenate(cs)).reshape(-1, 1)
    pl = LogisticRegression(C=1e6, max_iter=1000).fit(z, np.concatenate(cy))
    if columns_all is not None:  # a bootstrap sample can miss a month: align to the main member's columns
        w = pd.Series(w, index=cols).reindex(columns_all, fill_value=0.0).to_numpy()
        cols = columns_all
    return cols, {"w": w.tolist(), "b": b, "a": float(pl.coef_[0][0]), "c": float(pl.intercept_[0])}


def fit():
    import models
    models.guard = lambda train, pred: None  # the live model trains on every labelled week, 2024-2025 included
    from calibrate import calibrated
    df = pd.read_parquet(ROOT / "data" / "processed" / "table.parquet")
    columns, main = fit_member(df)

    # self-check 1: member 0 = the scikit-learn pipeline the project used (calibrate.py), here on 2023 from 2015-22
    tr, te = df[df.week_start.dt.year < 2023], df[df.week_start.dt.year == 2023]
    c2, m2 = fit_member(tr)
    mine = live_score.score(te, {"cols": COLS, "columns": c2, "members": [m2], "floor": {}})
    ref = calibrated("platt", "all", cols=COLS)(tr, te)
    assert np.allclose(mine.p.to_numpy(), ref, atol=1e-9), np.abs(mine.p.to_numpy() - ref).max()

    floor = pd.Series(raw(df, columns, np.array(main["w"]), main["b"]), index=df.index).groupby(df.region_id).quantile(FLOOR_Q)
    weeks = df.week_start.unique()
    by_week = {w: g for w, g in df.groupby("week_start")}
    rng, members, t0 = np.random.default_rng(SEED), [main], time.time()
    for k in range(B):
        boot = pd.concat([by_week[w] for w in rng.choice(weeks, size=len(weeks), replace=True)], ignore_index=True)
        members.append(fit_member(boot, columns)[1])
        if k % 50 == 49:
            print(f"  {k + 1}/{B} bootstrap refits ({time.time() - t0:.0f} s)", flush=True)
    normal = df.groupby(["region_id", "month"])[["rain_7d_mm", "rain_30d_mm"]].mean().round(2)
    model = {"decision": "0016", "spec": "logistic L2 C=0.001, balanced, Platt on every earlier year from 2018, "
             "no floods_prev_4w", "trained_on": "2015-2025", "cols": COLS, "columns": columns,
             "floor": floor.round(8).to_dict(), "members": members,
             "normals": {f"{r}|{m}": v for (r, m), v in normal.to_dict("index").items()},
             "imerg_scale": imerg_scaling(df)}
    APP.mkdir(parents=True, exist_ok=True)
    MODEL.write_text(json.dumps(model, separators=(",", ":")))
    # self-check 2: the exported file scores the training table like the in-memory member 0
    back = live_score.score(df.head(500), live_score.load(MODEL))
    assert np.allclose(back.p_raw.to_numpy(), raw(df.head(500), columns, np.array(main["w"]), main["b"]))
    print(f"wrote {MODEL.relative_to(ROOT)} ({MODEL.stat().st_size / 1e3:.0f} KB), {len(members)} members")


# ---------------------------------------------------------------- Earth Engine
def ee_init():
    import ee
    import os
    import google.auth
    if os.environ.get("K_SERVICE") or os.environ.get("CLOUD_RUN_JOB"):  # Cloud Run: the job's service account
        creds, proj = google.auth.default(scopes=["https://www.googleapis.com/auth/earthengine",
                                                  "https://www.googleapis.com/auth/cloud-platform"])
        ee.Initialize(credentials=creds, project=os.environ.get("EE_PROJECT", proj))
    else:
        from weather import project
        ee.Initialize(project=project())
    return ee


def region_fc(ee):
    from regions import load
    g = load()
    g["geometry"] = g.geometry.simplify(0.01)  # as src/weather.py
    return ee.FeatureCollection(g[["region_id", "geometry"]].__geo_interface__)


def last_day(ee, name) -> pd.Timestamp:
    cid = SOURCES[name][0]
    c = ee.ImageCollection(cid).filterDate(str(date.today() - timedelta(days=120)), str(date.today() + timedelta(days=1)))
    return pd.Timestamp(ee.Date(c.aggregate_max("system:time_start")).format("YYYY-MM-dd").getInfo())


def daily(ee, fc, name, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """Region means per day for [start, end), fetched in month-sized pieces."""
    cid, band, scale = SOURCES[name]
    out = []
    for a in pd.date_range(start, end, freq="MS").union([start]):
        b = min(a + pd.offsets.MonthBegin(1), end)
        if a >= b:
            continue
        n = (b - a).days
        if name == "imerg":  # half-hourly mm/h -> daily mm
            col = ee.ImageCollection(ee.List.sequence(0, n - 1).map(lambda i: (lambda d: ee.ImageCollection(cid)
                  .filterDate(d, d.advance(1, "day")).select(band).sum().multiply(0.5).set("system:time_start", d.millis()))
                  (ee.Date(str(a.date())).advance(i, "day"))))
        else:
            col = ee.ImageCollection(cid).select(band).filterDate(str(a.date()), str(b.date()))

        def per_day(img):
            d = img.date().format("YYYY-MM-dd")
            return img.reduceRegions(fc, ee.Reducer.mean(), scale).map(lambda ft: ft.set("date", d).setGeometry(None))

        feats = col.map(per_day).flatten().getInfo()["features"]
        out.append(pd.DataFrame([{"region_id": f["properties"]["region_id"], "date": f["properties"]["date"],
                                  "value": f["properties"].get("mean")} for f in feats]))
    if not out:
        return pd.DataFrame(columns=["region_id", "date", "value"]).astype({"date": "datetime64[ns]"})
    d = pd.concat(out, ignore_index=True)
    d["date"] = pd.to_datetime(d.date)
    return d.dropna()


def imerg_scaling(df_unused=None) -> dict:
    """CHIRPS / IMERG monthly totals per region and calendar month, 2015-2025 (from IMERG's monthly product and our
    CHIRPS days). Clipped to 0.25-4. Saved to learnings/tables/w16_imerg_scaling.csv."""
    ee = ee_init()
    fc = region_fc(ee)
    ch = pd.read_parquet(ROOT / "data" / "interim" / "weather_daily.parquet")
    ch = ch[ch.date.between("2015-01-01", "2025-12-31")]
    ch_m = ch.groupby(["region_id", ch.date.dt.month]).rain_mm.sum()
    rows = []
    for y in range(2015, 2026):
        col = ee.ImageCollection("NASA/GPM_L3/IMERG_MONTHLY_V07").select("precipitation").filterDate(f"{y}-01-01", f"{y + 1}-01-01")

        def per_month(img):
            d = img.date().format("YYYY-MM-dd")
            return img.reduceRegions(fc, ee.Reducer.mean(), 11132).map(lambda ft: ft.set("date", d).setGeometry(None))
        for f in col.map(per_month).flatten().getInfo()["features"]:
            t = pd.Timestamp(f["properties"]["date"])
            rows.append({"region_id": f["properties"]["region_id"], "month": t.month,
                         "imerg_mm": f["properties"]["mean"] * 24 * t.days_in_month})  # mm/h -> mm per month
    im = pd.DataFrame(rows).groupby(["region_id", "month"]).imerg_mm.sum()
    s = pd.DataFrame({"chirps_mm": ch_m.rename_axis(["region_id", "month"]), "imerg_mm": im})
    s["scale"] = (s.chirps_mm / s.imerg_mm).clip(0.25, 4)
    s.round(3).reset_index().to_csv(TABLES / "w16_imerg_scaling.csv", index=False)
    return {f"{r}|{m}": v for (r, m), v in s.scale.round(4).items()}


def weather_2026(m: dict, imerg_from=None) -> tuple[pd.DataFrame, dict]:
    """Daily rain and soil moisture per region from FROM to yesterday. `imerg_from` forces IMERG from that day
    (used by the check against CHIRPS)."""
    ee = ee_init()
    fc = region_fc(ee)
    today = pd.Timestamp(date.today())
    last = {k: last_day(ee, k) for k in SOURCES}
    ch_end = min(last["chirps"], imerg_from - pd.Timedelta(days=1)) if imerg_from is not None else last["chirps"]
    rain = daily(ee, fc, "chirps", FROM, ch_end + pd.Timedelta(days=1)).rename(columns={"value": "rain_mm"})
    rain["rain_source"] = "CHIRPS"
    im_end = min(today, last["imerg"] + pd.Timedelta(days=1))
    if ch_end + pd.Timedelta(days=1) < im_end:
        im = daily(ee, fc, "imerg", ch_end + pd.Timedelta(days=1), im_end)
        k = im.region_id + "|" + im.date.dt.month.astype(str)
        im["rain_mm"] = im.value * k.map(m["imerg_scale"]).fillna(1.0)
        rain = pd.concat([rain, im.drop(columns="value").assign(rain_source="IMERG")], ignore_index=True)
    soil = daily(ee, fc, "era5", FROM, min(today, last["era5"] + pd.Timedelta(days=1))).rename(columns={"value": "soil_moisture"})
    d = rain.merge(soil, on=["region_id", "date"], how="left").sort_values(["region_id", "date"])
    d["soil_filled"] = d.soil_moisture.isna()
    d["soil_moisture"] = d.groupby("region_id").soil_moisture.ffill(limit=14)
    return d.reset_index(drop=True), {k: str(v.date()) for k, v in last.items()}


def features(d: pd.DataFrame) -> pd.DataFrame:
    from weather import weekly
    last_full = d.date.max()  # a week can be scored once its previous day is in
    weeks = pd.date_range(FIRST_WEEK, last_full + pd.Timedelta(days=1), freq="W-MON")
    w, _ = weekly(d[["region_id", "date", "rain_mm", "soil_moisture"]], weeks)
    imerg = d[d.rain_source == "IMERG"].date.min()
    soil_fill = d[d.soil_filled].date.min()
    w["provisional"] = False
    if pd.notna(imerg):
        w["provisional"] |= w.week_start - pd.Timedelta(days=1) >= imerg  # its 7-day rain uses IMERG
    if pd.notna(soil_fill):
        w["provisional"] |= w.week_start - pd.Timedelta(days=7) >= soil_fill
    w["month"] = w.week_start.dt.month
    return w.dropna(subset=COLS[:-1]).reset_index(drop=True)


def predict(w: pd.DataFrame, m: dict) -> pd.DataFrame:
    from synthetic import REGIONS
    s = live_score.score(w, m)
    p = pd.concat([w, s], axis=1)
    p["region_name"] = p.region_id.map(REGIONS)
    p["rank_in_week"] = p.groupby("week_start").p.rank(ascending=False, method="first").astype(int)
    p["alert"] = (p.rank_in_week <= TOP_K) | p.above_floor
    norm = pd.DataFrame([{"region_id": k.split("|")[0], "month": int(k.split("|")[1]), **v} for k, v in m["normals"].items()])
    p = p.merge(norm.rename(columns={"rain_7d_mm": "rain_7d_mm_normal", "rain_30d_mm": "rain_30d_mm_normal"}),
                on=["region_id", "month"], how="left")
    p["flood"], p["floods_prev_4w"] = np.nan, np.nan  # no labels after 3 Feb 2026
    p["model"], p["calibration"], p["trained_on"] = "logistic L2 C=0.001, no recent floods (decision 0016)", "platt_all", m["trained_on"]
    return p


def write(p: pd.DataFrame, out: str | None):
    buf = io.BytesIO()
    p.to_parquet(buf, index=False)
    APP.mkdir(parents=True, exist_ok=True)
    if out and out.startswith("gs://"):
        from google.cloud import storage
        bucket, _, name = out[5:].partition("/")
        blob = storage.Client().bucket(bucket).blob(name)
        blob.cache_control = "no-cache, max-age=0"
        blob.upload_from_string(buf.getvalue(), content_type="application/octet-stream")
        print(f"uploaded {out}")
    else:
        PRED.write_bytes(buf.getvalue())
        print(f"wrote {PRED.relative_to(ROOT)}")


def main():
    if "--fit" in sys.argv:
        return fit()
    m = live_score.load(MODEL)
    d, last = weather_2026(m)
    w = features(d)
    p = predict(w, m).assign(data_through=str(d.date.max().date()), chirps_through=last["chirps"],
                             updated=pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC"))
    assert p.groupby("week_start").size().eq(16).all() and p.p.between(0, 1).all()
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    write(p, out)
    print(f"{p.week_start.nunique()} weeks, {p.week_start.min().date()} to {p.week_start.max().date()}; "
          f"provisional weeks: {p[p.provisional].week_start.nunique()}; data: {last}")


if __name__ == "__main__":
    main()
