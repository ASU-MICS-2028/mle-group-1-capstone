"""W10: weekly flood-risk dashboard for a NADMO regional officer (the usable artefact).

    streamlit run app/app.py                   # real predictions (make them with: python src/calibrate.py)
    streamlit run app/app.py -- --synthetic    # fake predictions, for building and demos without data

Two views:
- 2026 (live, the default): app/data/predictions_live.parquet from src/live.py, the live model (decision 0016) trained
  on 2015-2025 and scoring every week of 2026 up to this week. On Cloud Run the weekly job's copy is read from
  LIVE_URL (refreshed every Monday); the bundled file is the fallback.
- 2024-25 (test): data/processed/predictions_test.parquet (or the published copy in app/data/), the frozen main model
  (decisions 0010, 0013, 0014) trained on 2015-2023. Rebuild it with python src/final_test.py --verify.

The region map is a weather-station board (W17, after the deck's animations): regions coloured by risk, warned regions
pulsing, and an animated weather symbol on each region from its own rain in the 7 days before the week. "Replay week by
week" steps that map and a bar race of the 16 regions through one year in the browser, with a ✕ where a flood was reported.

Alert rule, decision 0012: warn the 3 highest-risk regions each week, plus any region whose score is above its own
90th percentile of training-year scores ("unusual for this region"). The second part lets a region with few news
reports be warned after unusual rain; with top 3 alone, the 8 sparser regions were almost never warned.
"""
import os
import sys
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
def region_shapes() -> tuple[pd.DataFrame, tuple[float, float]]:
    """Each region as an SVG path for the animated map, plus one point inside it for the ✕ marks.
    Ghana spans 5-11°N, so a flat projection with the longitude scaled by cos(latitude) is close enough at this size."""
    g = regions()
    minx, miny, maxx, maxy = g.total_bounds
    kx = np.cos(np.radians((miny + maxy) / 2))
    scale = 600 / ((maxx - minx) * kx)

    def xy(lon, lat):
        return (lon - minx) * kx * scale, (maxy - lat) * scale

    def ring(coords):
        pts = [xy(x, y) for x, y in coords]
        return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"

    rows = []
    for rid, geom in zip(g.region_id, g.geometry):
        polys = getattr(geom, "geoms", [geom])
        d = "".join(ring(poly.exterior.coords) + "".join(ring(i.coords) for i in poly.interiors) for poly in polys)
        pt = geom.representative_point()  # inside the shape, unlike the centroid of an odd shape
        cx, cy = xy(pt.x, pt.y)
        rows.append({"region_id": rid, "d": d, "cx": cx, "cy": cy})
    return pd.DataFrame(rows), (600.0, (maxy - miny) * scale)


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


def ramp_colour(p: float) -> str:
    """The risk colour on the fixed 0-RISK_MAX scale, interpolated between the RAMP stops (as the old map did)."""
    t = min(max(p / RISK_MAX, 0.0), 1.0) * (len(RAMP) - 1)
    i = min(int(t), len(RAMP) - 2)
    a, b = (np.array([int(c[k:k + 2], 16) for k in (1, 3, 5)]) for c in (RAMP[i], RAMP[i + 1]))
    return "#" + "".join(f"{int(round(v)):02x}" for v in a + (b - a) * (t - i))


# Weather symbol for each region, from its rain in the 7 days before the week (the model's main input).
WEATHER = [(5, "sun", "Dry"), (15, "partly", "Light rain"), (40, "rain", "Rain"), (np.inf, "storm", "Heavy rain")]
SUN, CLOUD, CLOUD_DARK, DROP, BOLT = "#F2B53A", "#FFFFFF", "#8C9BAD", "#3F7FC6", "#F2B53A"
CLOUD_PATH = "M-13,7 h25 a7,7 0 0 0 1,-14 a10,10 0 0 0 -18,-4 a8,8 0 0 0 -8,18 z"


def weather_kind(mm: float) -> tuple[str, str]:
    return next((kind, label) for top, kind, label in WEATHER if mm < top)


