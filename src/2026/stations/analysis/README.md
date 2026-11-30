# 2026 VA calendar with prediction-only stations, scored by CTK marks

Run every script from one working folder `WORK` (they read and write files there), then
`WORK=<WORK> python src/2026/stations/build_data.py` and `python src/2026/stations/build_page.py`.

Inputs placed in WORK (not in the repo, because the mark sheets carry volunteer names):
- `all.pkl`: every 2026 SLR-app export stacked by `events2026_dossiers/code/combine_sheets.py` (49,756 marks).
- `sensors_2025.csv`: Tidewatch sensor list (`ctk2025_portfolio/filtering/code/tidewatch_sensors/gauges_used_v2.csv`).
- `marks_dem.pkl`: each mark with CoNED 2016 1 m DEM elevation (m NAVD88), sampled from the NOAA S3 COG VRT.
- `sens/<id>.csv`: fall 2026 water levels (NOAA CO-OPS; USGS NWIS 62620, ft NAVD88). `pred/<noaa id>.csv`: 2026 hi/lo predictions.
- `map_va.json`, `chance_va.json`: the 12-gauge page's `2026/va/data/map.json` and `chance.json`.
- `waterlabel.py` reads the 30 m water-path grid in `ctk2025_portfolio/filtering/code/tidewatch_sensors/`.

Order: `select_subs.py` (pairs every VA prediction station's 2026 highs with the nearest gauge along water) ->
`pick_subs.py` (keeps |lag| >= 30 min or |dh| >= 0.4 ft, drops near copies and lighthouses) -> `score_marks.py`
(assigns marks, +-2 h window, QC MSL..MHHW+4 ft) -> `crosscheck.py` -> `score.py` -> `sub_vs_sensor.py`.
