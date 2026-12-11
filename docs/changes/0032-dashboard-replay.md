---
id: 0032
date: 2026-12-11
issue: "#61"
owner: Alice
---
# 0032 · Dashboard: weather-station map and a week-by-week replay

## What we did
- **The region map is now a weather-station board**, in the style of the animations in our final deck (slides 1, 2 and 12). Each region has:
  - its risk colour, on the same fixed 0–40% scale as before;
  - a pulsing "rising water" fill if it is warned: a solid outline for the top 3, dashed for "unusual for this region" (decision 0012);
  - **an animated weather symbol** chosen from its own rain in the 7 days before the week, the model's main input, with the millimetres underneath.

  | Symbol | Rain in the last 7 days |
  |---|---|
  | Sun, rays turning | under 5 mm |
  | Sun behind a cloud | 5–15 mm |
  | Cloud with falling drops | 15–40 mm |
  | Dark cloud, drops and a flashing bolt | 40 mm or more |

  - *Made-up example:* in a June week, Central has 52 mm. It gets the storm symbol, and its pulsing outline shows it is in the top 3. Upper West has 3 mm, so it gets a sun and stays pale.
  - Hovering over a region shows its risk, its range, its rain against normal and why it was warned. This replaces the old map's tooltip.
- **A "Replay week by week" section** under the map and the list. Pick a year, then press ▶ Play or step with ◀ and ▶|.
  - The weather map and a **bar race of the 16 regions** (deck slide 12) move through every week of the year. Bars slide to their new rank.
  - **✕** marks a region with a reported flood that week, in the test years only. 2026 has no labels yet.
  - A running count shows "flood weeks caught so far", where *caught* means the region was warned that week.
  - The whole year is sent to the browser once (about 180 KB) and a small script steps through it. Nothing reloads between weeks, so there's no flicker and it keeps working on a weak connection. Python computes the counts; the browser only displays them.
- **Why not the deck's videos themselves:** they're fixed recordings. Slide 1, for example, always floods the south. The dashboard has to show the data for the week you pick, so we rebuilt the same look from the predictions instead.
- The animations stop for visitors whose system asks for reduced motion. No new dependency.

## How it is built
- `flood_map()` draws the map as SVG with CSS animations. `replay_html()` builds the replay page, and `replay_frames()` builds the data for each week.
- Both are shown with `st.iframe`. `st.html` strips `<svg>` (we saw the map vanish in the browser), and `components.v1.html` is deprecated in Streamlit 1.68. The HTML is built only from the predictions file, with region names escaped, and is written into the page with `json.dumps`.
- The ranked bar list in the main view is unchanged: it moved into `ranked_bars()` and keeps the risk-order fix from change 0025.

## Checks
- We loaded the app headless in the synthetic, 2024–25 test and 2026 live views, and for every year in each: no errors.
- **The replay's final count matches the predictions file in every year:**

  | Year | Replay | Counted from file (alert = 1 and flood = 1) |
  |---|---|---|
  | 2024 | 33 of 47 | 33 of 47 |
  | 2025 | 35 of 64 | 35 of 64 |
  | Synthetic 2023 | 10 of 25 | 10 of 25 |

  2024–25 together is 68 of 111, the number in [the test learning](../../learnings/test-years-beat-rain-baselines-not-clearly-seasonal.md).
- We looked at it in Chrome using **synthetic data only**: the map, all four symbols, the legend, Play, the step buttons and the bar race. A GIF of the replay on synthetic data was saved locally (not committed).

## Files
- `app/app.py`
- `plans/W17-dashboard-replay.md`

## AI use
| Part | Tool | What the AI did | What the human checked |
|---|---|---|---|
| Weather map, replay, bar race | Claude Code | Studied the deck's videos, proposed rebuilding them from the data, wrote the SVG, CSS and script, tested every view headless and in Chrome on synthetic data, and checked each year's count against the file | Alice: run `streamlit run app/app.py` on the real data, play June 2026 in the live view and 2024 in the test view, and check that a storm symbol matches the region's 7-day rain in "Why this week?" |
| Design changes | Claude Code | Dropped the first "sky box" version after Alice said it looked like a map in a square box, and redid it as per-region weather | Alice: confirm the look |
| Issue #61, plan, this file | Claude Code | Drafted them | Alice: read and correct |
| Data handling | Claude Code | Printed only counts and error lists; viewed the dashboard only with synthetic data | Alice: confirm |

## Results
- No new table or figure: a display feature. The counts above are checks.

## Decisions / learnings this produced
- None.
