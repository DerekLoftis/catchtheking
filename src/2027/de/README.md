# 2027 Delaware, New Jersey, New York and Connecticut tidal flooding calendars: rebuild steps

One code base for all four states (built 2026-11-30 from the Florida 2027 code). The state comes from `CTK_STATE` (de, nj, ny, ct)
or, when unset, from the name of the folder holding the code (`src/2027/<state>/` in the site repo). Everything state-specific
(gauges, regions, predicted-only candidates, map frame, local flood levels, wording) lives in `cfg.py`.

`S` = a working folder per state holding `data/`, `geo/`, `logos/` (ctk2027_king.png, vims_ccrm.png, crown.png) and `web/`.
`S/../common/` holds what the states share: `raw/` and `sub_raw/` (NOAA downloads), `tiles/`, `states.geojson`, `swpt/` (Sewells Point
2019-2027 hilo predictions for freqmatch.py) and `tp.json` sits at `S/../tp.json` (NOAA tide prediction station list,
mdapi `stations.json?type=tidepredictions`). Network: api.tidesandcurrents.noaa.gov, api.water.noaa.gov, services.arcgisonline.com, services1.arcgis.com.
pip install ephem astral pandas openpyxl scipy scikit-image shapely pyproj; node + playwright for the PDF.

1. `python3 meta.py <code_dir> S/data/meta.json` (NWPS flood categories, ft MLLW; Ship John Shoal and Turkey Point have no NWS point, so "minor" = local level + 0.5 ft, flagged `minor_est`)
2. `python3 fetch.py S/data/raw`; `python3 fetch_sub.py S/data/sub_raw`
3. `python3 daily.py S/data/raw S/data/daily.pkl`
4. `python3 freqmatch.py S` (local levels; chosen values in `cfg.py` LOCAL_LEVEL)
5. `python3 thresholds.py S` (default Amplified = King - 0.25 ft; `AMP_DROP=-1` tests the 67th-percentile rule), `python3 hindcast.py S`
6. `python3 subties.py S`, `build2027.py S`, `events.py S`
7. `python3 export.py S <out_dir>` (cal2027.json, ics/, Google links; HOST = derekloftis.github.io/catchtheking/2027/<state>/ics/)
8. Map: `python3 basemap.py S 11` (NY: 10), copy geo/basemap.png to geo/basemap_detail.png, `python3 basemap.py S 9`; `python3 regions.py S`; `python3 assets.py S`
9. `python3 texts.py S` (all page, print and workbook wording, built from the results), copy web_template.html to S/web/template.html, `python3 buildweb.py S <out>/<ST>_Tidal_Flooding_Calendar_2027.html`
10. `python3 printpdf.py S S/web/print.html`, then `node print_to_pdf.js <abs path>/print.html <out>_print.pdf`
11. `python3 xlsx.py S <out>/<ST>_Tidal_Flooding_Calendar_2027_data.xlsx`

## Choices (2026-11-30)

Gauges (NOAA CO-OPS, NWPS id): Lewes LWSD1, Delaware City DELD1, Ship John Shoal (no NWS point), Marcus Hook MRCP1, Ocean City Inlet OCIM2,
Philadelphia PHBP1, Burlington BDRN4, Newbold NBLP1, Cape May CMAN4, Atlantic City ACYN4, Sandy Hook SDHN4, The Battery BATN6,
Kings Point KPTN6, Montauk MTKN6, Turkey Point TKPN6 (no NWS levels), Bridgeport BRHC3, New Haven NWHC3, New London NLHC3.
Left out: Reedy Point (no data since Feb 2026, 3 km from Delaware City), Bergen Point (no data in 2026), Brandywine Shoal (mid-bay, no NWS point),
Coxsackie (record starts 2025, too short for the 3-year offset), Bridesburg (5 km from Philadelphia).

Flood level: NWS action level at Kings Point (9.5) and Ocean City Inlet (3.5). NWS minor (Derek 2026-11-30) where the Sewells-matched level came out higher: Sandy Hook 6.7, Atlantic City 6.0, Cape May 6.7, Marcus Hook 7.7, Burlington 9.3, Bridgeport 8.7, Lewes 6.0 ft. NWS lists no action level at the others (The Battery's 7.0 = minor
sits above every predicted tide), so they use a local level matched to Sewells Point's King-day frequency, as the VA and MD calendars do
(freqmatch.py, 0.1 ft): Battery 6.6, Sandy Hook 6.9, Atlantic City 6.2, Cape May 7.2, Ship John Shoal 8.0, Marcus Hook 7.8, Philadelphia 8.2,
Burlington 9.4, Newbold 10.0, Bridgeport 9.0, New Haven 8.3, New London 4.2, Montauk 3.7, Turkey Point 5.6, Lewes 6.2, Delaware City 7.5 ft MLLW.
Most are within 0.3 ft of the NWS minor flood level. Lewes and Delaware City match the Maryland 2027 calendar.

Amplified = King - 0.25 ft: higher hindcast CSI than the 67th-percentile rule in all four states (DE .181 vs .155, NJ .167 vs .143, NY .209 vs .181, CT .194 vs .181).

Predicted-only stations (subties.py): candidates in `cfg.py`; tie = the candidate gauge (two nearest, NOAA's reference gauge, nearest gauge in the
same region) with the lowest fit scatter + 0.1 ft per 50 km (+0.05 ft if in another region), scatter at most 0.25 ft; Haverstraw is tied to
The Battery by hand. Dropped when the tide matches the tie gauge (within 0.25 ft at King and 1 h), when no gauge tracks it within 0.25 ft,
or for back-bay stations whose mean high is under 2 ft and under 45% of the gauge's (Barnegat Bay, Great South Bay, Little Assawoman Bay),
where wind and inlet flow decide flood days.

Hindcast caveat: King days reached the flood level only about 28-36% of the time (not ~50%), mainly because the yearly mean water level here
swings 0.1-0.3 ft between years. The pages say so and ask readers to treat chances as a ranking of days.
