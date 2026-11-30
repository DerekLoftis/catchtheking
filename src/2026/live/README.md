# Live, self-grading 2026 VA and NC calendars

Pages: `2026/va/` and `2026/nc/`. Each shows two versions of the 2026 calendar and grades every past day:

- **Original**: the published static 2026 calendar (VA: Sewells Point King > 3.5 ft, Amplified 3.0–3.5 ft; NC: the
  NC King Tides calendar keyed to Beaufort), transcribed in `stations.py` and graded at every NOAA gauge in the state.
- **Dynamic**: each gauge's own King/Amplified days from the 2027 calendar rules, set as they would have been at the
  end of 2025 (`config/dynamic_2026.json`, built by `setup/`).

## Daily update
`.github/workflows/update-2026.yml` runs `update.py` at 12:30 pm America/New_York. It
1. fetches NOAA CO-OPS 6-min water levels month by month (with NOAA's `q` flag: `p` preliminary, `v` verified) and keeps
   re-fetching a month until NOAA has verified all of it, so days regrade when verified data replace preliminary ones;
2. fetches hourly NOAA wind (gaps filled from neighbouring gauges / IEM hourly ASOS), IEM ASOS daily rain and wind, and
   Lake Worth Pier water level for the Gulf Stream proxy;
3. grades 1 Jan to yesterday (to 31 Dec 2026 at the latest) and writes `2026/<state>/data/calendar.json`,
   `2026/<state>/data/curves_<gauge>.json`, `2026/CTK2026_live_scores.csv` and `2026/CTK2026_live_grading_by_day.csv`;
4. commits the results and `cache/` (raw-ish inputs) back to the repository; GitHub Pages republishes.

It keeps running into 2027 so late NOAA verifications still regrade December, and stops after 31 March 2027.
Run by hand: `pip install numpy pandas; python src/2026/live/update.py --force` (or "Run workflow" on the Actions tab).

## Grading rules (same as the 2026-11-29 rescoring, `calendar_rescoring_weather/code/score.py`)
- High water: observed daily max (6-min, ft MLLW) at or above the gauge's frequency-matched level (`HIGH_WATER`), or,
  with "Score against: flood level", the gauge's flood level (NWS action, or the local level in `setup/model.py`).
- Hit (green): shaded and high water. Commission (orange): shaded, no high water; excused (dashed orange, not
  counted) when the gauge's wind-response table (`config/wind_response.json`) expects >= 0.20 ft set-down over the
  12 h before the predicted high.
- Misses, in this order: wind (magenta) = highest 3-h mean wind in the 24 h to the peak > 15 mph AND expected
  set-up >= 0.20 ft (directional rule; the plain 15 mph rule is in the CSV as `_15`); rain (cyan) = day + previous
  day > 0.5 in at the nearest ASOS; weak Gulf Stream (red, yellow ring); tide only (red).
- Yellow ring: weak Gulf Stream day (Lake Worth proxy <= -2.27 Sv, `config/gulfstream.json`); dotted ring: strong
  Gulf Stream on a commission.
- CSI = H/(H+M+F); weather-adjusted = H/(H + tide-only + GS misses + counted commissions); + GS drops GS misses.

## Rebuilding the page or the setup
- Page: edit `web_template.html`, then `python src/2026/live/build_pages.py`.
- Dynamic heights: in a scratch dir S, run `setup/meta.py setup S/data/meta.json`, `setup/fetch.py S/data/raw`,
  `setup/daily.py S/data/raw S/data/daily.pkl`, `setup/thresholds.py S`, then `setup/dynamic_2026.py S config/dynamic_2026.json`.
  NC local levels (Wilmington 5.7, Oregon Inlet 2.0, Hatteras 1.4 ft) come from `setup/nc_override.py`.
- Moon: `setup/moon_2026.py config/moon_2026.json` (pip install ephem).
- Flood chance %: `setup/chance_2026.py S` (after `setup/fetch.py S/data/raw` and `setup/daily.py S/data/raw S/data/daily.pkl`)
  writes `2026/<state>/data/chance.json`, the 2019–2025 weather-residual percentiles by month that the page uses to show each
  day's chance of reaching the flood level (same method as the 2027 calendars; default number on days not yet graded).
- Map: `setup/map_2026.py` copies the right-side map (basemap, water mask, nearest-gauge regions) from `2027/va/` and
  `2027/nc/` into `2026/<state>/data/map.json`.
