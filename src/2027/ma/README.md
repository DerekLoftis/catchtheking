# 2027 Maine, New Hampshire, Massachusetts, Rhode Island and Pennsylvania tidal flooding calendars: rebuild steps

Built 2026-11-30 from the DE/NJ/NY/CT 2027 code (same code base; `cfg.py` now also holds me, nh, ma, ri, pa). The state comes from
`CTK_STATE` or, when unset, from the folder holding the code (`src/2027/<state>/`). Everything state-specific is in `cfg.py`.

`S` = a working folder per state with `data/`, `geo/` (states.geojson from States_may on services1.arcgis.com), `logos/` and `web/`;
`S/../common/` holds `raw/`, `sub_raw/`, `tiles/` and `swpt/` (Sewells Point hilo predictions 2019-2027); `S/../tp.json` = NOAA tide prediction station list.
pip install ephem astral pandas openpyxl scipy scikit-image shapely pyproj; node + playwright for the PDF.

1. `python3 meta.py <code_dir> S/data/meta.json`
2. `python3 fetch_chunked.py gauges S/data/raw`; `python3 fetch_chunked.py subs S/data/sub_raw` (NOAA's gateway times out on whole-year
   prediction requests for many stations, so this asks for quarters and falls back to months; fetch.py and fetch_sub.py still work when NOAA is quick)
3. `python3 daily.py S/data/raw S/data/daily.pkl`; `python3 freqmatch.py S`
4. `python3 thresholds.py S` (Amplified rule from cfg.py AMP_DROP), `python3 hindcast.py S`
5. `python3 subties.py S`, `build2027.py S`, `events.py S`, `python3 export.py S <out_dir>`
6. Map: `python3 basemap.py S <detail zoom>`, copy geo/basemap.png to geo/basemap_detail.png, `python3 basemap.py S <map zoom>`
   (ME 10/8, MA 11/9, NH, RI and PA 12/10); `python3 regions.py S`; `python3 assets.py S`
7. `python3 texts.py S`; `python3 prep_template.py S` (copies web_template.html with the shared page fixes from tools/apply_page_text.py:
   non-VA intro wording, two-column links, doctype/viewport, region strip pinned to the bottom of the day cell); `python3 buildweb.py S <out>/<ST>_Tidal_Flooding_Calendar_2027.html`
8. `python3 printpdf.py S S/web/print.html`, `node print_to_pdf.js <abs>/print.html <out>_print.pdf`; `python3 xlsx.py S <out>_data.xlsx`

## Choices (2026-11-30)

Gauges (NOAA CO-OPS, NWPS id): ME Eastport PSBM1, Cutler CFWM1, Bar Harbor ATGM1, Portland CASM1, Seavey Island SEIM1 (Kittery, Portsmouth Harbor);
NH Seavey Island (the only active NOAA gauge on the NH Seacoast; Fort Point stopped in 2019); MA Boston BHBM3, Woods Hole BZBM3, Nantucket NTKM3,
New Bedford NBDM3 (record from 2023), Fall River FRVM3; RI Providence FOXR1, Conimicut Light CPTR1, Fall River, Newport NWPR1, New London NLHC3
(for Westerly and Watch Hill); PA Marcus Hook MRCP1, Philadelphia PHBP1, Bridesburg BDSP1, Newbold NBLP1.
Chatham (no data since Dec 2023) and Quonset Point (none since Sept 2025) are predicted-only stations, not scored gauges.

Flood level: NWS action level, except where it cannot work as a King line (0 King days a year, or more than 100):
Woods Hole (action 5.0) and Bar Harbor (14.5) give none, Nantucket (4.0, MHHW+0.4) gives 236 a year and Portland (10.5, MHHW+0.6) 125;
those use the Sewells-matched local level (freqmatch.py): Woods Hole 3.5, Bar Harbor 13.6, Nantucket 4.9, Portland 11.9 ft MLLW.
Pennsylvania gauges and New London have no NWS action level: local level, and where it would sit above NWS minor, minor (Derek 2026-11-30):
Marcus Hook 7.7 (minor; matched 7.8), Philadelphia 8.2, Bridesburg 8.4, Newbold 10.0, New London 4.2 ft MLLW.
Seavey Island (action 10.0), Boston (11.5), Providence and Fall River (6.0) give 40-61 King days a year; kept, since they are the NWS levels.

Amplified (higher hindcast CSI): King - 0.25 ft in ME (.362 vs .330), MA (.363 vs .349), RI (.365 vs .338), PA (.135 vs .126);
NH uses the 67th-percentile rule (1 in 3; .511 vs .487 at Seavey Island).

Predicted-only stations (subties.py): same rule as DE/NJ/NY/CT, but ties up to 0.35 ft fit scatter are kept here (TIE_MAX; tide ranges
are 6-20 ft), which keeps Newburyport, Scituate, Marshfield, Plymouth, Great Bay and Kennebec stations. Cape Cod Bay stations are tied to
Boston by hand (TIE_OVERRIDE). Hampton Harbor is kept in NH although its tide is within 0.25 ft and 1 h of Seavey Island's (KEEP).

Hindcast 2019-2026 (King / Amplified / unshaded hit rate, CSI, Brier skill): ME 69/35/2%, .362, .42; NH 78/46/5%, .511, .50;
MA 75/34/4%, .363, .38; RI 71/35/4%, .365, .33; PA 24/21/5%, .135, -.06 (PA chances are no better than climatology; the page says so).
