"""W10: weekly flood-risk dashboard for a NADMO regional officer (the usable artefact).

    streamlit run app/app.py                   # real predictions (make them with: python src/calibrate.py)
    streamlit run app/app.py -- --synthetic    # fake predictions, for building and demos without data

Two views:
- 2026 (live, the default): app/data/predictions_live.parquet from src/live.py, the live model (decision 0016) trained
  on 2015-2025 and scoring every week of 2026 up to this week. On Cloud Run the weekly job's copy is read from
  LIVE_URL (refreshed every Monday); the bundled file is the fallback.
- 2024-25 (test): data/processed/predictions_test.parquet (or the published copy in app/data/), the frozen main model
  (decisions 0010, 0013, 0014) trained on 2015-2023. Rebuild it with python src/final_test.py --verify.

"Replay week by week" (W17) steps the same map through every week of one year, with a ✕ where a flood was reported.

Alert rule, decision 0012: warn the 3 highest-risk regions each week, plus any region whose score is above its own
90th percentile of training-year scores ("unusual for this region"). The second part lets a region with few news
reports be warned after unusual rain; with top 3 alone, the 8 sparser regions were almost never warned.
"""
import os
import sys
import time
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import shapely
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from regions import load as load_regions  # noqa: E402

TOP_K = 3  # decision 0012: the 3 highest-risk regions each week, plus the region floor (computed in src/calibrate.py)
TOP, UNUSUAL = f"Top {TOP_K} this week", "Unusual for this region"
RISK_MAX = 0.4  # fixed colour scale, so a colour means the same risk in every week
# Blue theme (change 0031). Warnings: blue for the top 3, amber for "unusual for this region" (a second hue, so the
# two reasons stay apart for colour-blind readers too).
RED, MAROON, INK, MUTED, TINT, GREY = "#1D5FAE", "#0B2545", "#0B1F33", "#5B6B7F", "#EAF3FC", "#CDD6E0"
AMBER = "#E8913A"
RAMP = ["#EAF3FC", "#B9D7F3", "#6FA8DC", "#1D5FAE", "#0B2545"]  # one hue, light -> dark
LIVE_VIEW, TEST_VIEW = "2026 (live)", "2024–25 (test years)"


@st.cache_data(ttl=3600)
def live_predictions() -> pd.DataFrame | None:
    """The weekly job's copy (LIVE_URL, refreshed every Monday), else the bundled one."""
    url = os.environ.get("LIVE_URL")
    if url:
        try:
            if url.startswith("gs://"):  # private bucket, read with the service's own account
                import io
                from google.cloud import storage
                bucket, _, name = url[5:].partition("/")
                return pd.read_parquet(io.BytesIO(storage.Client().bucket(bucket).blob(name).download_as_bytes()))
            return pd.read_parquet(url)
        except Exception:  # job not run yet, or the bucket is unreachable: use the bundled copy
            pass
    f = ROOT / "app" / "data" / "predictions_live.parquet"
    return pd.read_parquet(f) if f.exists() else None


@st.cache_data
def predictions(synthetic: bool) -> pd.DataFrame:
    proc = ROOT / "data" / "processed"
    # data/processed/ on a machine that built the data; app/data/ holds the published copy (decision 0015), used live
    p = proc / "predictions_synthetic.parquet" if synthetic else next(
        (f for f in (proc / "predictions_test.parquet", ROOT / "app" / "data" / "predictions_test.parquet",
                     proc / "predictions.parquet") if f.exists()), proc / "predictions.parquet")
    if not p.exists():
        st.error(f"`{p.relative_to(ROOT)}` is missing. Run `python src/calibrate.py`"
                 f"{' --synthetic' if synthetic else ''} first (see the README).")
        st.stop()
    d = pd.read_parquet(p)
    if "alert" not in d:
        st.error(f"`{p.relative_to(ROOT)}` was made before the alert rule (decision 0012). Run `python src/calibrate.py`"
                 f"{' --synthetic' if synthetic else ''} again.")
        st.stop()
    band = p.with_name(p.stem + "_band.parquet")  # from src/uncertainty.py; optional
    if "p_lo" in d:
        pass
    elif band.exists():
        d = d.merge(pd.read_parquet(band), on=["region_id", "week_start"], how="left", validate="1:1")
    else:
        d["p_lo"] = d["p_hi"] = np.nan
    return d


