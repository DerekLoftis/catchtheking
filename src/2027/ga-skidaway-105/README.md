# 2027 Skidaway Island 10.5 ft calendar (The Landings Association's nuisance flooding level)

A variant of the 2027 Skidaway Island calendar (`src/2027/ga`, same pipeline and rebuild steps in its README), requested by
The Landings Association on 2026-12-06: nuisance flooding on Skidaway Island begins at about MHHW + 3 ft = 10.5 ft MLLW at
Fort Pulaski (NOAA 8670870, MHHW 7.50 ft MLLW, 1983-2001 epoch; 10.5 ft is also the NWS major flood level, FPKG1).

Differences from `src/2027/ga` (see `variant.py`):
- flood level = `FP_LEVEL` (10.5 ft) at Fort Pulaski instead of the NWS action level (9.2 ft), carried to each station
  with the same shift (`model.py`);
- Amplified = King - 0.45 ft: the standard calendar's 0.25 ft step scaled by the level's height above MHHW (3.0 / 1.7 ft);
- wording in `web_template.html`, `printpdf.py`, `xlsx.py`, `export.py`; feeds at 2027/ga-skidaway-105/ics/CTK2027_GA105_*.ics.

Result (2026-12-07): no King or Amplified days in 2027 (Fort Pulaski King 9.85 ft, Amplified 9.40 ft; the year's highest
predicted tide is 8.88 ft); best day's chance of reaching 10.5 ft is 2 to 4%. Fort Pulaski reached 10.5 ft only in Matthew
(2016) and Irma (2017) since 2016.

Rebuild: run steps 1-4 of `src/2027/ga/README.md` into G (or reuse its data/), copy `data/assets.json` and `data/events.json`
from a standard build, then steps 5-10 with this folder's code. `FP_LEVEL=9.4 python3 thresholds.py G` etc. tries another level.
