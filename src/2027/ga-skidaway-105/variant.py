"""Skidaway Island 10.5 ft variant (requested by The Landings Association, 2026-12-06; reading chosen by Derek 2026-12-07).
The Landings: nuisance flooding begins at about 10.5 ft. Read on the Isle of Hope (Skidaway River) tide table, NOAA TEC3411,
the station nearest The Landings. The calendar carries flood levels between stations with a fixed shift (ga_prep.py:
Isle of Hope = Fort Pulaski + 1.11 ft), so 10.5 ft at Isle of Hope = 9.39 ft MLLW at Fort Pulaski, between the NWS action
(9.2) and minor (9.5) levels. (Read at Fort Pulaski itself, 10.5 ft = MHHW 7.50 + 3 ft = NWS major: no 2027 days.)
model.py checks IOHP_SHIFT against data/meta.json."""
import os
IOHP_LEVEL=10.5; IOHP_SHIFT=1.111
FP_LEVEL=float(os.environ.get("FP_LEVEL",IOHP_LEVEL-IOHP_SHIFT))   # ft MLLW at Fort Pulaski (9.389)
FP_ACTION=9.2; FP_MHHW=7.5
# Amplified: the standard 0.25 ft step (King to Amplified at the 9.2 ft action level, 1.7 ft above MHHW) scaled by how far
# the new level sits above MHHW, rounded to 0.05 ft: 0.25 x 1.89/1.7 = 0.28 -> 0.30 ft.
AMP_DROP=round(round(0.25*(FP_LEVEL-FP_MHHW)/(FP_ACTION-FP_MHHW)/0.05)*0.05,2)
SLUG="ga-skidaway-105"; ICS="GA105"
