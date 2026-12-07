# 2027 Skidaway Island 10.5 ft calendar (The Landings Association's nuisance flooding level)

A variant of the 2027 Skidaway Island calendar (`src/2027/ga`, same pipeline and rebuild steps in its README), requested by
The Landings Association on 2026-12-06: nuisance flooding on Skidaway Island begins at about 10.5 ft.

Reading (Derek, 2026-12-07): 10.5 ft MLLW on the Isle of Hope (Skidaway River) tide table, NOAA TEC3411, the station nearest
The Landings. With the calendar's station shift (Isle of Hope = Fort Pulaski + 1.11 ft) that is 9.39 ft MLLW at Fort Pulaski,
between NWS action (9.2) and minor (9.5). Read at Fort Pulaski itself, 10.5 ft = MHHW 7.50 + 3 ft = NWS major: no 2027 days
(Fort Pulaski reached it only in Matthew 2016 and Irma 2017); `FP_LEVEL=10.5` reproduces that.

Differences from `src/2027/ga` (see `variant.py`):
- flood level = `FP_LEVEL` (9.39 ft) at Fort Pulaski instead of the NWS action level (9.2 ft), carried to each station with
  the same shift (`model.py`, which checks the Isle of Hope shift against data/meta.json);
- Amplified = King - 0.30 ft: the standard 0.25 ft step scaled by the level's height above MHHW (1.89 / 1.7 ft);
- wording in `web_template.html`, `printpdf.py`, `xlsx.py`, `export.py`; feeds at 2027/ga-skidaway-105/ics/CTK2027_GA105_*.ics.

2027 (King/Amplified ft MLLW, days): FTPU 8.75/8.45 (5/17), IOHP 9.85/9.55 (7/15), PRST 9.15/8.85, ROMM 9.00/8.70,
VERN 9.50/9.20, LWAS 9.00/8.70. Hindcast at Fort Pulaski vs 9.39 ft: King 58%, Amplified 33%, unshaded 2%, CSI 0.32.

Rebuild: run steps 1-4 of `src/2027/ga/README.md` into G (or reuse its data/), copy `data/assets.json` and `data/events.json`
from a standard build, then steps 5-10 with this folder's code.
