# 2027 Florida tidal flooding calendar: rebuild steps

Same pipeline as `nc_calendar_2027/code` and `sc_calendar_2027/code`, set up for all 23 active NOAA water level gauges on the
Florida coast (8 regions) plus 11 predicted-only NOAA tide stations.
`S` = a working folder holding `code/`, `data/`, `geo/tiles/`, `logos/` (ctk2027_king.png, vims_ccrm.png, crown.png), `web/template.html` (= web_template.html),
and `tp.json` + `offs/` (NOAA tide prediction station list and subordinate offsets, used by subties.py).
Needs network to api.tidesandcurrents.noaa.gov, api.water.noaa.gov, services.arcgisonline.com, services1.arcgis.com.
pip install ephem astral pandas openpyxl scipy scikit-image shapely pyproj

1. `python3 meta.py <code_dir> S/data/meta.json` (NWPS flood categories, converted from ft above MHHW to ft MLLW with NOS datums; stations in `stations.py`)
2. `python3 fetch.py S/data/raw`; `python3 fetch_sub.py S/data/sub_raw` (predicted-only stations in `substations.py`)
3. `python3 daily.py S/data/raw S/data/daily.pkl`
4. `python3 explore_levels.py S`; `python3 freqmatch_fl.py S TRID,FTMY,PTMN,STPT,OPTB,EBAY,CLWB,CDKY,PENS` (chosen levels live in `model.py` LEVEL_OVERRIDE)
5. `python3 thresholds.py S` (AMP_DROP=0.25 env to test King - 0.25 ft; default = 1-in-3), `python3 hindcast.py S`
6. `python3 subties.py S` (ties, quantile tables, kept/dropped list), `build2027.py S`, `events.py S`
7. `python3 export.py S <out_dir>` (cal2027.json, ics/, Google links; HOST = derekloftis.github.io/catchtheking/2027/fl/ics/)
8. Map: `python3 basemap.py S 10`, copy geo/basemap.png to geo/basemap_z10.png, `python3 basemap.py S 8`;
   States_may (services1.arcgis.com/QHK2l9cSYhemgg5s) query for FL, GA, AL to geo/states.geojson; `python3 regions_fl.py S`; `python3 assets.py S`
9. `python3 buildweb.py S <out_dir>/FL_Tidal_Flooding_Calendar_2027.html`
10. `python3 printpdf.py S S/web/print.html`, then `node print_to_pdf.js <abs path>/print.html <out>.pdf`
11. `python3 xlsx.py S <out_dir>/FL_Tidal_Flooding_Calendar_2027_data.xlsx`

Flood levels (2026-11-30): NWS action level at 14 gauges. Local level at 9, matched to the median King-day share of those 14
(freqmatch_fl.py): Trident Pier 5.2, Fort Myers 2.3, East Bay 3.7, Pensacola 2.3 (no NWS action level), Port Manatee 3.2,
St. Petersburg 3.2, Old Port Tampa 3.5, Clearwater Beach 3.8, Cedar Key 4.9 ft MLLW (all 1.0-1.25 ft above MHHW).
Amplified = 67th-percentile residual (about 1 in 3; hindcast CSI 0.382 vs 0.374 for King - 0.25 ft).
All-FL dark = King at 12+ of 23 gauges; light = a King gauge in 2+ of the 8 regions. Region views: dark = King at half or more of the region's gauges.
Predicted-only stations: see substations.py (selection rule) and subties.py (tie gauge + quantile matching). They never vote in area views.
Panama City, Panama City Beach, Destin and Pensacola are on Central time (ics TZID and sunrise/sunset per station).