@st.cache_data
def regions():
    g = load_regions()
    g["geometry"] = g.geometry.simplify(0.01)  # lighter map, same shapes at this scale
    # GeoJSON draws outer rings anticlockwise; the chart library (d3) wants clockwise, or it fills the whole world.
    g["geometry"] = shapely.orient_polygons(g.geometry.values, exterior_cw=True)
    return g


@st.cache_data
def region_points() -> pd.DataFrame:
    """One point inside each region (not the centroid, which can fall outside an odd shape), for the ✕ marks."""
    g = regions()
    pt = g.geometry.representative_point()
    return pd.DataFrame({"region_id": g.region_id, "lon": pt.x, "lat": pt.y})


def pct(x):
    return f"{x:.0%}" if x >= 0.01 else "<1%"


def week_table(df: pd.DataFrame, week) -> pd.DataFrame:
    """One week's 16 regions, highest risk first, with the columns the map, list and table show."""
    w = df[df.week_start == week].sort_values("p", ascending=False).reset_index(drop=True)
    w["watch"] = w.alert
    w["why_warned"] = np.select([w.rank_in_week <= TOP_K, w.above_floor], [TOP, UNUSUAL], "")
    w["risk"] = w.p.map(pct)
    has_band = w.p_lo.notna().all()
    w["range"] = [f"{pct(a)}–{pct(b)}" for a, b in zip(w.p_lo, w.p_hi)] if has_band else ""
    w["label_x"] = w.p_hi if has_band else w.p  # the % label sits just past the band
    w["rain_vs_normal"] = (w.rain_7d_mm - w.rain_7d_mm_normal).round(0)
    return w


def tips(prefix=""):
    return [alt.Tooltip(f"{prefix}region_name:N", title="Region"), alt.Tooltip(f"{prefix}risk:N", title="Flood risk"),
            alt.Tooltip(f"{prefix}range:N", title="Likely range (90%)"),
            alt.Tooltip(f"{prefix}rain_7d_mm:Q", title="Rain, last 7 days (mm)", format=".0f"),
            alt.Tooltip(f"{prefix}rain_7d_mm_normal:Q", title="Normal for the month (mm)", format=".0f"),
            alt.Tooltip(f"{prefix}why_warned:N", title="Warned because")]


def risk_map(w: pd.DataFrame, height: int = 470, floods: bool = False) -> alt.LayerChart:
    """The region map: risk colour on a fixed scale, solid outline = top 3, dashed = unusual for the region.
    floods=True adds a ✕ on each region with a reported flood that week (test years only; 2026 has no labels)."""
    # The map gets plain GeoJSON: each region's shape plus this week's numbers as its properties.
    cols = ["region_id", "region_name", "p", "risk", "range", "watch", "why_warned", "rain_7d_mm", "rain_7d_mm_normal"]
    g = regions()[["region_id", "geometry"]].merge(w[cols], on="region_id")
    geo = alt.InlineData(values=g.__geo_interface__, format=alt.DataFormat(property="features", type="json"))
    fill = alt.Color("properties.p:Q", title="Flood risk", scale=alt.Scale(domain=[0, RISK_MAX], range=RAMP, clamp=True),
                     legend=alt.Legend(format="%", orient="bottom", gradientLength=220))
    base = alt.Chart(geo).project(type="mercator")
    shapes = base.mark_geoshape(stroke="white", strokeWidth=1).encode(color=fill, tooltip=tips("properties."))
    ring = base.transform_filter(f"datum.properties.why_warned == '{TOP}'").mark_geoshape(fill=None, stroke=INK, strokeWidth=2.5)
    dash = base.transform_filter(f"datum.properties.why_warned == '{UNUSUAL}'").mark_geoshape(
        fill=None, stroke=INK, strokeWidth=2.5, strokeDash=[5, 3])
    layers = shapes + ring + dash
    if floods:
        hit = region_points().merge(w.loc[w.flood.eq(1), ["region_id", "region_name"]], on="region_id")
        # white with a dark edge, so the ✕ reads on both the palest and the darkest blue
        layers += alt.Chart(hit).mark_text(text="✕", fontSize=22, fontWeight="bold", color="white", stroke=INK,
                                           strokeWidth=1).encode(
            longitude="lon:Q", latitude="lat:Q",
            tooltip=[alt.Tooltip("region_name:N", title="Flood reported this week")]).project(type="mercator")
    return layers.properties(height=height)


REPLAY_DELAY = {"Slow": 1.2, "Normal": 0.7, "Fast": 0.3}  # seconds per week


