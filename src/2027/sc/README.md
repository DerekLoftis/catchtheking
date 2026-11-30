# 2027 South Carolina tidal flooding calendar: rebuild steps

Same pipeline as `md_calendar_2027/code` and `va_calendar_2027/code`, set up for the 6 NOAA water level gauges in South Carolina
(Springmaid Pier, Charleston, Fort Pulaski).
`S` = a working folder holding `code/`, `data/`, `geo/tiles/`, `logos/` (ctk2027_king.png, vims_ccrm.png, crown.png), `web/template.html` (= web_template.html).
Needs network to api.tidesandcurrents.noaa.gov, api.water.noaa.gov, services.arcgisonline.com, services1.arcgis.com.
pip install ephem astral pandas openpyxl scipy scikit-image shapely pyproj

1. `python3 meta.py <code_dir> S/data/meta.json` (NWPS flood categories + NOS datums; stations in `stations.py`)
2. `python3 fetch.py S/data/raw`; Sewells Point (8638610) 2019-2027 hilo predictions into S/data/swpt/<year>.json
3. `python3 daily.py S/data/raw S/data/daily.pkl`
4. `python3 freqmatch.py S`, `python3 explore_levels.py S` (chosen levels live in `model.py` LEVEL_OVERRIDE)
5. `python3 hindcast.py S`, `thresholds.py S`, `build2027.py S`, `events.py S`
6. `python3 export.py S <out_dir>` (cal2027.json, ics/, Google links; HOST = derekloftis.github.io/catchtheking/2027/sc/ics/)
7. Map: `python3 basemap.py S 10`, copy geo/basemap.png to geo/basemap_z10.png, `python3 basemap.py S 9`;
   States_may (services1.arcgis.com/QHK2l9cSYhemgg5s) query to geo/states.geojson; `python3 regions_sc.py S`; `python3 assets.py S`
8. `python3 buildweb.py S <out_dir>/SC_Tidal_Flooding_Calendar_2027.html`
9. `python3 printpdf.py S S/web/print.html`, then `node print_to_pdf.js <abs path>/print.html <out>.pdf`
10. `python3 xlsx.py S <out_dir>/SC_Tidal_Flooding_Calendar_2027_data.xlsx`

Flood levels (Derek 2026-11-30): NWS action at Springmaid Pier 6.5 and Fort Pulaski 9.2; Charleston 7.0 (NWS minor). Amplified = King - 0.25 ft.
All-SC dark = 2+ of 3 gauges at King.