def weather_icon(kind: str, x: float, y: float, k: float = 2.0, delay: float = 0.0) -> str:
    """One animated weather symbol centred on (x, y): sun rays turn, drops fall, the storm's bolt flashes."""
    sun = (f'<g class="wx-sun"><circle r="7" fill="{SUN}"/>'
           + "".join(f'<line x1="0" y1="-10" x2="0" y2="-13" stroke="{SUN}" stroke-width="2" stroke-linecap="round" '
                     f'transform="rotate({a})"/>' for a in range(0, 360, 45)) + "</g>")
    cloud = lambda fill: f'<path d="{CLOUD_PATH}" fill="{fill}" stroke="{MUTED}" stroke-width="0.8"/>'  # noqa: E731
    drops = "".join(f'<line class="wx-drop" style="animation-delay:{delay + d:.2f}s" x1="{dx}" y1="10" x2="{dx - 2}" y2="15" '
                    f'stroke="{DROP}" stroke-width="2" stroke-linecap="round"/>' for dx, d in ((-7, 0), (0, .35), (7, .7)))
    body = {"sun": sun,
            "partly": f'<g transform="translate(6,-8) scale(.8)">{sun}</g><g transform="translate(-3,3)">{cloud(CLOUD)}</g>',
            "rain": cloud(CLOUD) + drops,
            "storm": cloud(CLOUD_DARK) + drops + f'<path class="wx-bolt" d="M1,6 l-5,8 h4 l-3,7 l8,-10 h-4 l3,-5 z" fill="{BOLT}"/>'}[kind]
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k})">{body}</g>'


MAP_CSS = """<style>
body{margin:0;font-family:"Source Sans Pro",sans-serif;background:transparent;color:INK}
.fm-wrap svg{display:block;margin:0 auto;max-width:100%;overflow:visible}
.wx-sun{animation:wx-turn 14s linear infinite}
@keyframes wx-turn{to{transform:rotate(360deg)}}
.wx-drop{animation:wx-fall 1s ease-in infinite;opacity:0}
@keyframes wx-fall{0%{transform:translateY(-3px);opacity:0}20%{opacity:1}100%{transform:translateY(8px);opacity:0}}
.wx-bolt{animation:wx-flash 2.8s steps(1) infinite}
@keyframes wx-flash{0%,8%,16%{opacity:1}4%,12%,20%,100%{opacity:0}}
.fm-water{animation:fm-rise 2.6s ease-in-out infinite;fill-opacity:.15}
@keyframes fm-rise{0%,100%{fill-opacity:.06}50%{fill-opacity:.45}}
.fm-x{animation:fm-pop .5s ease-out both;transform-box:fill-box;transform-origin:center}
@keyframes fm-pop{from{transform:scale(0);opacity:0}to{transform:scale(1);opacity:1}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.wx-drop{opacity:1}}
.fm-legend{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:center;font-size:12px;color:MUTED;margin:6px 4px 0}
.fm-legend svg{vertical-align:middle}
.fm-ramp{width:130px;height:10px;border-radius:3px;background:linear-gradient(90deg,RAMP)}
</style>""".replace("MUTED", MUTED).replace("RAMP", ",".join(RAMP)).replace("INK", INK)


def map_legend(floods: bool) -> str:
    lo, keys = 0, []
    for top, kind, label in WEATHER:
        rng = f"under {top:.0f} mm" if lo == 0 else (f"{lo:.0f}–{top:.0f} mm" if np.isfinite(top) else f"{lo:.0f}+ mm")
        keys.append(f'<span><svg width="30" height="30" viewBox="-18 -22 38 42">{weather_icon(kind, 0, 0, k=1)}</svg>'
                    f'{label} ({rng})</span>')
        lo = top
    return (f'<div class="fm-legend"><span>0%</span><span class="fm-ramp"></span><span>{RISK_MAX:.0%}+ flood risk</span>'
            f'<span>━ top {TOP_K}</span><span>┅ unusual for the region</span>'
            + ("<span>✕ flood reported</span>" if floods else "") + "</div>"
            f'<div class="fm-legend">Rain in the 7 days before the week: {"".join(keys)}</div>')