def replay(df: pd.DataFrame, is_live: bool, start_week) -> None:
    """Step the map through every week of one year. Streamlit redraws the same spot each week; touching any
    control stops the replay (Streamlit reruns the page)."""
    st.subheader("Replay week by week")
    floods = not is_live and df.flood.notna().any()
    st.caption("Press ▶ to step the map through every week of a year, about a week per second."
               + (" ✕ = a flood was reported in that region that week. The count shows how many of those flood weeks "
                  "had a warning." if floods else " 2026 has no flood reports yet, so there are no ✕ marks."))
    years = sorted({pd.Timestamp(x).year for x in df.week_start.unique()})
    c1, c2, c3 = st.columns([1, 1.4, 1])
    year = c1.selectbox("Year", years, key="replay_year")
    speed = c2.select_slider("Speed", list(REPLAY_DELAY), value="Normal", key="replay_speed")
    c3.write("")  # line the button up with the other two controls
    play = c3.button("▶ Play", type="primary", width="stretch")
    weeks = [x for x in sorted(df.week_start.unique()) if pd.Timestamp(x).year == year]
    frame = st.empty()

    def draw(i, week, caught, flooded):
        w = week_table(df, week)
        warned = w[w.why_warned != ""].region_name.tolist()
        hit = w[w.flood.eq(1)].region_name.tolist() if floods else []
        with frame.container():
            left, right = st.columns([1.1, 1])
            left.altair_chart(risk_map(w, 420, floods), width="stretch")
            right.metric("Week starting", f"{pd.Timestamp(week):%d %b %Y}", help=f"Week {i + 1} of {len(weeks)} in {year}.")
            right.progress((i + 1) / len(weeks))
            right.markdown(f"**Warned ({len(warned)}):** {', '.join(warned)}")
            if floods:
                right.markdown(f"**Flood reported ({len(hit)}):** {', '.join(hit) if hit else 'none'}")
                right.metric(f"Flood weeks caught so far in {year}", f"{caught} of {flooded}" if flooded else "no floods yet",
                             help="A region-week with a reported flood counts as caught if that region was warned that "
                                  "week (top 3 or unusual for the region).")

    if not play:  # a still frame until ▶ is pressed: the week chosen above if it is in this year, else week 1
        i = weeks.index(start_week) if start_week in weeks else 0
        past = df[df.week_start.isin(weeks[:i + 1])]
        draw(i, weeks[i], int((past.flood.eq(1) & past.alert.astype(bool)).sum()) if floods else 0,
             int(past.flood.eq(1).sum()) if floods else 0)
        return
    caught = flooded = 0
    for i, week in enumerate(weeks):
        if floods:
            now = df[df.week_start == week]
            flooded += int(now.flood.eq(1).sum())
            caught += int((now.flood.eq(1) & now.alert.astype(bool)).sum())
        draw(i, week, caught, flooded)
        time.sleep(REPLAY_DELAY[speed])


