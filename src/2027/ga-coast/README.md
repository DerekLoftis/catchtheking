# 2027 Georgia Coast tidal flooding calendar (Tybee to St. Marys): rebuild steps

Same pipeline as `sc_calendar_2027/code`, plus NOAA tide prediction stations ("predicted only") tied to the NOAA gauges.
Separate from the Skidaway Island calendar (`ga_calendar_2027/`).
`G` = a working folder holding `code/`, `data/`, `geo/tiles/`, `logos/` (ctk2027_king.png, vims_ccrm.png, crown.png), `web/template.html` (= web_template.html).
Needs network to api.tidesandcurrents.noaa.gov, api.water.noaa.gov, services.arcgisonline.com, services1.arcgis.com
(and waterservices.usgs.gov for the optional USGS check). pip install ephem astral pandas openpyxl scipy scikit-image shapely pyproj

Stations (`stations.py`): 3 NOAA water level gauges (Fort Pulaski 8670870, Kings Bay 8679598, Fernandina Beach FL 8720030) and
7 NOAA prediction stations kept where timing or range differ materially from the nearest gauge (reasons in stations.py).

1. `python3 fetch.py G/data/raw` (predictions 2016-2027 for all; observed highs for the 3 gauges)
2. `python3 daily.py G/data/raw G/data/daily_raw.pkl`
3. `python3 ga_coast_prep.py G` (NWS flood levels converted to MLLW, ties to gauges, borrowed measured water; writes meta.json, daily.pkl)
4. `python3 thresholds.py G` (AMP=drop default = King - 0.25 ft; AMP=q = 1-in-3 weather rule; prints hindcast CSI at the 3 gauges)
5. `python3 build2027.py G`, `hindcast.py G`, `events.py G`
6. Optional validation: USGS iv data for 02226180, 022035975 into G/data/usgs/<site>_<year>.rdb, NWPS gauge json as G/../nw_<LID>.json, then `python3 usgs_check.py G`
7. `python3 export.py G <out_dir>` (cal2027.json, ics/, Google links; HOST = derekloftis.github.io/catchtheking/2027/ga-coast/ics/)
8. Map: `python3 basemap.py G 10`, copy geo/basemap.png to geo/basemap_z10.png, `python3 basemap.py G 9`;
   States_may (services1.arcgis.com/QHK2l9cSYhemgg5s) GA/FL/SC to geo/states.geojson; `python3 regions_ga.py G`; `python3 assets.py G`
9. `python3 buildweb.py G <out_dir>/GA_Coast_Tidal_Flooding_Calendar_2027.html`
10. `python3 printpdf.py G G/web/print.html`, then `node print_to_pdf.js <abs path>/print.html <out>.pdf`
11. `python3 xlsx.py G <out_dir>/GA_Coast_Tidal_Flooding_Calendar_2027_data.xlsx`

Flood levels: NWS action at each NWS point (FPKG1, MERG1 in MLLW; BRNG1, KBMG1, FRDF1 above MHHW + NOAA MHHW; SBNG1 NAVD88 with
MHHW = 3.05 ft NAVD88, approximate). Savannah, Sunbury, Darien carry Fort Pulaski's levels, St. Marys carries Kings Bay's.
Amplified = King - 0.25 ft. All-coast dark = 4+ of 10 stations at King.
