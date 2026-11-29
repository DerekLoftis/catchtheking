# 2027 Maryland tidal flooding calendar: rebuild steps

Same pipeline as `va_calendar_2027/code` (12 NOAA gauges with water level sensors), set up for Maryland.
`S` = a working folder holding `code/`, `data/`, `geo/tiles/`, `logos/` (ctk2027_king.png, vims_ccrm.png, crown.png), `web/template.html` (= web_template.html).
Needs network to api.tidesandcurrents.noaa.gov, api.water.noaa.gov, services.arcgisonline.com, services1.arcgis.com.
pip install ephem astral pandas openpyxl scipy scikit-image shapely pyproj

1. `python3 meta.py <code_dir> S/data/meta.json` (NWPS flood categories + NOS datums; stations in `stations.py`)
2. `python3 fetch.py S/data/raw` (2016-2027 hi/lo predictions, 2016-2026 observed highs; 2 threads, NOAA returns 403 to 8)
3. `python3 daily.py S/data/raw S/data/daily.pkl`
4. `python3 freqmatch.py S` (prints the Sewells-matched local level for every gauge; needs Sewells predictions in S/data/swpt/<year>.json). Chosen levels live in `model.py` LEVEL_OVERRIDE.
5. `python3 thresholds.py S`, `hindcast.py S`, `build2027.py S`, `events.py S`
6. `python3 export.py S <out_dir>` (cal2027.json, ics/, Google links)
7. Map: `python3 basemap.py S 10` then copy geo/basemap.png to geo/basemap_z10.png; `python3 basemap.py S 9`; States_may query to geo/states.geojson;
   `python3 regions_md.py S` (nearest gauge along water, from the z10 Esri water mask); `python3 assets.py S`
8. `python3 buildweb.py S <out_dir>/MD_Tidal_Flooding_Calendar_2027.html`
9. `python3 printpdf.py S S/web/print.html`, then `node print_to_pdf.js S/web/print.html <out>.pdf`
10. `python3 xlsx.py S <out_dir>/MD_Tidal_Flooding_Calendar_2027_data.xlsx`

Differences from VA: flood level fallback = NWS minor - 0.5 where no action level (not used now: all three such gauges have overrides);
a year counts toward the 3-year offset only with 200+ observed days (model.py); no CTK weekend in the .ics; NWS forecast links in place of Tidewatch.
`explore_levels.py` compares NWS action vs minor counts per gauge.