def esc(t) -> str:
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def region_tip(r, floods: bool) -> str:
    label = weather_kind(r.rain_7d_mm)[1]
    return (f"{r.region_name}: {r.risk} flood risk" + (f" (likely {r.range})" if r.range else "")
            + f"\nRain, last 7 days: {r.rain_7d_mm:.0f} mm ({label.lower()}; normal {r.rain_7d_mm_normal:.0f} mm)"
            + (f"\nWarned: {r.why_warned}" if r.why_warned else "")
            + ("\nFlood reported this week" if floods and r.flood == 1 else ""))


def flood_map(w: pd.DataFrame, floods: bool = False, height: int = 470, uid: str = "main") -> str:
    """The region map as a weather-station board (the deck's animations, driven by the data): regions coloured by
    risk on the fixed scale, warned regions pulsing like rising water (solid outline = top 3, dashed = unusual for
    the region), and on each region an animated weather symbol from its own rain in the 7 days before the week,
    with the millimetres under it. floods=True adds a ✕ beside the symbol where a flood was reported (test years).
    Pure CSS animation, no script; it stops for visitors who ask their system for reduced motion."""
    shapes, (W, H) = region_shapes()
    m = shapes.merge(w, on="region_id")
    paths, water, icons = [], [], []
    for n, r in enumerate(m.itertuples()):
        kind = weather_kind(r.rain_7d_mm)[0]
        t = f"<title>{esc(region_tip(r, floods))}</title>"
        paths.append(f'<path d="{r.d}" fill="{ramp_colour(r.p)}" stroke="white" stroke-width="1.2">{t}</path>')
        if r.why_warned:
            dash = ' stroke-dasharray="7 4"' if r.why_warned == UNUSUAL else ""
            water.append(f'<path class="fm-water" d="{r.d}" fill="{RED}" stroke="{INK}" stroke-width="3"{dash}>{t}</path>')
        mark = (f'<text class="fm-x" x="{r.cx + 38:.1f}" y="{r.cy - 6:.1f}" text-anchor="middle" dominant-baseline="central" '
                f'font-size="26" font-weight="700" fill="white" stroke="{INK}" stroke-width="1.2">✕</text>'
                if floods and r.flood == 1 else "")
        icons.append(f'<g class="wx">{t}{weather_icon(kind, r.cx, r.cy - 10, delay=(n % 4) * 0.2)}'
                     f'<text x="{r.cx:.1f}" y="{r.cy + 34:.1f}" text-anchor="middle" font-size="16" font-weight="600" '
                     f'fill="{INK}" stroke="white" stroke-width="3" paint-order="stroke">{r.rain_7d_mm:.0f} mm</text>{mark}</g>')
    css, legend = MAP_CSS, map_legend(floods)
    pad = 20
    svg = (f'<svg viewBox="-20 {-pad} {W + 60:.0f} {H + 2 * pad:.0f}" style="height:{height}px" role="img" '
           f'aria-label="Weather and flood risk in Ghana\'s 16 regions">{"".join(paths)}{"".join(water)}{"".join(icons)}</svg>')
    return f'{css}<div class="fm-wrap">{svg}</div>{legend}'


def show_flood_map(w: pd.DataFrame, floods: bool = False, height: int = 470, uid: str = "main") -> None:
    """Draw flood_map in its own frame: st.html strips <svg>; st.iframe keeps it, with the hover titles.
    The HTML is built here from the predictions file (region names escaped), never from user input."""
    st.iframe(flood_map(w, floods, height, uid), height=height + 115)  # room for the two-line legend


