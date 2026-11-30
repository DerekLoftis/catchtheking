# 2027 Georgia (Skidaway Island / Savannah) tidal flooding calendar: rebuild steps

Same pipeline as `va_calendar_2027/code`, adapted for stations without water level sensors.
`G` = a working folder containing `code/`, `data/raw/`, `geo/tiles/`, `logos/`, `web/template.html` (= web_template.html).

1. Edit `stations.py` (station list; `REF` = the NOAA gauge with observations and NWS flood levels).
2. `python3 fetch.py G/data/raw` (NOAA predictions 2016-2027 for all; observed highs for the reference gauge)
3. `python3 daily.py G/data/raw G/data/daily_raw.pkl`
4. `python3 ga_prep.py G` (ties each station to the reference gauge; writes daily.pkl and meta.json)
5. `python3 thresholds.py G` then `build2027.py G`, `hindcast.py G`, `events.py G`
6. `python3 export.py G <out_dir>` (cal2027.json, ics files, Google links)
7. `python3 basemap.py G 13` (copy geo/basemap.png to geo/basemap_z13.png), `python3 assets.py G`
8. `python3 buildweb.py G <out_dir>/GA_Tidal_Flooding_Calendar_2027.html`
9. `python3 printpdf.py G G/web/print.html`, then `node print_to_pdf.js G/web/print.html <out>.pdf`
10. `python3 xlsx.py G <out_dir>/GA_Tidal_Flooding_Calendar_2027_data.xlsx`

To move to another community: change `stations.py`, the NWPS id and map box in `ga_prep.py`, `basemap.py`, `assets.py`,
and the wording and map label offsets (`LAB`) in the web template and `printpdf.py`.