def main():
    synthetic = "--synthetic" in sys.argv or os.environ.get("DASHBOARD_SYNTHETIC") == "1"
    st.set_page_config(page_title="Ghana weekly flood risk", layout="wide")
    live = None if synthetic else live_predictions()
    view = st.radio("Show", [LIVE_VIEW, TEST_VIEW] if live is not None else [TEST_VIEW], horizontal=True,
                    label_visibility="collapsed")
    is_live = view == LIVE_VIEW
    df = live if is_live else predictions(synthetic)

    st.title("Which regions should prepare for flooding this week?")
    st.caption("Chance of at least one **news-reported** flood in each of Ghana's 16 regions in the coming week, "
               "from the rain and soil wetness of the days before it and the month"
               + (". Live model, trained on 2015–2025 (decision 0016)." if is_live else ", plus recent floods. "
                  "These are the 2024–25 test weeks, which the frozen model never saw."))
    if synthetic:
        st.warning("**Practice data.** These numbers are made up, for building and demos only.")
    if is_live:
        st.caption(f"Updated {df.updated.iloc[0]}. Rain and soil data up to {pd.Timestamp(df.data_through.iloc[0]):%d %b %Y}.")

    weeks = sorted(df.week_start.unique())
    week = st.select_slider("Week starting (Monday)", options=weeks, value=weeks[-1],
                            format_func=lambda d: pd.Timestamp(d).strftime("%d %b %Y"))
    w = week_table(df, week)
    has_band = w.p_lo.notna().all()
    if is_live and w.provisional.any():
        st.warning("**Provisional week.** CHIRPS, the rain data the model learned from, arrives about 5 weeks late, so "
                   "this week uses NASA IMERG rain rescaled to match it. On 2026 weeks with both, the two gave the same "
                   "warning 91% of the time. The week is rescored with CHIRPS when it arrives.")

    # --- headline -------------------------------------------------------------------------------------------
    a, b, c = st.columns([2, 1, 1])
    top, unusual = w[w.why_warned == TOP].region_name, w[w.why_warned == UNUSUAL].region_name
    a.metric(f"Warn this week ({len(top) + len(unusual)} regions)", ", ".join(top) + (" + " + ", ".join(unusual) if len(unusual) else ""),
             help=f"The {TOP_K} highest-risk regions, plus any region whose risk is unusually high for that region "
                  "(above its own top 10% of weeks in the training years).")
    if len(unusual):
        a.caption(f"After the +: {UNUSUAL.lower()}, not in the top {TOP_K}.")
    b.metric("Highest risk", f"{pct(w.p.iloc[0])} · {w.region_name.iloc[0]}")
    c.metric("Typical region this week", pct(w.p.median()))

    # --- map and ranked list --------------------------------------------------------------------------------
    left, right = st.columns([1.1, 1])
    tip = tips()
    with left:
        st.subheader("Risk by region")
        st.altair_chart(risk_map(w), width="stretch")
        st.caption(f"Solid outline: the top {TOP_K}. Dashed outline: unusual for that region. "
                   f"Colours use a fixed 0–{RISK_MAX:.0%} scale.")

    # Order the regions by risk in pandas and pass the list. sort="-x" is dropped when the bar and text layers are
    # combined (Vega-Lite only keeps count/min/max sorts on a shared axis), and the chart fell back to A-Z.
    highest_first = w.sort_values("p", ascending=False).region_name.tolist()
    bars = alt.Chart(w).encode(
        y=alt.Y("region_name:N", sort=highest_first, title=None),
        x=alt.X("p:Q", title="Flood risk", axis=alt.Axis(format="%", grid=False)),
        tooltip=tip)
    bar = bars.mark_bar(cornerRadiusEnd=4, height=14).encode(
        color=alt.Color("why_warned:N", title=None, scale=alt.Scale(domain=[TOP, UNUSUAL, ""], range=[RED, AMBER, GREY]),
                        legend=alt.Legend(orient="bottom", values=[TOP, UNUSUAL])))
    label = bars.mark_text(align="left", dx=4, color=INK, fontSize=11).encode(x="label_x:Q", text="risk:N")
    layers = bar + label
    if has_band:  # uncertainty band (src/uncertainty.py): a thin line from the low to the high end of the 90% range
        layers = bar + bars.mark_rule(color=INK, strokeWidth=1.5).encode(x="p_lo:Q", x2="p_hi:Q") + label
    with right:
        st.subheader("All 16 regions, highest first")
        st.altair_chart(layers.properties(height=470), width="stretch")
        if has_band:
            st.caption("Thin line: how far the risk would move if the model had learned from a different sample of the "
                       "same training years (90% range). It shows how sure the number is, not a second forecast.")

    # --- replay ---------------------------------------------------------------------------------------------
    replay(df, is_live, week)

    # --- why this week --------------------------------------------------------------------------------------
    st.subheader("Why this week?")
    region = st.selectbox("Region", w.region_name, index=0)
    r = w[w.region_name == region].iloc[0]
    month = pd.Timestamp(week).strftime("%B")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Flood risk", pct(r.p), help="Calibrated chance of at least one news-reported flood this week."
              + (f" Likely range (90%): {r.range}." if has_band else ""))
    m2.metric("Rain, last 7 days", f"{r.rain_7d_mm:.0f} mm", f"{r.rain_7d_mm - r.rain_7d_mm_normal:+.0f} mm vs normal "
              f"for {month}", delta_color="inverse")
    m3.metric("Rain, last 30 days", f"{r.rain_30d_mm:.0f} mm", f"{r.rain_30d_mm - r.rain_30d_mm_normal:+.0f} mm vs normal",
              delta_color="inverse")
    if is_live:
        m4.metric("Soil wetness", f"{r.soil_moisture:.2f} m³/m³", help="ERA5-Land, top 7 cm, mean of the last 7 days.")
    else:
        m4.metric("Floods reported, last 4 weeks", f"{r.floods_prev_4w:.0f}",
                  help="Weeks in the last 4 with at least one reported flood in this region.")
    if r.why_warned == TOP:
        st.info(f"**Warned:** {region} is in the top {TOP_K} regions this week.")
    elif r.why_warned == UNUSUAL:
        st.info(f"**Warned:** {region} is not in the top {TOP_K}, but its risk is unusually high for {region}: "
                "above its own top 10% of weeks in the training years.")
    st.caption(f"Wettest single day in the last week: {r.rain_max1d_7d_mm:.0f} mm. Soil wetness: {r.soil_moisture:.2f} m³/m³. "
               f"'Normal' is this region's average for {month} over the training years.")

    hist = df[df.region_name == region].sort_values("week_start")
    line = alt.Chart(hist).mark_line(color=RED, strokeWidth=2).encode(
        x=alt.X("week_start:T", title=None, axis=alt.Axis(format="%b %Y")), y=alt.Y("p:Q", title="Flood risk", axis=alt.Axis(format="%")),
        tooltip=[alt.Tooltip("week_start:T", title="Week of", format="%d %b %Y"),
                 alt.Tooltip("p:Q", title="Flood risk", format=".0%"), alt.Tooltip("flood:Q", title="Flood reported (1 = yes)")])
    hits = alt.Chart(hist[hist.flood.eq(1)]).mark_point(shape="triangle-down", size=90, filled=True, color=MAROON).encode(
        x="week_start:T", y="p:Q", tooltip=[alt.Tooltip("week_start:T", title="Flood reported, week of", format="%d %b %Y")])
    now = alt.Chart(pd.DataFrame({"week_start": [week]})).mark_rule(color=MUTED, strokeDash=[4, 3]).encode(x="week_start:T")
    layers = line + hits + now
    if has_band:
        layers = alt.Chart(hist).mark_area(color=RED, opacity=0.15).encode(x="week_start:T", y="p_lo:Q", y2="p_hi:Q") + layers
    st.altair_chart(layers.properties(height=220, title=f"{region}: risk each week"
                    + (" (shaded: 90% range)" if has_band else "")
                    + (". Dashed line = the week shown above." if is_live else ". ▼ = a flood was reported that week. "
                       "Dashed line = the week shown above.")), width="stretch")

    # --- what this means ------------------------------------------------------------------------------------
    st.subheader("Read this before acting")
    st.markdown(f"""
- **A low score does not mean safe.** The model learned from floods that made the news. Floods in rural areas,
  or ones nobody wrote about, are missing from what it learned, so some regions look safer than they are.
- **2026 is live.** No news labels exist after February 2026, so the live model leaves out "floods in the last
  4 weeks". On 2018–2023 that cost little on average (PR-AUC 0.276 → 0.258), but more in a year of repeated floods
  like 2023 (0.386 → 0.273). In June–July 2026 it warned every region with a documented flood
  (Greater Accra, Central, Volta, Western).
- **The percentages held up in 2024–25:** on average the model said 7%, and 6.6% of region-weeks had a reported flood.
  Still, use the order (which region first) more than the exact number.
- **Who is warned:** the {TOP_K} highest-risk regions each week, plus any region whose risk is unusual *for that
  region*. The second part matters because regions with few news reports rarely reach the top {TOP_K}. In the
  2024–25 test this warned about 4 regions a week and caught 61% of flood weeks (top {TOP_K} alone: 56%); in the 8 less
  densely populated regions, 6 of 17 instead of 4 of 17. About 1 warning in 6 was followed by a reported flood.
- **Missed floods:** of the 43 flood weeks it missed in 2024–25, 20 came after a week no wetter than normal
  (river or dam water, or a storm inside the week), and 29 had no flood in the 4 weeks before.
- **Rain from the days before the week** drives the score, not a rain forecast. A storm that starts this week is
  not in it yet.
- Model: {df.model.iloc[0]}, calibration: {df.calibration.iloc[0]}, trained on {df.trained_on.iloc[0]}.
""")

    with st.expander("Table view (all regions this week)"):
        st.dataframe(w[["region_name", "risk", "range", "why_warned", "rain_7d_mm", "rain_7d_mm_normal", "rain_30d_mm"]
                       + ([] if is_live else ["floods_prev_4w"])].rename(columns={
                            "region_name": "Region", "risk": "Flood risk", "range": "Likely range (90%)", "why_warned": "Warned because",
                            "rain_7d_mm": "Rain 7 days (mm)", "rain_7d_mm_normal": "Normal 7 days (mm)",
                            "rain_30d_mm": "Rain 30 days (mm)", "floods_prev_4w": "Floods last 4 weeks"}),
                     hide_index=True, width="stretch")


main()