def ranked_bars(w: pd.DataFrame, height: int = 470) -> alt.LayerChart:
    """All 16 regions, highest first, coloured by why they were warned, with the 90% band when it exists."""
    # Order the regions by risk in pandas and pass the list. sort="-x" is dropped when the bar and text layers are
    # combined (Vega-Lite only keeps count/min/max sorts on a shared axis), and the chart fell back to A-Z.
    highest_first = w.sort_values("p", ascending=False).region_name.tolist()
    bars = alt.Chart(w).encode(
        y=alt.Y("region_name:N", sort=highest_first, title=None),
        x=alt.X("p:Q", title="Flood risk", axis=alt.Axis(format="%", grid=False)),
        tooltip=tips())
    bar = bars.mark_bar(cornerRadiusEnd=4, height=14).encode(
        color=alt.Color("why_warned:N", title=None, scale=alt.Scale(domain=[TOP, UNUSUAL, ""], range=[RED, AMBER, GREY]),
                        legend=alt.Legend(orient="bottom", values=[TOP, UNUSUAL])))
    label = bars.mark_text(align="left", dx=4, color=INK, fontSize=11).encode(x="label_x:Q", text="risk:N")
    layers = bar + label
    if w.p_lo.notna().all():  # uncertainty band (src/uncertainty.py): a thin line from the low to the high end of the 90% range
        layers = bar + bars.mark_rule(color=INK, strokeWidth=1.5).encode(x="p_lo:Q", x2="p_hi:Q") + label
    return layers.properties(height=height)


REPLAY_DELAY = {"Slow": 1.2, "Normal": 0.7, "Fast": 0.35}  # seconds per week
ROW = 26  # px per bar in the replay's bar race


def replay_frames(df: pd.DataFrame, weeks: list, floods: bool) -> list[dict]:
    """Everything the replay shows for each week, in region_shapes() order. The running count is computed here,
    once, so the browser only displays it: caught = a region-week with a reported flood whose region was warned."""
    ids = region_shapes()[0].region_id.tolist()
    frames, caught, flooded = [], 0, 0
    for week in weeks:
        w = week_table(df, week)
        w["rank"] = np.arange(len(w))  # week_table is sorted highest risk first
        if floods:
            flooded += int(w.flood.eq(1).sum())
            caught += int((w.flood.eq(1) & w.alert.astype(bool)).sum())
        by_id = w.set_index("region_id")
        regions_now = []
        for rid in ids:
            r = by_id.loc[rid]
            why = 1 if r.why_warned == TOP else 2 if r.why_warned == UNUSUAL else 0
            regions_now.append([ramp_colour(r.p), why, weather_kind(r.rain_7d_mm)[0], int(round(r.rain_7d_mm)),
                                int(floods and r.flood == 1), round(float(r.p), 4), r.risk, int(r["rank"]),
                                region_tip(r, floods)])
        frames.append({"week": f"{pd.Timestamp(week):%d %b %Y}", "caught": caught, "flooded": flooded,
                       "warned": w[w.why_warned != ""].region_name.tolist(),
                       "hit": w[w.flood.eq(1)].region_name.tolist() if floods else [], "r": regions_now})
    return frames


