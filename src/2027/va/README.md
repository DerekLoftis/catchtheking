# 2027 VA Tidal Flooding Calendar: rebuild steps
Run from a scratch dir S (needs network to api.tidesandcurrents.noaa.gov and api.water.noaa.gov; pip install ephem astral pandas openpyxl).
1. python3 meta.py <code_dir> S/data/meta.json        # NWPS flood categories + NOS datums
2. python3 fetch.py S/data/raw                         # 2016-2027 hilo predictions + 2016-2026 observed highs
3. python3 daily.py S/data/raw S/data/daily.pkl        # daily max pred/obs
4. python3 hindcast.py S                               # leave-one-year-out skill 2019-2026
5. python3 build2027.py S                              # 2027 chances, daylight, moon
6. python3 export.py S <out_dir>                       # tiers, JSON for the web page, .ics files
7. python3 printpdf.py S S/web/print.html  then print to PDF (Chromium, 11x8.5 in, backgrounds on)
8. python3 xlsx.py S <out_dir>/VA_Tidal_Flooding_Calendar_2027_data.xlsx
Web page = web_template.html with /*DATA*/null replaced by S/data/cal2027.json.
For 2028: change the year in fetch/build2027/export/printpdf, and the offset window in model.py (offset() = mean of the 3 prior years).

## Added 2026-11-10/11
- thresholds.py: site King/Amplified heights (rounded to 0.05 ft) from the flood level in model.py (`LEVEL_OVERRIDE` for Yorktown, CBBT; NWS action elsewhere). Run after hindcast.py, before build2027.py/export.py.
- regions_water.py <S> <tidewatch_sensors dir>: nearest gauge along water (uses wp_water_A.npy from ctk2025_portfolio/filtering); writes geo/regions.json. Needs geo/va_counties.geojson and geo/states.geojson (Counties_VA and States_may on services1.arcgis.com) and basemap.py tiles.
- events.py: hi/lo events for the tide-curve view. assets.py: logos + map. buildweb.py: assembles the page. king_cutout.py: king PNG.