def replay_html(df: pd.DataFrame, weeks: list, floods: bool, start: int, year: int, height: int = 440) -> str:
    """The replay as one self-contained page: the weather map on the left, the 16-region bar race on the right (deck
    slide 12), and play / step buttons. All weeks are sent once and a small script steps through them in the browser,
    so nothing reloads between weeks. The data is the dashboard's own predictions, written with json.dumps."""
    import json
    shapes, (W, H) = region_shapes()
    names = week_table(df, weeks[0]).set_index("region_id").loc[shapes.region_id, "region_name"].tolist()
    frames = replay_frames(df, weeks, floods)
    svg_parts = []
    for j, r in enumerate(shapes.itertuples()):
        svg_parts.append(f'<path id="p{j}" d="{r.d}" fill="#fff" stroke="white" stroke-width="1.2"><title id="t{j}"></title></path>')
    for j, r in enumerate(shapes.itertuples()):
        svg_parts.append(f'<path id="w{j}" class="fm-water" d="{r.d}" fill="{RED}" stroke="{INK}" stroke-width="3" '
                         f'style="display:none;pointer-events:none"/>')
    for j, r in enumerate(shapes.itertuples()):
        svg_parts.append(f'<g style="pointer-events:none"><g id="i{j}" transform="translate({r.cx:.1f},{r.cy - 10:.1f}) scale(2)"></g>'
                         f'<text id="m{j}" x="{r.cx:.1f}" y="{r.cy + 34:.1f}" text-anchor="middle" font-size="16" font-weight="600" '
                         f'fill="{INK}" stroke="white" stroke-width="3" paint-order="stroke"></text>'
                         f'<text id="x{j}" class="fm-x" x="{r.cx + 38:.1f}" y="{r.cy - 6:.1f}" text-anchor="middle" '
                         f'dominant-baseline="central" font-size="26" font-weight="700" fill="white" stroke="{INK}" '
                         f'stroke-width="1.2" style="display:none">✕</text></g>')
    svg = (f'<svg viewBox="-20 -20 {W + 60:.0f} {H + 40:.0f}" style="height:{height}px" role="img" '
           f'aria-label="Weather and flood risk in Ghana\'s 16 regions, week by week">{"".join(svg_parts)}</svg>')
    bars = "".join(f'<div class="row" id="b{j}"><span class="nm">{esc(n)}</span><span class="track"><span class="fill"></span>'
                   f'</span><span class="val"></span></div>' for j, n in enumerate(names))
    data = {"frames": frames, "start": start, "floods": bool(floods), "row": ROW, "speeds": REPLAY_DELAY,
            "icons": {k: weather_icon(k, 0, 0, k=1) for _, k, _ in WEATHER}, "c": {"top": RED, "unusual": AMBER, "grey": GREY}}
    payload = json.dumps(data).replace("</", "<\\/")  # nothing in the data can close the script tag
    speed_opts = "".join(f'<option{" selected" if k == "Normal" else ""}>{k}</option>' for k in REPLAY_DELAY)
    tally = ('<div class="kpi"><div class="lab">Flood weeks caught so far in ' + str(year) + '</div><div class="big" id="tally"></div></div>'
             if floods else "")
    hit = '<div><b>Flood reported:</b> <span id="hit"></span></div>' if floods else ""
    css = MAP_CSS + f"""<style>
.top{{display:flex;gap:18px;align-items:flex-end;flex-wrap:wrap;margin-bottom:6px}}
.ctl button{{font:inherit;font-size:14px;border:1px solid {GREY};background:white;color:{INK};border-radius:8px;padding:6px 10px;cursor:pointer}}
.ctl button#play{{background:{RED};color:white;border-color:{RED};min-width:92px}}
.ctl select{{font:inherit;font-size:14px;padding:5px;border-radius:8px;border:1px solid {GREY}}}
.kpi .lab{{font-size:13px;color:{MUTED}}} .kpi .big{{font-size:30px;line-height:1.1}}
.lists{{font-size:14px;flex:1;min-width:220px}}
.prog{{height:5px;background:{TINT};border-radius:3px;margin:4px 0 8px}} .prog div{{height:100%;width:0;background:{RED};border-radius:3px;transition:width .3s}}
.body{{display:flex;gap:16px;align-items:flex-start}} .mapc{{flex:1.1;min-width:0}}
.bars{{flex:1;position:relative;height:{16 * ROW}px;margin-top:10px}}
.row{{position:absolute;left:0;right:0;top:0;height:{ROW - 4}px;display:flex;align-items:center;gap:6px;transition:transform .45s ease}}
.nm{{width:105px;text-align:right;font-size:12px;color:{INK};white-space:nowrap}}
.track{{flex:1;height:14px}} .fill{{display:block;height:100%;width:0;border-radius:0 4px 4px 0;transition:width .45s ease,background .3s}}
.val{{width:40px;font-size:11px;color:{INK}}}
</style>"""
    script = """<script>
const D = JSON.parse(document.getElementById('d').textContent); const F = D.frames; let k = D.start, timer = null;
const $ = id => document.getElementById(id);
function show(i) {
  k = i; const f = F[i];
  $('wk').textContent = f.week; $('wn').textContent = 'Week ' + (i + 1) + ' of ' + F.length;
  $('warned').textContent = f.warned.join(', ') || 'none';
  if (D.floods) { $('hit').textContent = f.hit.length ? f.hit.join(', ') : 'none';
                  $('tally').textContent = f.flooded ? f.caught + ' of ' + f.flooded : 'no floods yet'; }
  $('pg').style.width = ((i + 1) / F.length * 100) + '%';
  const maxp = Math.max(0.1, ...f.r.map(x => x[5])) * 1.15;
  f.r.forEach((x, j) => {
    const [c, why, kind, mm, fl, p, risk, rank, tip] = x;
    $('p' + j).setAttribute('fill', c); $('t' + j).textContent = tip;
    const w = $('w' + j); w.style.display = why ? '' : 'none'; w.setAttribute('stroke-dasharray', why == 2 ? '7 4' : 'none');
    const ic = $('i' + j); if (ic.dataset.k !== kind) { ic.innerHTML = D.icons[kind]; ic.dataset.k = kind; }
    $('m' + j).textContent = mm + ' mm';
    const xm = $('x' + j); xm.style.display = fl ? '' : 'none';
    const b = $('b' + j); b.style.transform = 'translateY(' + rank * D.row + 'px)'; b.title = tip;
    const bar = b.querySelector('.fill'); bar.style.width = (p / maxp * 100) + '%';
    bar.style.background = why == 1 ? D.c.top : why == 2 ? D.c.unusual : D.c.grey;
    b.querySelector('.val').textContent = risk;
  });
}
function stop() { clearInterval(timer); timer = null; $('play').textContent = '▶ Play'; }
function start() {
  if (k >= F.length - 1) show(0);
  timer = setInterval(() => { if (k >= F.length - 1) { stop(); return; } show(k + 1); }, D.speeds[$('speed').value] * 1000);
  $('play').textContent = '⏸ Pause';
}
$('play').onclick = () => timer ? stop() : start();
$('prev').onclick = () => { stop(); show(Math.max(0, k - 1)); };
$('next').onclick = () => { stop(); show(Math.min(F.length - 1, k + 1)); };
$('speed').onchange = () => { if (timer) { stop(); start(); } };
show(k);
</script>"""
    body = (f'<div class="top"><div class="ctl"><button id="prev" title="Previous week">◀</button> '
            f'<button id="play">▶ Play</button> <button id="next" title="Next week">▶|</button> '
            f'<select id="speed" title="Speed">{speed_opts}</select></div>'
            f'<div class="kpi"><div class="lab" id="wn"></div><div class="big" id="wk"></div></div>'
            f'<div class="lists"><div><b>Warned:</b> <span id="warned"></span></div>{hit}</div>{tally}</div>'
            f'<div class="prog"><div id="pg"></div></div>'
            f'<div class="body"><div class="mapc fm-wrap">{svg}</div><div class="bars">{bars}</div></div>{map_legend(floods)}')
    return f'{css}<script type="application/json" id="d">{payload}</script>{body}{script}'


def replay(df: pd.DataFrame, is_live: bool, start_week) -> None:
    """Replay one year week by week, in the browser (see replay_html)."""
    st.subheader("Replay week by week")
    floods = not is_live and df.flood.notna().any()
    st.caption("Press ▶ Play to step the map and the ranking through every week of a year, or step with ◀ and ▶|."
               + (" ✕ = a flood was reported in that region that week. The count shows how many of those flood weeks "
                  "had a warning." if floods else " 2026 has no flood reports yet, so there are no ✕ marks."))
    years = sorted({pd.Timestamp(x).year for x in df.week_start.unique()})
    year = st.selectbox("Year", years, key="replay_year")
    weeks = [x for x in sorted(df.week_start.unique()) if pd.Timestamp(x).year == year]
    start = weeks.index(start_week) if start_week in weeks else 0  # open on the week chosen above, if it is in this year
    st.iframe(replay_html(df, weeks, floods, start, year), height=440 + 230)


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
    with left:
        st.subheader("Risk by region")
        show_flood_map(w)
        st.caption(f"Colour: flood risk on a fixed 0–{RISK_MAX:.0%} scale; warned regions pulse. Symbol: each region's "
                   "rain in the 7 days before the week. Hover over a region for its numbers.")
    with right:
        st.subheader("All 16 regions, highest first")
        st.altair_chart(ranked_bars(w), width="stretch")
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
